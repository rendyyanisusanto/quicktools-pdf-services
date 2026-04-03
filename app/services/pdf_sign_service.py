import fitz
import os
from pathlib import Path

def apply_signature_to_pdf(
    input_pdf_path: Path, 
    output_pdf_path: Path, 
    signature_image_path: Path, 
    page_num: int, 
    align_h: str, 
    align_v: str, 
    size: str,
    x: float = None,
    y: float = None,
    width: float = None,
    height: float = None,
    preview_width: float = None,
    preview_height: float = None
):
    """
    Apply a signature image to a specific page of a PDF.
    Supports either relative alignment (align_h, align_v, size) OR exact pixel mapping (x, y, width, height, preview_w, preview_h).
    """
    doc = fitz.open(str(input_pdf_path))
    
    # Validate page number
    if page_num < 1 or page_num > len(doc):
        page_num = 1
        
    page = doc[page_num - 1]
    
    # Page dimensions
    page_w, page_h = page.rect.width, page.rect.height
    
    if all(v is not None for v in [x, y, width, height, preview_width, preview_height]) and preview_width > 0 and preview_height > 0:
        # Exact positioning via drag and drop relative to preview size
        scale_x = page_w / preview_width
        scale_y = page_h / preview_height
        
        final_x = x * scale_x
        final_y = y * scale_y
        final_w = width * scale_x
        final_h = height * scale_y
        
        rect = fitz.Rect(final_x, final_y, final_x + final_w, final_y + final_h)
    else:
        # Fallback to alignment positioning
        # Get image dimensions to maintain aspect ratio
        img_doc = fitz.open(str(signature_image_path))
        img_pix = img_doc[0]
        img_w, img_h = img_pix.rect.width, img_pix.rect.height
        img_doc.close()
        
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
            final_x = margin
        elif align_h == "right":
            final_x = page_w - target_w - margin
        else: # center
            final_x = (page_w - target_w) / 2
            
        if align_v == "top":
            final_y = margin
        elif align_v == "bottom":
            final_y = page_h - target_h - margin
        else: # center
            final_y = (page_h - target_h) / 2
            
        # Prevent going off bounds
        final_x = max(0, min(final_x, page_w - target_w))
        final_y = max(0, min(final_y, page_h - target_h))
        
        rect = fitz.Rect(final_x, final_y, final_x + target_w, final_y + target_h)

    # Insert image
    page.insert_image(rect, filename=str(signature_image_path))
    
    # Save output
    doc.save(str(output_pdf_path))
    doc.close()
