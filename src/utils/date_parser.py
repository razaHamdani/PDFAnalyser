from datetime import datetime
from typing import Optional


class DateParser:
    # Common date formats to try
    DATE_FORMATS = [
        '%m/%d/%Y',  # 12/31/2024
        '%m-%d-%Y',  # 12-31-2024
        '%d/%m/%Y',  # 31/12/2024
        '%d-%m-%Y',  # 31-12-2024
        '%m/%d/%y',  # 12/31/24
        '%m-%d-%y',  # 12-31-24
        '%d/%m/%y',  # 31/12/24
        '%d-%m-%y',  # 31-12-24
        '%B %d, %Y',  # December 31, 2024
        '%b %d, %Y',  # Dec 31, 2024
        '%B %d %Y',  # December 31 2024
        '%b %d %Y',  # Dec 31 2024
        '%Y-%m-%d',  # 2024-12-31
        '%Y/%m/%d',  # 2024/12/31
    ]

    @classmethod
    def parse_date(cls, date_str: str) -> Optional[datetime]:
        if not date_str:
            return None

        date_str = date_str.strip()

        for fmt in cls.DATE_FORMATS:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue

        return None

    @classmethod
    def format_date(cls, date_obj: datetime, format_str: str = '%Y-%m-%d') -> str:
        if not date_obj:
            return ""

        return date_obj.strftime(format_str)