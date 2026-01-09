import re
from typing import Optional


class MetadataExtractor:
    """Extracts metadata like revision dates and numbers from PDF text."""

    DATE_PATTERNS = [
        r'Revision\s+Date[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'Date[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'Revision\s+Date[:\s]+([A-Za-z]+\s+\d{1,2},?\s+\d{4})',
        r'Date[:\s]+([A-Za-z]+\s+\d{1,2},?\s+\d{4})',
        r'(?:^|\n)(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})(?:\n|$)',
    ]

    REVISION_PATTERNS = [
        r'Revision\s+Number[:\s]+([A-Za-z0-9.]+)',
        r'Rev(?:ision)?[:\s]+([A-Za-z0-9.]+)',
        r'Version[:\s]+([A-Za-z0-9.]+)',
        r'v\.?\s*([0-9.]+)',
    ]

    @classmethod
    def extract_date(cls, text: str) -> Optional[str]:
        for pattern in cls.DATE_PATTERNS:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return None

    @classmethod
    def extract_revision_number(cls, text: str) -> Optional[str]:
        for pattern in cls.REVISION_PATTERNS:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return None
