"""
pdf_router.py — API routes for PDF-related operations.

To add a new PDF tool, add a new endpoint here and create
a matching service in /app/services/.
"""

import os
from pathlib import Path

from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.schemas.pdf_schemas import ApiResponse, ConversionFileData
from app.services.document_conversion_service import convert_pdf_to_word
from app.utils.file_storage_utils import ensure_dir, generate_unique_filename

router = APIRouter()

ALLOWED_MIME_TYPES = {"application/pdf"}


# ── Health check ─────────────────────────────────────────────────

@router.get("/health")
async def health_check():
    return {"success": True, "message": "PDF service is running"}


# ── PDF to Word ───────────────────────────────────────────────────

@router.post("/api/pdf/to-word", response_model=ApiResponse)
async def pdf_to_word(file: UploadFile = File(...)):
    """
    Accept one PDF, convert it to DOCX, return file metadata.
    The output file is served as a static file from /files/output/.
    """

    # Validate content type
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Hanya file PDF yang diizinkan.",
        )

    # Read file bytes and check size
    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="File tidak boleh kosong.")

    if len(file_bytes) > settings.max_file_size_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"Ukuran file melebihi batas {settings.max_file_size_mb}MB.",
        )

    # Ensure storage directories exist
    input_dir = settings.input_dir_path
    output_dir = settings.output_dir_path
    ensure_dir(input_dir)
    ensure_dir(output_dir)

    # Save uploaded PDF to input directory
    input_filename = generate_unique_filename("input", "pdf")
    input_path = input_dir / input_filename

    try:
        input_path.write_bytes(file_bytes)
    except OSError as exc:
        raise HTTPException(status_code=500, detail=f"Gagal menyimpan file: {exc}")

    # Generate output DOCX path
    output_filename = generate_unique_filename("converted", "docx")
    output_path = output_dir / output_filename

    try:
        # Delegate conversion to the service layer
        convert_pdf_to_word(input_path, output_path)
    finally:
        # Always clean up the input file
        try:
            input_path.unlink(missing_ok=True)
        except OSError:
            pass

    return ApiResponse(
        success=True,
        message="PDF berhasil dikonversi ke Word",
        data=ConversionFileData(
            file_name=output_filename,
            download_url=f"/files/output/{output_filename}",
        ),
    )
