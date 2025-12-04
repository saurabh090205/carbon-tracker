"""
OCR Service Wrapper for bill_extractor.py

This module provides a FastAPI-compatible interface to the bill_extractor module.
"""

from typing import Dict, Any
import tempfile
import os
from pathlib import Path

# Import the extraction functions from bill_extractor
from services.bill_extractor import (
    load_text,
    extract_fields,
    process_path
)


def extract_from_bytes(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    """
    Extract bill data from file bytes.
    
    Args:
        file_bytes: File content as bytes
        filename: Original filename (used to determine file type)
    
    Returns:
        Dictionary with extraction results
    """
    # Create a temporary file to process
    suffix = Path(filename).suffix.lower()
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
        tmp_file.write(file_bytes)
        tmp_path = tmp_file.name
    
    try:
        # Always use OCR for images, and enable OCR fallback for PDFs
        use_ocr = True
        ocr_first = suffix in ('.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp')
        
        # Extract text
        text = load_text(tmp_path, use_ocr=use_ocr, ocr_first=ocr_first)
        
        # Extract fields
        fields = extract_fields(text)
        
        # Debug logging
        print(f"\n=== OCR Debug ===")
        print(f"Filename: {filename}")
        print(f"Text length: {len(text)}")
        print(f"Provider: {fields.get('provider')}")
        print(f"Units: {fields.get('units')}")
        print(f"Bill Amount (raw): {fields.get('bill_amount')}")
        print(f"Consumer Number: {fields.get('consumer_number')}")
        if text:
            print(f"First 500 chars of text: {text[:500]}")
        print(f"=================\n")
        
        # Map to frontend-expected format
        result = {
            "status": "success",
            "extracted_text": text,
            "parsed_data": {
                "units": fields.get("units"),
                "amount": fields.get("bill_amount"),
                "date": fields.get("bill_date"),
                "category": _map_document_type_to_category(fields.get("document_type")),
                "provider": fields.get("provider"),
                "consumer_number": fields.get("consumer_number"),
                "meter_number": fields.get("meter_number"),
                "tariff": fields.get("tariff"),
                "billing_period": fields.get("billing_period"),
                "due_date": fields.get("due_date"),
                "current_reading": fields.get("current_reading"),
                "previous_reading": fields.get("previous_reading"),
                "name": fields.get("name"),
                "address": fields.get("address"),
                "mobile": fields.get("mobile"),
            },
            "meta": {
                "filename": filename,
                "document_type": fields.get("document_type"),
                "raw_text_length": len(text)
            },
            "debug": {
                "raw_fields": fields  # Add debug info to see what's being extracted
            }
        }
        
        return result
        
    except Exception as e:
        error_msg = str(e)
        # Check if it's a Tesseract error
        if "tesseract" in error_msg.lower() or "not found" in error_msg.lower():
            error_msg = "Tesseract OCR is not installed. Please install Tesseract and restart the server. See TESSERACT_INSTALL.md for instructions."
        
        print(f"OCR Extraction Error: {error_msg}")  # Log to console
        
        return {
            "status": "error",
            "error": error_msg,
            "extracted_text": "",
            "parsed_data": {
                "units": None,
                "amount": None,
                "date": None,
                "category": "electricity",
                "provider": None,
                "consumer_number": None,
            },
            "meta": {"filename": filename}
        }
    finally:
        # Clean up temporary file
        try:
            os.unlink(tmp_path)
        except:
            pass


def _map_document_type_to_category(document_type: str) -> str:
    """Map document type to emission category."""
    if not document_type:
        return "electricity"
    
    doc_lower = document_type.lower()
    
    if "electricity" in doc_lower:
        return "electricity"
    elif "water" in doc_lower:
        return "water"
    elif "gas" in doc_lower:
        return "lpg"
    elif "telecom" in doc_lower or "mobile" in doc_lower:
        return "telecom"
    else:
        return "electricity"  # Default
