"""
word_to_pdf_service.py — Handles conversion of Word (.docx, .doc) to PDF using LibreOffice headless.
"""

import os
from pathlib import Path
from app.core.config import settings
from app.utils.command_utils import run_command

def convert_word_to_pdf(input_file_path: Path, output_dir: Path) -> Path | None:
    """
    Converts a Word document to a PDF file using LibreOffice headless.
    Returns the path to the converted PDF file if successful, or None if failed.
    """
    # Expected output file has the same base name, but with .pdf extension
    expected_output_filename = input_file_path.stem + ".pdf"
    output_pdf_path = output_dir / expected_output_filename

    # Construct the LibreOffice headless command
    # e.g., soffice --headless --convert-to pdf --outdir /app/storage/output /app/storage/input/file.docx
    command_args = [
        settings.libreoffice_binary,
        "--headless",
        "--convert-to", "pdf",
        "--outdir", str(output_dir),
        str(input_file_path)
    ]

    success = run_command(command_args, timeout=settings.conversion_timeout_seconds)

    if not success:
        return None

    # Verify the output file actually exists (LibreOffice might fail silently on some corrupt docs)
    if not output_pdf_path.exists():
        return None

    return output_pdf_path
