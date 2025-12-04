import re
from typing import Dict, Any, List

def extract_entities_nlp(text: str) -> Dict[str, Any]:
    """
    Extracts entities using regex patterns to mimic NLP NER.
    Optimized for Python 3.13 compatibility where spaCy wheels are missing.
    """
    entities = {
        "dates": [],
        "orgs": [],
        "money": [],
        "gpe": []
    }
    
    # 1. Dates
    # Matches: DD/MM/YYYY, DD-MM-YYYY, DD MMM YYYY, etc.
    date_patterns = [
        r'\b\d{1,2}[/\.-]\d{1,2}[/\.-]\d{2,4}\b',
        r'\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4}\b'
    ]
    for pat in date_patterns:
        matches = re.findall(pat, text, re.IGNORECASE)
        entities["dates"].extend(matches)

    # 2. Money
    # Matches: Rs. 123, INR 123, ₹ 123
    money_pattern = r'(?:Rs\.?|₹|INR)\s*\d+(?:,\d+)*(?:\.\d+)?'
    entities["money"] = re.findall(money_pattern, text, re.IGNORECASE)

    # 3. Organizations (Heuristic)
    # Look for common utility keywords and capture surrounding words
    # e.g., "Tata Power", "Adani Electricity", "Mahanagar Gas Ltd"
    utility_keywords = [
        "Power", "Energy", "Electric", "Electricity", "Gas", "Supply", 
        "Corporation", "Limited", "Ltd", "Vitaran", "Nigam", "Board",
        "MSEDCL", "Mahadiscom"
    ]
    
    # Pattern: Capitalized words ending with or containing a utility keyword
    # This is a simplification but works for many bill headers
    lines = text.split('\n')
    for line in lines:
        line = line.strip()
        # Check if line contains a utility keyword
        if any(k.lower() in line.lower() for k in utility_keywords):
            # If the line is short (likely a header/title), treat it as an ORG
            if len(line) < 50 and len(line) > 3:
                entities["orgs"].append(line)

    return entities

def refine_data_with_nlp(text: str, current_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Refines the regex-extracted data using our lightweight NLP insights.
    """
    nlp_data = extract_entities_nlp(text)
    
    # 1. Refine Provider (ORG)
    if not current_data.get("provider") and nlp_data["orgs"]:
        # Pick the most likely provider (e.g., one with 'Limited' or 'Power')
        # Sort by length, assuming longer names are more specific
        sorted_orgs = sorted(nlp_data["orgs"], key=len, reverse=True)
        current_data["provider"] = sorted_orgs[0]

    # 2. Refine Date
    if not current_data.get("date") and nlp_data["dates"]:
        current_data["date"] = nlp_data["dates"][0]
        
    # 3. Refine Amount (Cross-check)
    # If we found money entities but no amount, try to parse one
    if not current_data.get("amount") and nlp_data["money"]:
        try:
            # Take the largest value found
            amounts = []
            for m in nlp_data["money"]:
                # Extract number
                num_str = re.sub(r'[^\d.]', '', m)
                if num_str:
                    amounts.append(float(num_str))
            if amounts:
                current_data["amount"] = max(amounts)
        except:
            pass

    return current_data
