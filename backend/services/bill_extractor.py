#!/usr/bin/env python3
"""
================================================================================
MODERN UTILITY BILL EXTRACTOR (2025)
================================================================================

A production-ready CLI tool for extracting structured data from utility bills
(Electricity, Water, Gas, Telecom) in PDF and image formats.

INSTALLATION
------------
1. Create a virtual environment (recommended):
   python -m venv venv
   .\venv\Scripts\Activate.ps1   # Windows PowerShell
   source venv/bin/activate       # Linux/macOS

2. Install Python dependencies:
   pip install -r requirements.txt

3. Install Tesseract OCR:
   - Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
             Add to PATH: C:\Program Files\Tesseract-OCR
             Or set TESSDATA_PREFIX environment variable
   - Linux:   sudo apt install tesseract-ocr
   - macOS:   brew install tesseract

USAGE EXAMPLES (Windows PowerShell)
-----------------------------------
# Extract from a text-based PDF (no OCR needed):
python bill_extractor.py "D:/edi_kiro/pdfs/home.pdf" --stdout

# Extract from a scanned PDF with OCR:
python bill_extractor.py "D:/edi_kiro/pdfs/home.pdf" --ocr --stdout

# Force OCR on every page (useful for mixed documents):
python bill_extractor.py "D:/edi_kiro/pdfs/home.pdf" --ocr-first --stdout

# Extract from an image file:
python bill_extractor.py "D:/edi_kiro/pdfs/Ebill.png" --ocr --stdout

# Process all PDFs in a directory:
python bill_extractor.py "D:/my_bills" --pattern "*.pdf" --ocr

# Process all images in a directory:
python bill_extractor.py "D:/my_bills" --pattern "*.png" --ocr

OUTPUT
------
- With --stdout: Prints JSON to console
- Without --stdout: Writes <basename>.json next to each input file

SUPPORTED BILL TYPES
--------------------
- Electricity (MSEDCL, DISCOM, state boards, etc.)
- Water (Municipal, Jal Board, etc.)
- Gas (PNG, City Gas, etc.)
- Telecom (Mobile, Broadband, etc.)
- Generic utility bills

EXTRACTED FIELDS
----------------
document_type, provider, name, address, mobile, consumer_number,
meter_number, billing_unit, tariff, bill_date, due_date, bill_amount,
billing_period, units, current_reading, previous_reading, sanction_load,
security_deposit, dtc_no

================================================================================
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

# Third-party imports with error handling
try:
    import fitz  # PyMuPDF
except ImportError:
    sys.exit("Error: PyMuPDF not installed. Run: pip install pymupdf")

try:
    from PIL import Image
except ImportError:
    sys.exit("Error: Pillow not installed. Run: pip install Pillow")

try:
    import pytesseract
except ImportError:
    sys.exit("Error: pytesseract not installed. Run: pip install pytesseract")

try:
    from dateutil import parser as date_parser
    from dateutil.parser import ParserError
except ImportError:
    sys.exit("Error: python-dateutil not installed. Run: pip install python-dateutil")


# =============================================================================
# PROVIDER/KEYWORD CONFIGURATION (Easy to extend)
# =============================================================================

# Known utility providers (case-insensitive matching)
KNOWN_PROVIDERS: Dict[str, List[str]] = {
    # Electricity - India
    "MSEDCL": ["msedcl", "maharashtra state electricity"],
    "TATA Power": ["tata power", "tatapower"],
    "Adani Electricity": ["adani electricity", "adani power"],
    "BSES": ["bses rajdhani", "bses yamuna", "bses"],
    "CESC": ["cesc limited", "cesc kolkata", "cesc"],
    "BESCOM": ["bescom", "bangalore electricity"],
    "TNEB": ["tneb", "tangedco", "tamil nadu electricity"],
    "UPPCL": ["uppcl", "uttar pradesh power"],
    "PSPCL": ["pspcl", "punjab state power"],
    "JVVNL": ["jvvnl", "jaipur vidyut"],
    "DGVCL": ["dgvcl", "dakshin gujarat vij"],
    "MGVCL": ["mgvcl", "madhya gujarat vij"],
    "UGVCL": ["ugvcl", "uttar gujarat vij"],
    "PGVCL": ["pgvcl", "paschim gujarat vij"],
    "WBSEDCL": ["wbsedcl", "west bengal state electricity"],
    
    # Electricity - Generic
    "State Electricity Board": ["electricity board", "state electricity", "discom"],
    
    # Water
    "Municipal Water": ["municipal corporation", "water board", "jal board", "jal nigam"],
    "Delhi Jal Board": ["delhi jal board", "djb"],
    "BWSSB": ["bwssb", "bangalore water supply"],
    
    # Gas
    "Mahanagar Gas": ["mahanagar gas", "mgl"],
    "Indraprastha Gas": ["indraprastha gas", "igl"],
    "Gujarat Gas": ["gujarat gas"],
    "Adani Gas": ["adani gas"],
    
    # Telecom
    "Jio": ["jio", "reliance jio"],
    "Airtel": ["airtel", "bharti airtel"],
    "Vi": ["vodafone idea", "vodafone", "idea cellular"],
    "BSNL": ["bsnl", "bharat sanchar"],
    "ACT Fibernet": ["act fibernet", "act broadband"],
    "Hathway": ["hathway"],
    "Tata Play": ["tata play", "tata sky"],
}

# Bill type detection keywords with weights
BILL_TYPE_KEYWORDS: Dict[str, List[Tuple[str, int]]] = {
    "Electricity Bill": [
        (r"\belectricity\b", 10),
        (r"\bkwh\b", 8),
        (r"\bkvah\b", 8),
        (r"\bunits?\s*consumed\b", 8),
        (r"\bsanction(?:ed)?\s*load\b", 7),
        (r"\btariff\b", 5),
        (r"\bmeter\s*(?:no|number|reading)\b", 5),
        (r"\bmsedcl\b", 10),
        (r"\bdiscom\b", 8),
        (r"\bconnected\s*load\b", 6),
        (r"\belectricity\s*board\b", 10),
        (r"\bpower\s*supply\b", 5),
        (r"\bpower\s*factor\b", 7),
        (r"\benergy\s*charges?\b", 7),
        (r"\bfuel\s*adjustment\b", 6),
        (r"\bdemand\s*charges?\b", 6),
        (r"\bfixed\s*charges?\b", 4),
        (r"\bsubsidy\b", 4),
    ],
    "Water Bill": [
        (r"\bwater\b", 10),
        (r"\bm[³3]\b", 8),
        (r"\bkl\b", 7),
        (r"\bkilolitre\b", 8),
        (r"\bwater\s*charges?\b", 10),
        (r"\bsewerage\b", 7),
        (r"\bjal\s*board\b", 10),
        (r"\bwater\s*supply\b", 8),
        (r"\bwater\s*consumption\b", 9),
        (r"\bwater\s*meter\b", 8),
    ],
    "Gas Bill": [
        (r"\bgas\b", 8),
        (r"\bscm\b", 8),
        (r"\bpng\b", 9),
        (r"\bpiped\s*natural\s*gas\b", 10),
        (r"\bbp\s*number\b", 7),
        (r"\bgas\s*consumption\b", 9),
        (r"\bcity\s*gas\b", 8),
        (r"\bcng\b", 5),
        (r"\bcalorific\s*value\b", 7),
    ],
    "Telecom Bill": [
        (r"\bmobile\s*(?:number|bill)\b", 10),
        (r"\bcall\s*charges?\b", 8),
        (r"\bdata\s*usage\b", 9),
        (r"\bsms\s*charges?\b", 7),
        (r"\broaming\b", 6),
        (r"\bbroadband\b", 8),
        (r"\binternet\b", 5),
        (r"\btelecom\b", 8),
        (r"\brecharge\b", 5),
        (r"\btalktime\b", 7),
        (r"\bmsisdn\b", 9),
        (r"\bvoice\s*calls?\b", 6),
    ],
}

# Labels to skip when detecting provider (first line often contains these)
SKIP_LABELS: List[str] = [
    "bill", "invoice", "receipt", "statement", "tax invoice",
    "consumer copy", "customer copy", "original", "duplicate",
    "bill date", "date", "period", "month", "payment",
]


# =============================================================================
# FIELD EXTRACTION PATTERNS
# =============================================================================

# All patterns use raw strings to avoid SyntaxWarning
FIELD_PATTERNS: Dict[str, List[str]] = {
    "consumer_number": [
        r"(?:consumer\s*(?:no|number|id)|account\s*(?:no|number|id)|"
        r"ca\s*(?:no|number)|crn|customer\s*(?:no|number|id)|"
        r"connection\s*(?:no|number)|service\s*(?:no|number)|"
        r"k\s*no|contract\s*(?:no|number))"
        r"\s*[:\-.]?\s*([A-Z0-9\-/]+)",
    ],
    "meter_number": [
        r"(?:meter\s*(?:no|number|#)|mtr\s*(?:no|number))"
        r"\s*[:\-.]?\s*([A-Z0-9\-/]+)",
    ],
    "billing_unit": [
        r"(?:billing\s*unit|bu\s*(?:no|number)?|division)"
        r"\s*[:\-.]?\s*([A-Z0-9\-/\s]+?)(?=\s{2,}|\n|$)",
    ],
    "tariff": [
        r"(?:tariff|category|plan|rate\s*category|connection\s*type|"
        r"consumer\s*category|type\s*of\s*connection|supply\s*type)"
        r"\s*[:\-.]?\s*([A-Za-z0-9\-\s/()]+?)(?=\s{2,}|\n|$)",
    ],
    "bill_date": [
        r"(?:bill\s*date|invoice\s*date|billing\s*date|date\s*of\s*bill|"
        r"statement\s*date)"
        r"\s*[:\-.]?\s*(\d{1,2}[\s./\-]\w{2,9}[\s./\-]\d{2,4}|\d{1,2}/\d{1,2}/\d{2,4})",
    ],
    "due_date": [
        r"(?:due\s*date|payment\s*due|last\s*date|pay\s*(?:by|before)|"
        r"payable\s*(?:by|before)|due\s*on)"
        r"\s*[:\-.]?\s*(\d{1,2}[\s./\-]\w{2,9}[\s./\-]\d{2,4}|\d{1,2}/\d{1,2}/\d{2,4})",
    ],
    "bill_amount": [
        # MSEDCL specific format: "Bill Amount Rs: 500.00"
        r"bill\s*amount\s*rs\.?\s*:\s*([\d,]+\.?\d*)",
        # Generic patterns
        r"(?:bill\s*amount|total\s*amount|amount\s*(?:due|payable)|"
        r"net\s*(?:amount|payable)|current\s*(?:bill|dues)|"
        r"payable\s*amount|grand\s*total|total\s*(?:dues|bill))"
        r"\s*[:\-.]?\s*(?:rs\.?|inr|₹)?\s*([\d,]+\.?\d*)",
        r"(?:rs\.?|inr|₹)\s*([\d,]+\.?\d*)\s*(?:only)?",
    ],
    "billing_period": [
        r"(?:bill(?:ing)?\s*period|period|statement\s*period|"
        r"consumption\s*period|from\s*[\-:]\s*to)"
        r"\s*[:\-.]?\s*(.+?)(?=\s{2,}|\n|$)",
    ],
    "units": [
        r"(?:units?\s*consumed|consumption|units?|usage|"
        r"total\s*units?|energy\s*consumed)"
        r"\s*[:\-.]?\s*(\d+\.?\d*)\s*(?:kwh|units?|kvah)?",
    ],
    "current_reading": [
        r"(?:current\s*reading|present\s*reading|"
        r"curr(?:ent)?\.?\s*rdg|pres(?:ent)?\.?\s*rdg|this\s*reading)"
        r"\s*[:\-.]?\s*(\d+\.?\d*)",
    ],
    "previous_reading": [
        r"(?:previous\s*reading|prev(?:ious)?\.?\s*reading|"
        r"prev\.?\s*rdg|last\s*reading)"
        r"\s*[:\-.]?\s*(\d+\.?\d*)",
    ],
    "sanction_load": [
        r"(?:sanct(?:ion)?(?:ed)?\.?\s*load|sanctioned\s*load|"
        r"connected\s*load|contract\s*demand|approved\s*load)"
        r"\s*[:\-.]?\s*(\d+\.?\d*)\s*(?:kw|kva)?",
    ],
    "security_deposit": [
        r"(?:security\s*deposit|sd\s*(?:amount)?|"
        r"consumption\s*security|meter\s*security)"
        r"\s*[:\-.]?\s*(?:rs\.?|inr|₹)?\s*([\d,]+\.?\d*)",
    ],
    "dtc_no": [
        r"(?:dtc\s*(?:no|number)?|bp\s*(?:no|number)?|"
        r"transformer|feeder\s*(?:no|code))"
        r"\s*[:\-.]?\s*([A-Z0-9\-/]+)",
    ],
    "name": [
        r"(?:consumer\s*name|customer\s*name|name\s*of\s*(?:consumer|customer)|"
        r"account\s*holder|subscriber\s*name|billing\s*name|party\s*name)"
        r"\s*[:\-.]?\s*([A-Za-z\s.]+?)(?=\s{2,}|\n|$)",
    ],
    "address": [
        r"(?:service\s*address|supply\s*address|installation\s*address|"
        r"consumer\s*address|premises\s*address|billing\s*address)"
        r"\s*[:\-.]?\s*(.+?)(?=\n\n|\n[A-Z]|\s{3,}|$)",
    ],
    "mobile": [
        r"(?:mobile|phone|contact|cell|mob)"
        r"\s*(?:no|number)?\.?\s*[:\-.]?\s*(\+?91[\s\-]?)?([6-9]\d{9})",
    ],
}


# =============================================================================
# TEXT PREPROCESSING
# =============================================================================

def preprocess_text(text: str) -> str:
    """
    Clean and normalize extracted text.
    
    - Remove control characters (except newlines, tabs)
    - Normalize whitespace
    - Remove excessive blank lines
    """
    if not text:
        return ""
    
    # Remove control characters except newline and tab
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
    
    # Normalize various Unicode spaces to regular space
    text = re.sub(r'[\u00a0\u2000-\u200b\u202f\u205f\u3000]', ' ', text)
    
    # Normalize multiple spaces (but preserve single newlines)
    text = re.sub(r"[^\S\r\n]+", " ", text)    # ← Fixed forever, no warning
    
    # Remove excessive blank lines (more than 2)
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Strip leading/trailing whitespace from each line
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)
    
    return text.strip()


# =============================================================================
# TEXT EXTRACTION
# =============================================================================

def load_text_from_pdf(
    file_path: str,
    use_ocr: bool = False,
    ocr_first: bool = False,
    ocr_dpi: int = 300,
    min_text_length: int = 100,
) -> str:
    """
    Extract text from a PDF file.
    
    Args:
        file_path: Path to PDF file
        use_ocr: Enable OCR fallback for pages with little/no text
        ocr_first: Force OCR on every page
        ocr_dpi: DPI for OCR rendering (higher = better quality, slower)
        min_text_length: Minimum characters for text extraction to be considered valid
    
    Returns:
        Extracted text content
    """
    try:
        doc = fitz.open(file_path)
    except Exception as e:
        raise RuntimeError(f"Failed to open PDF '{file_path}': {e}")
    
    all_text_parts: List[str] = []
    
    try:
        for page_num, page in enumerate(doc):
            page_text = ""
            
            # First, try native text extraction (unless ocr_first is set)
            if not ocr_first:
                try:
                    native_text = page.get_text("text")
                    page_text = preprocess_text(native_text)
                except Exception:
                    page_text = ""
            
            # OCR fallback if text is too short or ocr_first is enabled
            if use_ocr or ocr_first:
                need_ocr = ocr_first or len(page_text.strip()) < min_text_length
                
                if need_ocr:
                    try:
                        # Render page at higher resolution for better OCR
                        zoom = ocr_dpi / 72  # 72 is default DPI
                        matrix = fitz.Matrix(zoom, zoom)
                        pix = page.get_pixmap(matrix=matrix, alpha=False)
                        
                        # Convert to PIL Image
                        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                        
                        # OCR with Tesseract
                        ocr_text = pytesseract.image_to_string(
                            img,
                            lang='eng',
                            config='--psm 6'  # Assume uniform text block
                        )
                        ocr_text = preprocess_text(ocr_text)
                        
                        # Merge native + OCR if both have content
                        if ocr_first:
                            page_text = ocr_text
                        elif len(ocr_text) > len(page_text):
                            page_text = ocr_text
                        
                    except pytesseract.TesseractNotFoundError:
                        raise RuntimeError(
                            "Tesseract OCR not found. Please install Tesseract:\n"
                            "  Windows: https://github.com/UB-Mannheim/tesseract/wiki\n"
                            "  Linux: sudo apt install tesseract-ocr\n"
                            "  macOS: brew install tesseract"
                        )
                    except Exception as e:
                        # Log but continue with native text if available
                        if not page_text:
                            raise RuntimeError(f"OCR failed on page {page_num + 1}: {e}")
            
            if page_text:
                all_text_parts.append(page_text)
    
    finally:
        doc.close()
    
    return '\n\n'.join(all_text_parts)


def load_text_from_image(file_path: str) -> str:
    """
    Extract text from an image file using OCR.
    
    Args:
        file_path: Path to image file (PNG, JPG, JPEG, TIFF, BMP)
    
    Returns:
        Extracted text content
    """
    try:
        img = Image.open(file_path)
    except Exception as e:
        raise RuntimeError(f"Failed to open image '{file_path}': {e}")
    
    try:
        # Convert to RGB if necessary (handles RGBA, palette, etc.)
        if img.mode not in ('L', 'RGB'):
            img = img.convert('RGB')
        
        # OCR with Tesseract
        text = pytesseract.image_to_string(
            img,
            lang='eng',
            config='--psm 6'  # Assume uniform text block
        )
        return preprocess_text(text)
    
    except pytesseract.TesseractNotFoundError:
        raise RuntimeError(
            "Tesseract OCR not found. Please install Tesseract:\n"
            "  Windows: https://github.com/UB-Mannheim/tesseract/wiki\n"
            "  Linux: sudo apt install tesseract-ocr\n"
            "  macOS: brew install tesseract"
        )
    except Exception as e:
        raise RuntimeError(f"OCR failed on image '{file_path}': {e}")
    finally:
        img.close()


def load_text(
    file_path: str,
    use_ocr: bool = False,
    ocr_first: bool = False
) -> str:
    """
    Load text from a file (PDF or image).
    
    Args:
        file_path: Path to file
        use_ocr: Enable OCR fallback for PDFs
        ocr_first: Force OCR on all PDF pages
    
    Returns:
        Extracted text
    """
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    if not path.is_file():
        raise ValueError(f"Not a file: {file_path}")
    
    suffix = path.suffix.lower()
    
    if suffix == '.pdf':
        return load_text_from_pdf(file_path, use_ocr, ocr_first)
    elif suffix in ('.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp'):
        if not use_ocr and not ocr_first:
            raise ValueError(
                f"Image files require OCR. Use --ocr flag for: {file_path}"
            )
        return load_text_from_image(file_path)
    else:
        raise ValueError(f"Unsupported file format: {suffix}")


# =============================================================================
# BILL TYPE DETECTION
# =============================================================================

def detect_bill_type(text: str) -> str:
    """
    Detect the type of utility bill based on content.
    
    Uses keyword matching with weights to determine the most likely bill type.
    
    Args:
        text: Extracted bill text
    
    Returns:
        Bill type string
    """
    if not text:
        return "Utility Bill"
    
    text_lower = text.lower()
    scores: Dict[str, int] = {}
    
    for bill_type, keywords in BILL_TYPE_KEYWORDS.items():
        score = 0
        for pattern, weight in keywords:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            score += len(matches) * weight
        scores[bill_type] = score
    
    if not scores:
        return "Utility Bill"
    
    best_type = max(scores, key=scores.get)
    best_score = scores[best_type]
    
    # Require minimum confidence
    if best_score < 10:
        return "Utility Bill"
    
    return best_type


# =============================================================================
# PROVIDER DETECTION
# =============================================================================

def detect_provider(text: str) -> Optional[str]:
    """
    Detect the utility provider from bill text.
    
    Checks against known providers first, then tries to extract from header.
    
    Args:
        text: Extracted bill text
    
    Returns:
        Provider name or None if not detected
    """
    if not text:
        return None
    
    text_lower = text.lower()
    
    # Check against known providers
    for provider_name, synonyms in KNOWN_PROVIDERS.items():
        for synonym in synonyms:
            if synonym.lower() in text_lower:
                return provider_name
    
    # Try to extract from first few lines (usually contains company name)
    lines = text.strip().split('\n')[:10]  # First 10 lines
    
    for line in lines:
        line_clean = line.strip()
        
        # Skip empty lines and common labels
        if not line_clean or len(line_clean) < 3:
            continue
        
        line_lower = line_clean.lower()
        
        # Skip if line contains only common labels
        if any(label in line_lower for label in SKIP_LABELS):
            continue
        
        # Skip lines that look like dates, amounts, or reference numbers
        if re.match(r'^[\d/\-.,\s]+$', line_clean):
            continue
        if re.match(r'^(?:rs\.?|inr|₹)\s*[\d,]+', line_clean, re.IGNORECASE):
            continue
        
        # Look for lines that might be company names (mixed case, proper nouns)
        # Usually company names are in title case or uppercase
        if (line_clean.isupper() or line_clean.istitle()) and len(line_clean) > 5:
            # Remove common suffixes
            provider = re.sub(
                r'\s*(?:ltd\.?|limited|pvt\.?|private|inc\.?|corp\.?|llp)\.?\s*$',
                '',
                line_clean,
                flags=re.IGNORECASE
            ).strip()
            
            if provider and len(provider) > 3:
                return provider
    
    return None


# =============================================================================
# DATE PARSING
# =============================================================================

def parse_date_safe(date_str: str) -> str:
    """
    Parse and normalize a date string to ISO format (YYYY-MM-DD).
    
    Handles various formats including DD/MM/YYYY, DD-MMM-YYYY, etc.
    Returns the original string if parsing fails.
    
    Args:
        date_str: Date string to parse
    
    Returns:
        ISO formatted date or original string
    """
    if not date_str:
        return ""
    
    # Clean up the string
    date_str = date_str.strip()
    date_str = re.sub(r'\s+', ' ', date_str)
    
    # Handle common Indian formats (DD/MM/YYYY, DD-MM-YYYY)
    # dateutil defaults to MM/DD/YYYY, so we need to be explicit
    
    # Try DD/MM/YYYY or DD-MM-YYYY first
    match = re.match(r'^(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2,4})$', date_str)
    if match:
        day, month, year = match.groups()
        day, month = int(day), int(month)
        
        # If day > 12, it's definitely DD/MM/YYYY
        # If month > 12, it might be MM/DD/YYYY but that's invalid
        if day <= 31 and month <= 12:
            try:
                year = int(year)
                if year < 100:
                    year += 2000 if year < 50 else 1900
                return f"{year:04d}-{month:02d}-{day:02d}"
            except ValueError:
                pass
    
    # Try parsing with dateutil
    try:
        parsed = date_parser.parse(date_str, dayfirst=True, fuzzy=True)
        return parsed.strftime("%Y-%m-%d")
    except (ParserError, ValueError, OverflowError):
        pass
    
    # Return original if all parsing fails
    return date_str


def parse_amount(amount_str: str) -> Optional[float]:
    """
    Parse an amount string to float.
    
    Handles formats like "1,234.56", "Rs. 1234", "₹ 1,234.56", etc.
    
    Args:
        amount_str: Amount string to parse
    
    Returns:
        Float amount or None if parsing fails
    """
    if not amount_str:
        return None
    
    # Remove currency symbols and extra spaces
    cleaned = re.sub(r'[₹$€£]|rs\.?|inr|only', '', amount_str, flags=re.IGNORECASE)
    cleaned = cleaned.strip()
    
    # Remove thousands separators (commas, spaces) but keep decimal point
    # Handle Indian numbering system (1,00,000.00)
    cleaned = re.sub(r',', '', cleaned)
    
    try:
        return float(cleaned)
    except ValueError:
        return None


# =============================================================================
# FIELD EXTRACTION
# =============================================================================

def extract_field(text: str, field_name: str) -> Optional[str]:
    """
    Extract a single field from text using defined patterns.
    
    Args:
        text: Source text
        field_name: Name of field to extract
    
    Returns:
        Extracted value or None
    """
    patterns = FIELD_PATTERNS.get(field_name, [])
    
    for pattern in patterns:
        try:
            matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
            if matches:
                # Take the last group of the first match if it's a tuple
                match = matches[0]
                if isinstance(match, tuple):
                    # Get the last non-empty group
                    for group in reversed(match):
                        if group and group.strip():
                            return group.strip()
                else:
                    return match.strip() if match else None
        except re.error:
            continue
    
    return None


def extract_msedcl_dates(text: str):
    # MSEDCL uses DD-MM-YYYY format
    bill_match = re.search(r"Bill\s*Date\s*[:\-]?\s*(\d{2}-\d{2}-\d{4})", text)
    due_match = re.search(r"Due\s*Date\s*[:\-]?\s*(\d{2}-\d{2}-\d{4})", text)
    return (
        bill_match.group(1) if bill_match else None,
        due_match.group(1) if due_match else None
    )

def extract_fields(text: str) -> Dict[str, Any]:
    """
    Extract all fields from bill text.
    
    Args:
        text: Extracted bill text
    
    Returns:
        Dictionary with all extracted fields
    """
    result: Dict[str, Any] = {
        "document_type": None,
        "provider": None,
        "name": None,
        "address": None,
        "mobile": None,
        "consumer_number": None,
        "meter_number": None,
        "billing_unit": None,
        "tariff": None,
        "bill_date": None,
        "due_date": None,
        "bill_amount": None,
        "billing_period": None,
        "units": None,
        "current_reading": None,
        "previous_reading": None,
        "sanction_load": None,
        "security_deposit": None,
        "dtc_no": None,
    }
    
    if not text:
        return result
    
    # Detect document type and provider first
    result["document_type"] = detect_bill_type(text)
    result["provider"] = detect_provider(text)

    if result["provider"] == "MSEDCL":
        bill_d, due_d = extract_msedcl_dates(text)
        if bill_d:
            result["bill_date"] = date_parser.parse(bill_d, dayfirst=True).strftime("%Y-%m-%d")
        if due_d:
            result["due_date"] = date_parser.parse(due_d, dayfirst=True).strftime("%Y-%m-%d")
    
    # Extract each field
    for field_name in FIELD_PATTERNS:
        value = extract_field(text, field_name)
        if value:
            result[field_name] = value
    
    # Post-process dates
    if result["bill_date"]:
        result["bill_date"] = parse_date_safe(result["bill_date"])
    
    if result["due_date"]:
        result["due_date"] = parse_date_safe(result["due_date"])
    
    # Post-process amounts
    if result["bill_amount"]:
        amount = parse_amount(result["bill_amount"])
        if amount is not None:
            result["bill_amount"] = amount
    
    if result["security_deposit"]:
        amount = parse_amount(result["security_deposit"])
        if amount is not None:
            result["security_deposit"] = amount
    
    # Post-process numeric fields
    for field in ["units", "current_reading", "previous_reading", "sanction_load"]:
        if result[field]:
            try:
                value = float(result[field].replace(',', ''))
                result[field] = value
            except (ValueError, AttributeError):
                pass  # Keep as string
    
    # Clean up text fields
    for field in ["name", "address", "tariff", "billing_unit", "billing_period"]:
        if result[field]:
            # Remove excessive whitespace
            result[field] = ' '.join(result[field].split())
    
    return result




# =============================================================================
# FILE PROCESSING
# =============================================================================

def process_path(
    file_path: str,
    use_ocr: bool = False,
    ocr_first: bool = False
) -> Dict[str, Any]:
    """
    Process a single file and extract bill data.
    
    Args:
        file_path: Path to file
        use_ocr: Enable OCR fallback
        ocr_first: Force OCR on all pages
    
    Returns:
        Extracted data dictionary with metadata
    """
    path = Path(file_path)
    
    result = {
        "source_file": str(path.absolute()),
        "filename": path.name,
        "extraction_successful": False,
        "error": None,
        "raw_text_length": 0,
        "data": {},
    }
    
    try:
        # Load text
        text = load_text(file_path, use_ocr, ocr_first)
        result["raw_text_length"] = len(text)
        
        if not text.strip():
            result["error"] = "No text extracted from file"
            return result
        
        # Extract fields
        data = extract_fields(text)
        result["data"] = data
        result["extraction_successful"] = True
        
    except FileNotFoundError as e:
        result["error"] = str(e)
    except ValueError as e:
        result["error"] = str(e)
    except RuntimeError as e:
        result["error"] = str(e)
    except Exception as e:
        result["error"] = f"Unexpected error: {e}"
    
    return result


def process_dir(
    dir_path: str,
    pattern: str = "*.pdf",
    use_ocr: bool = False,
    ocr_first: bool = False
) -> List[Dict[str, Any]]:
    """
    Process all matching files in a directory.
    
    Args:
        dir_path: Path to directory
        pattern: Glob pattern for file matching
        use_ocr: Enable OCR fallback
        ocr_first: Force OCR on all pages
    
    Returns:
        List of extraction results
    """
    path = Path(dir_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Directory not found: {dir_path}")
    
    if not path.is_dir():
        raise ValueError(f"Not a directory: {dir_path}")
    
    results: List[Dict[str, Any]] = []
    files = list(path.glob(pattern))
    
    if not files:
        print(f"No files matching '{pattern}' found in: {dir_path}", file=sys.stderr)
        return results
    
    print(f"Processing {len(files)} file(s)...", file=sys.stderr)
    
    for file_path in sorted(files):
        print(f"  Processing: {file_path.name}", file=sys.stderr)
        result = process_path(str(file_path), use_ocr, ocr_first)
        results.append(result)
        
        if result["error"]:
            print(f"    Error: {result['error']}", file=sys.stderr)
        else:
            doc_type = result["data"].get("document_type", "Unknown")
            print(f"    Detected: {doc_type}", file=sys.stderr)
    
    return results


def write_json(data: Any, output_path: str) -> None:
    """Write data to JSON file."""
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Output written to: {output_path}", file=sys.stderr)
    except Exception as e:
        print(f"Error writing to {output_path}: {e}", file=sys.stderr)


# =============================================================================
# CLI MAIN
# =============================================================================

def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Extract structured data from utility bills (PDF/images)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process a single PDF:
  python bill_extractor.py "D:/bills/electricity.pdf" --stdout

  # Process a scanned PDF with OCR:
  python bill_extractor.py "D:/bills/scan.pdf" --ocr --stdout

  # Process an image:
  python bill_extractor.py "D:/bills/water_bill.png" --ocr --stdout

  # Process all PDFs in a directory:
  python bill_extractor.py "D:/bills/" --pattern "*.pdf" --ocr

  # Force OCR on all pages:
  python bill_extractor.py "D:/bills/mixed.pdf" --ocr-first --stdout
        """
    )
    
    parser.add_argument(
        "input",
        help="Path to PDF/image file or directory"
    )
    
    parser.add_argument(
        "--ocr",
        action="store_true",
        help="Enable OCR fallback for PDFs with little/no text"
    )
    
    parser.add_argument(
        "--ocr-first",
        action="store_true",
        help="Force OCR on every PDF page (implies --ocr)"
    )
    
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="Print JSON to console instead of writing to file"
    )
    
    parser.add_argument(
        "--pattern",
        default="*.pdf",
        help="File pattern for directory mode (default: *.pdf)"
    )
    
    parser.add_argument(
        "--pretty",
        action="store_true",
        default=True,
        help="Pretty-print JSON output (default: True)"
    )
    
    args = parser.parse_args()
    
    # Normalize path (handle Windows backslashes)
    input_path = Path(args.input)
    
    # OCR-first implies OCR
    use_ocr = args.ocr or args.ocr_first
    ocr_first = args.ocr_first
    
    try:
        if input_path.is_dir():
            # Directory mode
            results = process_dir(
                str(input_path),
                args.pattern,
                use_ocr,
                ocr_first
            )
            
            if args.stdout:
                # Print all results as JSON array
                indent = 2 if args.pretty else None
                print(json.dumps(results, indent=indent, ensure_ascii=False))
            else:
                # Write individual JSON files
                for result in results:
                    if result["extraction_successful"]:
                        source = Path(result["source_file"])
                        output_path = source.with_suffix('.json')
                        write_json(result, str(output_path))
            
            # Return error code if any extraction failed
            failed = sum(1 for r in results if not r["extraction_successful"])
            if failed:
                print(f"\n{failed}/{len(results)} file(s) had errors.", file=sys.stderr)
                return 1 if failed == len(results) else 0
        
        else:
            # Single file mode
            result = process_path(str(input_path), use_ocr, ocr_first)
            
            if args.stdout:
                indent = 2 if args.pretty else None
                print(json.dumps(result, indent=indent, ensure_ascii=False))
            else:
                output_path = input_path.with_suffix('.json')
                write_json(result, str(output_path))
            
            if not result["extraction_successful"]:
                print(f"Error: {result['error']}", file=sys.stderr)
                return 1
    
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    
    return 0


if __name__ == "__main__":
    sys.exit(main())