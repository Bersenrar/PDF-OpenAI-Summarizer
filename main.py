import os
import asyncio
from fastapi import FastAPI, Request, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
from dotenv import load_dotenv
from api.router import router
from redis import Redis
import aiofiles
import json
from datetime import datetime

# Load environment variables
load_dotenv()

app = FastAPI(title="PDF Summary AI", description="AI-powered PDF summarization service")

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Include API router
app.include_router(router, prefix="/api")

# Redis connection
redis_client = Redis(host=os.getenv("REDIS_HOST", "localhost"), 
                    port=int(os.getenv("REDIS_PORT", 6379)), 
                    decode_responses=True)

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page with upload form and history"""
    # Get last 5 processed documents from Redis
    history = []
    try:
        history_keys = redis_client.zrevrange("pdf_history", 0, 4)
        for key in history_keys:
            doc_data = redis_client.hgetall(key)
            if doc_data:
                history.append({
                    "filename": doc_data.get("filename", "Unknown"),
                    "summary": doc_data.get("summary", "No summary available"),
                    "timestamp": doc_data.get("timestamp", "Unknown"),
                    "status": doc_data.get("status", "Unknown")
                })
    except Exception as e:
        print(f"Error fetching history: {e}")
    
    return templates.TemplateResponse("index.html", {"request": request, "history": history})

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    print("PDF Summary AI application starting up...")
    # Ensure upload directory exists
    os.makedirs("uploads", exist_ok=True)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
