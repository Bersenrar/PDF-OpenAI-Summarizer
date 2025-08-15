"""
API Router for PDF Summary AI
Contains only HTTP route definitions - all business logic is in services
"""

import os
import uuid
from datetime import datetime
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import aiofiles
from redis import Redis

from services.document_processor import DocumentProcessor

router = APIRouter()

redis_client = Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True
)

document_processor = DocumentProcessor()

async def process_pdf_background(file_path: str, filename: str, doc_id: str):
    """
    Background task to process PDF and generate summary
    Uses the document processor service for all business logic
    """
    try:
        await redis_client.hset(doc_id, "status", "Processing")
        processing_result = await document_processor.process_document(file_path, filename)

        if processing_result.get('success', False):
            summary = document_processor.get_processing_summary(processing_result)
            await redis_client.hset(doc_id, "summary", summary)
            await redis_client.hset(doc_id, "status", "Completed")
            await redis_client.hset(doc_id, "timestamp", datetime.now().isoformat())

            await redis_client.zadd("pdf_history", {doc_id: datetime.now().timestamp()})
        else:
            status = document_processor.get_processing_status(processing_result)
            await redis_client.hset(doc_id, "status", status)
            
    except Exception as e:
        await redis_client.hset(doc_id, "status", f"Failed: Unexpected error - {str(e)}")
        
    finally:
        document_processor.cleanup_file(file_path)

@router.post("/upload")
async def upload_pdf(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    """
    Upload and process a PDF document
    
    Args:
        file: PDF file to upload
        
    Returns:
        JSON response with document ID and status
    """
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    doc_id = f"doc_{uuid.uuid4().hex[:8]}"

    file_path = f"uploads/{doc_id}_{file.filename}"
    try:
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    await redis_client.hset(doc_id, "filename", file.filename)
    await redis_client.hset(doc_id, "status", "Queued")
    await redis_client.hset(doc_id, "timestamp", datetime.now().isoformat())

    await redis_client.zadd("pdf_history", {doc_id: datetime.now().timestamp()})

    background_tasks.add_task(process_pdf_background, file_path, file.filename, doc_id)
    
    return JSONResponse({
        "message": "PDF uploaded successfully",
        "doc_id": doc_id,
        "filename": file.filename,
        "status": "Queued"
    })

@router.get("/status/{doc_id}")
async def get_status(doc_id: str):
    """
    Get the status and summary of a processed document
    
    Args:
        doc_id: Document ID to check
        
    Returns:
        JSON response with document status and summary
    """
    try:
        doc_data = redis_client.hgetall(doc_id)
        if not doc_data:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return JSONResponse({
            "doc_id": doc_id,
            "filename": doc_data.get("filename", "Unknown"),
            "status": doc_data.get("status", "Unknown"),
            "summary": doc_data.get("summary", ""),
            "timestamp": doc_data.get("timestamp", "Unknown")
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving document: {str(e)}")

@router.get("/history")
async def get_history():
    """
    Get the last 5 processed documents
    
    Returns:
        JSON response with document history
    """
    try:
        history = []
        history_keys = redis_client.zrevrange("pdf_history", 0, 4)
        
        for key in history_keys:
            doc_data = redis_client.hgetall(key)
            if doc_data:
                history.append({
                    "doc_id": key,
                    "filename": doc_data.get("filename", "Unknown"),
                    "status": doc_data.get("status", "Unknown"),
                    "summary": doc_data.get("summary", ""),
                    "timestamp": doc_data.get("timestamp", "Unknown")
                })
        
        return JSONResponse({"history": history})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")
