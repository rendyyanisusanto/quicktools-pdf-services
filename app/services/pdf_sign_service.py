import fitz
import os
from pathlib import Path

def apply_signature_to_pdf(input_pdf_path: Path, output_pdf_path: Path, signature_image_path: Path, page_num: int, align_h: str, align_v: str, size: str):
    """
    Apply a signature image to a specific page of a PDF.
    
    :param page_num: 1-indexed page number
    :param align_h: "left", "center", "right"
    :param align_v: "top", "center", "bottom"
    :param size: "small", "medium", "large"
    """
    doc = fitz.open(str(input_pdf_path))
    
    # Validate page number
    if page_num < 1 or page_num > len(doc):
        page_num = 1
        
    page = doc[page_num - 1]
    
    # Get image dimensions to maintain aspect ratio
    img_doc = fitz.open(str(signature_image_path))
    img_pix = img_doc[0]
    img_w, img_h = img_pix.rect.width, img_pix.rect.height
    img_doc.close()
    
    # Page dimensions
    page_w, page_h = page.rect.width, page.rect.height
    
    # Scale width based on size relative to page width
    if size == "small":
        scale_w = page_w * 0.15
    elif size == "large":
        scale_w = page_w * 0.40
    else: # medium or default
        scale_w = page_w * 0.25
        
    # Calculate height to maintain aspect ratio
    scale_factor = scale_w / img_w
    target_w = scale_w
    target_h = img_h * scale_factor
    
    # Position logic
    margin = 50 # 50 points margin (approx 0.7 inch)
    
    if align_h == "left":
        x = margin
    elif align_h == "right":
        x = page_w - target_w - margin
    else: # center
        x = (page_w - target_w) / 2
        
    if align_v == "top":
        y = margin
    elif align_v == "bottom":
        y = page_h - target_h - margin
    else: # center
        y = (page_h - target_h) / 2
        
    # Prevent going off bounds
    x = max(0, min(x, page_w - target_w))
    y = max(0, min(y, page_h - target_h))
    
    # Insert image
    rect = fitz.Rect(x, y, x + target_w, y + target_h)
    page.insert_image(rect, filename=str(signature_image_path))
    
    # Save output
    doc.save(str(output_pdf_path))
    doc.close()
