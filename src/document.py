from pathlib import Path
from typing import Dict, Any

import pdfplumber

from src.extractors.content_extractor import ContentExtractor
from src.extractors.metadata_extractor import MetadataExtractor


class PDFDocument:
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self.file_name = self.file_path.name
        self.revision_date = None
        self.revision_number = None
        self.paragraphs = []
        self.images = []
        self.raw_text = ""

    def extract_content(self) -> bool:
        try:
            with pdfplumber.open(self.file_path) as pdf:
                full_text = ""
                image_count = 0

                # Extract text and count images from all pages
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        full_text += text + "\n"

                    if hasattr(page, 'images'):
                        image_count += len(page.images)

                self.raw_text = full_text

                # Create image entries
                self.images = [{"exists": True} for _ in range(image_count)]

            # Parse metadata and content
            self._extract_metadata()
            self._extract_content()

            return True

        except Exception as e:
            raise RuntimeError(f"Failed to extract content from {self.file_name}: {e}")

    def _extract_metadata(self):
        self.revision_date = MetadataExtractor.extract_date(self.raw_text)
        self.revision_number = MetadataExtractor.extract_revision_number(self.raw_text)

    def _extract_content(self):
        self.paragraphs = ContentExtractor.extract_paragraphs(self.raw_text)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "fileName": self.file_name,
            "revisionDate": self.revision_date or "",
            "revisionNumber": self.revision_number or "",
            "paragraphs": self.paragraphs,
            "images": self.images
        }

    def get_content_hash(self) -> str:
        """
        Generate a hash of the document content for comparison.

        Returns:
            String representation of document content
        """
        content = f"{self.revision_date}|{self.revision_number}|"
        content += "|".join([p["text"] for p in self.paragraphs])
        return content

    def get_text_content(self) -> str:
        return " ".join([p["text"] for p in self.paragraphs])

    def __repr__(self) -> str:
        return f"PDFDocument(file='{self.file_name}', rev={self.revision_number})"