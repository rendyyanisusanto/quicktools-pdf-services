"""
word_router.py — Word conversion endpoints (e.g. Word to PDF).
"""

import os
from fastapi import APIRouter, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.schemas.pdf_schemas import ApiResponse, ConversionFileData
from app.services.word_to_pdf_service import convert_word_to_pdf
from app.utils.file_storage_utils import generate_unique_filename

router = APIRouter(prefix="/api/word", tags=["word"])

ALLOWED_CONTENT_TYPES = [
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",  # .docx
    "application/msword"  # .doc
]

@router.post("/to-pdf", response_model=ApiResponse)
async def word_to_pdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """
    Converts a single Word file (.docx or .doc) to a PDF using LibreOffice.
    """
    # 1. Basic format validation
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        return JSONResponse(
            status_code=400,
            content={"success": False, "message": "File harus berformat Word (.docx atau .doc)."}
        )

    # 2. Basic size validation via fast reading (similar to PDF route)
    file_bytes = await file.read()
    file_size = len(file_bytes)
    
    if file_size == 0:
        return JSONResponse(
            status_code=400,
            content={"success": False, "message": "File kosong."}
        )

    if file_size > settings.max_file_size_bytes:
        return JSONResponse(
            status_code=400,
            content={
                "success": False, 
                "message": f"Ukuran file melebihi batas {settings.max_file_size_mb}MB."
            }
        )

    input_path = None
    
    try:
        # Determine unique names
        # Safely preserve the original extension, fallback to docx if missing
        ext = "docx" if "openxmlformats" in file.content_type else "doc"
        safe_filename = generate_unique_filename("input", ext)

        input_path = settings.input_dir_path / safe_filename
        
        # 3. Save temp uploaded file
        with open(input_path, "wb") as f:
            f.write(file_bytes)
            
        # 4. Perform conversion
        output_pdf_path = convert_word_to_pdf(input_path, settings.output_dir_path)
        
        if not output_pdf_path:
            raise HTTPException(status_code=500, detail="Konversi gagal atau tipe file tidak valid.")
        
        # 5. Build success response
        download_url = f"/files/output/{output_pdf_path.name}"
        
        return {
            "success": True,
            "message": "Word berhasil dikonversi ke PDF",
            "data": ConversionFileData(
                file_name=output_pdf_path.name,
                download_url=download_url
            )
        }
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"Gagal mengkonversi Word ke PDF: {str(e)}"}
        )
        
    finally:
        # Clean up input file after conversion process completely ends
        if input_path and input_path.exists():
            try:
                os.remove(input_path)
            except OSError:
                pass
