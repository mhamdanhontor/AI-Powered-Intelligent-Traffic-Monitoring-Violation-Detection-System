"""
Pakistan number-plate format validation and normalization.
Supports common provincial / ICT / motorcycle patterns used in demos and OCR post-processing.
"""

from __future__ import annotations

import re
from typing import Optional, Tuple


# Common Pakistan plate patterns (letters + digits, with optional hyphen)
PK_PATTERNS = [
    # e.g. LHR-1234, LEB-8921, ICT-4420, RWP-123
    re.compile(r"^([A-Z]{2,3})-?(\d{1,4})$"),
    # e.g. MN-7104 motorcycle style
    re.compile(r"^([A-Z]{2})-?(\d{3,4})$"),
    # e.g. ABC-1234 older style
    re.compile(r"^([A-Z]{3})-?(\d{3,4})$"),
    # Islamabad / new series sometimes  AA-1234
    re.compile(r"^([A-Z]{1,3})-?(\d{2,4})$"),
]

PROVINCE_HINTS = {
    "LHR": "Punjab (Lahore)",
    "LEB": "Punjab",
    "RWP": "Punjab (Rawalpindi)",
    "FSD": "Punjab (Faisalabad)",
    "MUL": "Punjab (Multan)",
    "MN": "Punjab (Multan)",
    "KHI": "Sindh (Karachi)",
    "ICT": "Islamabad Capital Territory",
    "ISB": "Islamabad Capital Territory",
    "PES": "Khyber Pakhtunkhwa (Peshawar)",
    "QT": "Balochistan (Quetta)",
}


def normalize_plate(raw: Optional[str]) -> str:
    if not raw:
        return ""
    text = str(raw).upper().strip()
    text = re.sub(r"[^A-Z0-9\-]", "", text)
    text = text.replace("--", "-")
    return text


def validate_pk_plate(raw: Optional[str]) -> Tuple[bool, str, dict]:
    """
    Returns (is_valid, normalized_plate, meta).
    """
    normalized = normalize_plate(raw)
    if not normalized or len(normalized) < 4:
        return False, normalized, {"reason": "too_short"}

    compact = normalized.replace("-", "")
    for pattern in PK_PATTERNS:
        match = pattern.match(normalized) or pattern.match(
            f"{compact[:3]}-{compact[3:]}" if len(compact) > 3 else compact
        )
        if match:
            prefix, digits = match.group(1), match.group(2)
            formatted = f"{prefix}-{digits}"
            return True, formatted, {
                "prefix": prefix,
                "digits": digits,
                "region_hint": PROVINCE_HINTS.get(prefix, "Pakistan"),
                "format": "PK_STANDARD",
            }

    # Soft accept: alphanumeric 5–10 chars (OCR noise tolerance)
    if 5 <= len(compact) <= 10 and any(c.isalpha() for c in compact) and any(c.isdigit() for c in compact):
        letters = "".join(c for c in compact if c.isalpha())
        digits = "".join(c for c in compact if c.isdigit())
        if letters and digits:
            formatted = f"{letters}-{digits}"
            return True, formatted, {
                "prefix": letters,
                "digits": digits,
                "region_hint": PROVINCE_HINTS.get(letters, "Pakistan (fuzzy)"),
                "format": "PK_FUZZY",
            }

    return False, normalized, {"reason": "no_pattern_match"}


def postprocess_ocr_plate(raw: Optional[str]) -> Optional[str]:
    ok, formatted, _ = validate_pk_plate(raw)
    if ok:
        return formatted
    normalized = normalize_plate(raw)
    return normalized or None
