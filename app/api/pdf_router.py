"""
pdf_router.py — API routes for PDF-related operations.

To add a new PDF tool, add a new endpoint here and create
a matching service in /app/services/.
"""

import os
from pathlib import Path

from fastapi import APIRouter, File, UploadFile, HTTPException, Form, Request
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.schemas.pdf_schemas import ApiResponse, ConversionFileData
from app.services.document_conversion_service import convert_pdf_to_word
from app.services.pdf_sign_service import apply_signature_to_pdf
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


# ── Apply Signature ───────────────────────────────────────────────────

@router.post("/api/pdf/apply-signature", response_model=ApiResponse)
async def apply_signature(
    request: Request,
    file: UploadFile = File(...),
    signature: UploadFile = File(...),
    page: int = Form(1),
    align_h: str = Form("right"),
    align_v: str = Form("bottom"),
    size: str = Form("medium"),
):
    """
    Accept one PDF and one Image, stamp the image onto the PDF page,
    return file metadata for download.
    """

    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Hanya file PDF yang diizinkan untuk dokumen.",
        )

    # Allow images for signature
    if signature.content_type not in ["image/png", "image/jpeg", "image/jpg", "image/webp"]:
        raise HTTPException(
            status_code=400,
            detail="Hanya file gambar (PNG/JPG/WEBP) yang diizinkan untuk tanda tangan.",
        )

    # Read file bytes
    file_bytes = await file.read()
    sig_bytes = await signature.read()

    if not file_bytes or not sig_bytes:
        raise HTTPException(status_code=400, detail="File atau signature tidak boleh kosong.")

    # Storage paths
    input_dir = settings.input_dir_path
    output_dir = settings.output_dir_path
    ensure_dir(input_dir)
    ensure_dir(output_dir)

    input_pdf_filename = generate_unique_filename("input", "pdf")
    input_sig_filename = generate_unique_filename("sig", signature.filename.split('.')[-1] if '.' in signature.filename else 'png')
    
    input_pdf_path = input_dir / input_pdf_filename
    input_sig_path = input_dir / input_sig_filename

    try:
        input_pdf_path.write_bytes(file_bytes)
        input_sig_path.write_bytes(sig_bytes)
    except OSError as exc:
        raise HTTPException(status_code=500, detail=f"Gagal menyimpan file: {exc}")

    output_filename = generate_unique_filename("signed", "pdf")
    output_path = output_dir / output_filename

    try:
        # Extract optional coordinates manually if provided in the form data
        form_data = await request.form()
        x = float(form_data.get("x")) if form_data.get("x") else None
        y = float(form_data.get("y")) if form_data.get("y") else None
        width = float(form_data.get("width")) if form_data.get("width") else None
        height = float(form_data.get("height")) if form_data.get("height") else None
        preview_width = float(form_data.get("preview_width")) if form_data.get("preview_width") else None
        preview_height = float(form_data.get("preview_height")) if form_data.get("preview_height") else None
        
        apply_signature_to_pdf(
            input_pdf_path=input_pdf_path,
            output_pdf_path=output_path,
            signature_image_path=input_sig_path,
            page_num=page,
            align_h=align_h,
            align_v=align_v,
            size=size,
            x=x,
            y=y,
            width=width,
            height=height,
            preview_width=preview_width,
            preview_height=preview_height
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal memproses PDF: {e}")
    finally:
        # Clean up input files
        try:
            input_pdf_path.unlink(missing_ok=True)
            input_sig_path.unlink(missing_ok=True)
        except OSError:
            pass

    return ApiResponse(
        success=True,
        message="Signature berhasil ditambahkan ke PDF",
        data=ConversionFileData(
            file_name=output_filename,
            download_url=f"/files/output/{output_filename}",
        ),
    )

