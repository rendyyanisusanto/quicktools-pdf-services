"""
document_conversion_service.py — PDF to DOCX conversion logic.

Isolates pdf2docx usage so the router stays thin.
Future tools (OCR, remove-bg, etc.) can add sibling service files.
"""

from pathlib import Path
from fastapi import HTTPException
from pdf2docx import Converter


def convert_pdf_to_word(input_path: Path, output_path: Path) -> None:
    """
    Convert a PDF file to DOCX using pdf2docx.

    Raises HTTPException(500) on failure so the caller can propagate
    a clean JSON error without leaking stack traces.
    """
    cv = None
    try:
        cv = Converter(str(input_path))
        cv.convert(str(output_path), start=0, end=None)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Konversi gagal: {str(exc)}",
        )
    finally:
        if cv is not None:
            try:
                cv.close()
            except Exception:
                pass
