"""
file_storage_utils.py — Helpers for file system operations.
"""

import uuid
from pathlib import Path


def ensure_dir(path: Path) -> None:
    """Create directory (including parents) if it does not exist."""
    path.mkdir(parents=True, exist_ok=True)


def generate_unique_filename(prefix: str, extension: str) -> str:
    """Return a unique filename like 'converted-<uuid>.docx'."""
    uid = uuid.uuid4().hex[:12]
    ext = extension.lstrip(".")
    return f"{prefix}-{uid}.{ext}"
