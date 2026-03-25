"""
main.py — FastAPI application entry point for the PDF microservice.

Mounts:
  - API router (GET /health, POST /api/pdf/to-word)
  - Static files for downloadable output DOCX files at /files/output/
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.api.pdf_router import router as pdf_router
from app.api.word_router import router as word_router
from app.core.config import settings
from app.utils.file_storage_utils import ensure_dir

# Ensure storage directories exist on startup
ensure_dir(settings.input_dir_path)
ensure_dir(settings.output_dir_path)

app = FastAPI(
    title="QuickTools PDF Service",
    description="FastAPI microservice for PDF document conversion.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url=None,
)

# Allow requests from Node.js backend (local dev + production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Tighten to backend URL in production
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Register API routes
app.include_router(pdf_router)
app.include_router(word_router)

# Serve converted DOCX files as static downloads
app.mount(
    "/files/output",
    StaticFiles(directory=str(settings.output_dir_path)),
    name="output_files",
)


# Global exception handler — prevents stack trace leakage
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"success": False, "message": f"Terjadi kesalahan pada server: {str(exc)}"},
    )
