from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from typing import Dict, Any
from services.ocr_service import extract_from_bytes
from auth import get_current_user as require_user

router = APIRouter()

@router.post("/extract")
async def ocr_extract(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Extract structured data from utility bills (PDF or images).
    
    Supports:
    - PDF files (with OCR fallback)
    - Image files (PNG, JPG, JPEG, TIFF, BMP)
    
    Returns comprehensive bill data including provider, amounts, dates, and usage.
    """
    try:
        # Read file bytes
        file_bytes = await file.read()
        
        # Extract using bill_extractor
        result = extract_from_bytes(file_bytes, file.filename or "unknown")
        
        if result.get("status") == "error":
            raise HTTPException(status_code=500, detail=result.get("error", "Extraction failed"))
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR processing failed: {str(e)}")

