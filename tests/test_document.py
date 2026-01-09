from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from src.document import PDFDocument


class TestPDFDocument:
    """Test suite for PDFDocument class."""

    def test_init(self):
        doc = PDFDocument("test.pdf")

        assert doc.file_name == "test.pdf"
        assert doc.revision_date is None
        assert doc.revision_number is None
        assert doc.paragraphs == []
        assert doc.images == []
        assert doc.raw_text == ""

    def test_init_with_path(self):
        doc = PDFDocument("/path/to/document.pdf")

        assert doc.file_name == "document.pdf"
        assert isinstance(doc.file_path, Path)

    @patch('src.document.pdfplumber.open')
    @patch('src.document.MetadataExtractor')
    @patch('src.document.ContentExtractor')
    def test_extract_content_success(self, mock_content: object, mock_metadata: object, mock_pdfplumber: object) -> object:
        # Setup mocks
        mock_page = Mock()
        mock_page.extract_text.return_value = "Sample text content"
        mock_page.images = [{"img": "data1"}, {"img": "data2"}]

        mock_pdf = Mock()
        mock_pdf.pages = [mock_page]
        mock_pdfplumber.return_value.__enter__.return_value = mock_pdf

        mock_metadata.extract_date.return_value = "12/15/2024"
        mock_metadata.extract_revision_number.return_value = "2.1"
        mock_content.extract_paragraphs.return_value = [
            {"title": "Paragraph 1", "text": "Content"}
        ]

        doc = PDFDocument("test.pdf")
        result = doc.extract_content()

        assert result is True
        assert doc.raw_text == "Sample text content\n"
        assert len(doc.images) == 2
        assert all(img["exists"] for img in doc.images)

    @patch('src.document.pdfplumber.open')
    def test_extract_content_failure(self, mock_pdfplumber):
        mock_pdfplumber.side_effect = Exception("PDF error")

        doc = PDFDocument("test.pdf")

        with pytest.raises(RuntimeError):
            doc.extract_content()

    def test_to_dict(self):
        doc = PDFDocument("test.pdf")
        doc.revision_date = "12/15/2024"
        doc.revision_number = "2.1"
        doc.paragraphs = [{"title": "P1", "text": "Content"}]
        doc.images = [{"exists": True}]

        result = doc.to_dict()

        assert result["fileName"] == "test.pdf"
        assert result["revisionDate"] == "12/15/2024"
        assert result["revisionNumber"] == "2.1"
        assert len(result["paragraphs"]) == 1
        assert len(result["images"]) == 1

    def test_to_dict_empty_fields(self):
        doc = PDFDocument("test.pdf")

        result = doc.to_dict()

        assert result["revisionDate"] == ""
        assert result["revisionNumber"] == ""

    def test_get_content_hash(self):
        doc = PDFDocument("test.pdf")
        doc.revision_date = "12/15/2024"
        doc.revision_number = "2.1"
        doc.paragraphs = [
            {"title": "P1", "text": "Content 1"},
            {"title": "P2", "text": "Content 2"}
        ]

        hash_str = doc.get_content_hash()

        assert "12/15/2024" in hash_str
        assert "2.1" in hash_str
        assert "Content 1" in hash_str
        assert "Content 2" in hash_str

    def test_get_text_content(self):
        doc = PDFDocument("test.pdf")
        doc.paragraphs = [
            {"title": "P1", "text": "First paragraph"},
            {"title": "P2", "text": "Second paragraph"}
        ]

        text = doc.get_text_content()

        assert text == "First paragraph Second paragraph"

    def test_get_text_content_empty(self):
        doc = PDFDocument("test.pdf")

        text = doc.get_text_content()

        assert text == ""

    def test_repr(self):
        doc = PDFDocument("test.pdf")
        doc.revision_number = "2.1"

        repr_str = repr(doc)

        assert "test.pdf" in repr_str
        assert "2.1" in repr_str