import re
from typing import List, Dict


class ContentExtractor:
    """Extracts paragraphs and other content from PDF text."""

    @staticmethod
    def extract_paragraphs(text: str) -> List[Dict[str, str]]:
        paragraphs = []

        # Pattern to match paragraph titles and content
        # Matches "Paragraph 1:", "Paragraph 2:", etc.
        paragraph_pattern = r'(Paragraph\s+\d+)[:\s]*\n*(.+?)(?=Paragraph\s+\d+|$)'

        matches = re.findall(
            paragraph_pattern,
            text,
            re.IGNORECASE | re.DOTALL
        )

        for title, content in matches:
            # Clean up the text
            cleaned_text = ContentExtractor._clean_text(content)

            if cleaned_text:
                paragraphs.append({
                    "title": title.strip(),
                    "text": cleaned_text
                })

        return paragraphs

    @staticmethod
    def _clean_text(text: str) -> str:
        # Remove excessive whitespace
        text = ' '.join(text.strip().split())

        # Remove common PDF artifacts (just sanity checks)
        text = text.replace('\x00', '')
        text = text.replace('\ufffd', '')

        return text
