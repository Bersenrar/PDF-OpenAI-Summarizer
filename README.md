# PDF Summary AI

A modern web application that allows users to upload PDF documents and receive AI-generated summaries using OpenAI's API. Built with FastAPI, Redis, and a beautiful responsive frontend using a clean service architecture.

## 🚀 Features

- **PDF Upload**: Drag & drop or click to upload PDF files
- **Image-Based Processing**: Converts each PDF page to high-quality images for comprehensive analysis
- **Advanced OCR**: Extracts text from all content including complex layouts, tables, and diagrams
- **Table Detection**: Computer vision-based table detection and analysis
- **AI Summarization**: Uses OpenAI's GPT-3.5-turbo for intelligent, comprehensive summaries
- **Real-time Processing**: Background processing with status updates
- **Document History**: Tracks last 5 processed documents
- **File Validation**: Enforces 50MB size and 100-page limits
- **Modern UI**: Responsive design with Tailwind CSS
- **Clean Architecture**: Service-based design with separation of concerns

## 🛠️ Technology Stack

- **Backend**: FastAPI (Python)
- **Frontend**: HTML, JavaScript, Tailwind CSS
- **Database**: Redis (for document storage and history)
- **AI**: OpenAI GPT-3.5-turbo API
- **PDF Processing**: pdf2image for page-to-image conversion
- **Image Analysis**: OpenCV for computer vision and table detection
- **OCR**: Tesseract OCR with advanced preprocessing
- **Containerization**: Docker & Docker Compose
- **Architecture**: Service-oriented design pattern

## 🏗️ Service Architecture

### **Clean Separation of Concerns**

The application follows a service-oriented architecture that separates business logic from HTTP handling:

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   API Routes    │    │  Service Layer   │    │  External APIs  │
│   (HTTP Only)   │◄──►│  (Business      │◄──►│  (OpenAI, etc.) │
│                 │    │   Logic)         │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### **Service Components**

#### **1. PDF Analyzer Service** (`services/pdf_analyzer.py`)
- **PDF to Image Conversion**: High-resolution image conversion (300 DPI)
- **Image Preprocessing**: Advanced OCR optimization with OpenCV
- **Table Detection**: Computer vision algorithms for table recognition
- **Content Analysis**: Page-by-page content type classification
- **Validation**: File size and page count validation

#### **2. AI Summarizer Service** (`services/ai_summarizer.py`)
- **OpenAI Integration**: GPT-3.5-turbo API management
- **Prompt Engineering**: Optimized prompts for image-based analysis
- **Summary Generation**: Comprehensive document summaries
- **API Validation**: OpenAI API key validation and error handling

#### **3. Document Processor Service** (`services/document_processor.py`)
- **Workflow Orchestration**: Coordinates PDF analysis and AI summarization
- **Error Handling**: Comprehensive error management and status reporting
- **File Management**: Temporary file cleanup and resource management
- **Result Processing**: Status and summary extraction for API responses

### **API Layer** (`api/router.py`)
- **HTTP Routes Only**: Contains only route definitions and HTTP handling
- **Service Integration**: Delegates all business logic to service layer
- **Background Processing**: Manages asynchronous PDF processing
- **Redis Operations**: Handles document state and history

## 🔍 Revolutionary PDF Analysis Approach

### **Image-Based Processing**
- **Each PDF page is converted to a high-resolution image** (300 DPI)
- **No more missed content** - captures everything visually
- **Perfect for complex layouts**, diagrams, and tables
- **Handles any PDF format** regardless of internal structure

### **Advanced OCR with Preprocessing**
- **Adaptive thresholding** for optimal text recognition
- **Morphological operations** to clean up images
- **Multi-threaded processing** for faster results
- **Optimized Tesseract configuration** for better accuracy

### **Computer Vision Table Detection**
- **Edge detection algorithms** to identify table structures
- **Hough transform** for line detection
- **Automatic table recognition** in complex layouts
- **Confidence scoring** for table detection accuracy

### **Comprehensive Content Analysis**
- **Page-by-page analysis** with content type classification
- **Mixed content handling** (text + tables + images)
- **Layout analysis** and aspect ratio detection
- **Structured data extraction** from visual elements

## 📋 Requirements

- Python 3.8+
- Redis server
- OpenAI API key
- Docker & Docker Compose (for containerized deployment)
- **Tesseract OCR** (included in Docker setup)
- **Poppler-utils** (included in Docker setup)

## 🚀 Quick Start

### Option 1: Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd pdf-summary-ai
   ```

2. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env and add your OpenAI API key
   ```

3. **Run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

4. **Access the application**
   - Open http://localhost:8000 in your browser
   - Upload a PDF and get your AI summary!

### Option 2: Local Development

1. **Clone and setup**
   ```bash
   git clone <your-repo-url>
   cd pdf-summary-ai
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Install Tesseract OCR**
   ```bash
   # On macOS with Homebrew
   brew install tesseract
   
   # On Ubuntu/Debian
   sudo apt-get install tesseract-ocr tesseract-ocr-eng
   
   # On Windows, download from https://github.com/UB-Mannheim/tesseract/wiki
   ```

3. **Install Poppler-utils (required for pdf2image)**
   ```bash
   # On macOS with Homebrew
   brew install poppler
   
   # On Ubuntu/Debian
   sudo apt-get install poppler-utils
   
   # On Windows, download from https://poppler.freedesktop.org/
   ```

4. **Install and start Redis**
   ```bash
   # On macOS with Homebrew
   brew install redis
   brew services start redis
   
   # On Ubuntu/Debian
   sudo apt-get install redis-server
   sudo systemctl start redis
   
   # On Windows, download from https://redis.io/download
   ```

5. **Set environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your OpenAI API key
   ```

6. **Run the application**
   ```bash
   python main.py
   ```

7. **Access the application**
   - Open http://localhost:8000 in your browser

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Required: Your OpenAI API key
OPENAI_API_KEY=sk-your-api-key-here

# Optional: Redis configuration (defaults shown)
REDIS_HOST=localhost
REDIS_PORT=6379

# Optional: Application limits
MAX_FILE_SIZE=52428800  # 50MB in bytes
MAX_PAGES=100
```

### OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Create an account or sign in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key to your `.env` file

## 📖 API Documentation

Once the application is running, visit:
- **Interactive API docs**: http://localhost:8000/docs
- **ReDoc documentation**: http://localhost:8000/redoc

### API Endpoints

- `POST /api/upload` - Upload and process a PDF
- `GET /api/status/{doc_id}` - Check processing status
- `GET /api/history` - Get recent document history

## 🎯 Usage

1. **Upload PDF**: Drag and drop or click to select a PDF file
2. **Image Conversion**: Each page is converted to a high-quality image
3. **OCR Processing**: Text is extracted from all visual elements
4. **Table Detection**: Computer vision identifies and analyzes tables
5. **AI Analysis**: Comprehensive summaries generated from all content
6. **History**: View your last 5 processed documents

## 📁 Project Structure

```
pdf-summary-ai/
├── api/
│   ├── __init__.py
│   └── router.py          # API routes only - no business logic
├── services/              # Service layer with business logic
│   ├── __init__.py
│   ├── pdf_analyzer.py    # PDF analysis and OCR
│   ├── ai_summarizer.py   # OpenAI integration
│   └── document_processor.py # Workflow orchestration
├── templates/
│   └── index.html         # Main web interface
├── uploads/               # Temporary PDF storage
├── main.py               # FastAPI application
├── requirements.txt      # Python dependencies
├── Dockerfile           # Docker configuration with OCR and poppler support
├── docker-compose.yml   # Docker orchestration
├── env.example          # Environment variables template
└── README.md            # This file
```

## 🐳 Docker Details

### Building the Image
```bash
docker build -t pdf-summary-ai .
```

### Running with Docker Compose
```bash
# Start all services
docker-compose up

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Individual Containers
```bash
# Run Redis
docker run -d -p 6379:6379 redis:7-alpine

# Run the application
docker run -p 8000:8000 --env-file .env pdf-summary-ai
```

## 🔍 Troubleshooting

### Common Issues

1. **Redis Connection Error**
   - Ensure Redis is running: `redis-cli ping`
   - Check Redis host/port in `.env`

2. **OpenAI API Error**
   - Verify your API key is correct
   - Check API key has sufficient credits
   - Ensure API key is properly set in `.env`

3. **PDF Processing Issues**
   - Ensure PDF is not corrupted
   - Check file size is under 50MB
   - Verify page count is under 100

4. **Image Processing Issues**
   - Ensure poppler-utils is installed (included in Docker)
   - Check if Tesseract is available (included in Docker)
   - Some very complex layouts may require higher DPI

5. **Service Import Issues**
   - Ensure all service files exist in the `services/` directory
   - Check Python path and import statements
   - Verify service dependencies are installed

6. **Docker Issues**
   - Ensure Docker and Docker Compose are installed
   - Check if ports 8000 and 6379 are available
   - Try rebuilding: `docker-compose build --no-cache`

### Logs and Debugging

```bash
# View application logs
docker-compose logs app

# View Redis logs
docker-compose logs redis

# Access Redis CLI
docker-compose exec redis redis-cli
```

## 🧪 Testing

### Manual Testing
1. Upload a PDF with complex layouts, tables, and diagrams
2. Check processing status
3. Verify comprehensive summary generation
4. Test history functionality

### Service Testing
```bash
# Test service architecture
python test_app.py

# Test individual services
python -c "from services.pdf_analyzer import PDFAnalyzer; print('PDF Analyzer OK')"
python -c "from services.ai_summarizer import AISummarizer; print('AI Summarizer OK')"
python -c "from services.document_processor import DocumentProcessor; print('Document Processor OK')"
```

### API Testing
```bash
# Test upload endpoint
curl -X POST "http://localhost:8000/api/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test.pdf"

# Test status endpoint
curl "http://localhost:8000/api/status/{doc_id}"

# Test history endpoint
curl "http://localhost:8000/api/history"
```

## 📈 Performance Considerations

- **Image conversion** adds processing time but ensures complete content capture
- **High DPI processing** (300 DPI) for optimal OCR accuracy
- **Multi-threaded image processing** for better performance
- **Memory usage** optimized with efficient image handling
- **Background processing** maintains responsive UI
- **Service separation** enables independent scaling and testing

## 🔒 Security Features

- File type validation (PDF only)
- File size limits (50MB max)
- Page count limits (100 pages max)
- Temporary file cleanup
- Non-root Docker user
- Service isolation for better security

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes following the service architecture pattern
4. Add tests for new services
5. Submit a pull request

## 📄 License

This project is created as a take-home assignment for COXIT. Please refer to your assignment guidelines for usage terms.

## 📞 Support

For technical issues or questions about this implementation:
- Check the troubleshooting section above
- Review the API documentation at `/docs`
- Check application logs for error details
- Verify service architecture and dependencies

---

**Note**: This application requires an active OpenAI API key to function. Ensure you have sufficient API credits for testing and production use. The revolutionary image-based PDF processing approach ensures that no content is missed, providing comprehensive analysis of text, tables, diagrams, and complex layouts. The clean service architecture makes the code maintainable, testable, and scalable.
