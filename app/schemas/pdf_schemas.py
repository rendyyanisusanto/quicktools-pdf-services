"""
pdf_schemas.py — Pydantic models for API request/response shapes.
"""

from pydantic import BaseModel
from typing import Any, Optional


class ConversionFileData(BaseModel):
    file_name: str
    download_url: str


class ApiResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None
