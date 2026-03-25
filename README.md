# PDF Service — Python Microservice

FastAPI-based microservice for PDF document conversion in QuickTools.

## Architecture

This service handles the heavy Python-based processing (pdf2docx, future OCR, etc.) and is called exclusively by the Node.js backend gateway — **never directly by the frontend**.

```
Frontend → Backend (Node.js :4000) → Python PDF Service (:8001)
```

## Tech Stack

- Python 3.11+
- FastAPI + Uvicorn
- pdf2docx (PDF to Word)
- LibreOffice Headless (Word to PDF)
- pydantic-settings

## Setup

### 1. Create virtual environment

```bash
cd python-services/pdf-service
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env if needed (default port: 8001)
```

### 4. Run the service

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

Service will be available at: `http://localhost:8001`

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/api/pdf/to-word` | Convert PDF to DOCX |
| POST | `/api/word/to-pdf` | Convert Word to PDF via LibreOffice |
| GET | `/files/output/{filename}` | Download converted file |
| GET | `/docs` | Interactive API docs (Swagger UI) |

### POST `/api/pdf/to-word`

**Request:** `multipart/form-data` with field `file` (PDF only, max 20MB)

**Response:**
```json
{
  "success": true,
  "message": "PDF berhasil dikonversi ke Word",
  "data": {
    "file_name": "converted-abc123.docx",
    "download_url": "/files/output/converted-abc123.docx"
  }
}
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SERVICE_PORT` | `8001` | Port the service listens on |
| `MAX_FILE_SIZE_MB` | `20` | Maximum upload file size |
| `STORAGE_INPUT_DIR` | `storage/input` | Temp input directory |
| `STORAGE_OUTPUT_DIR` | `storage/output` | Output DOCX directory |

## Folder Structure

```
pdf-service/
├── app/
│   ├── api/           # FastAPI routers (one per tool category)
│   ├── core/          # Config / settings
│   ├── schemas/       # Pydantic request/response models
│   ├── services/      # Conversion business logic
│   ├── utils/         # File helpers
│   └── main.py        # App entry point
├── storage/
│   ├── input/         # Temporary uploaded files (auto-cleaned)
│   └── output/        # Converted output files
├── requirements.txt
├── .env.example
└── Dockerfile
```

## Adding Future Tools

To add a new Python-based tool (e.g., OCR, remove background):

1. Add a service file in `app/services/`, e.g. `ocr_service.py`
2. Add a route in `app/api/pdf_router.py` (or create a new router, e.g. `image_router.py`)
3. Include the new router in `app/main.py`
4. Add a corresponding gateway in the Node.js backend (`pythonImageService.js`)

## Known Limitations

- PDF-to-Word conversion quality depends on the original PDF structure
- Scanned PDFs (image-based) without OCR may produce poor text extraction
- Complex multi-column layouts may not perfectly translate to Word format
- Output files are stored temporarily and should be cleaned up periodically in production

## Docker (Optional)

```bash
docker build -t quicktools-pdf-service .
docker run -p 8001:8001 quicktools-pdf-service
```
