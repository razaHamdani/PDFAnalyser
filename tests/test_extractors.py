from datetime import datetime

from src.extractors.content_extractor import ContentExtractor
from src.extractors.metadata_extractor import MetadataExtractor
from src.utils.date_parser import DateParser


class TestMetadataExtractor:
    """Test suite for MetadataExtractor."""

    def test_extract_date_slash_format(self):
        text = "Revision Date: 12/15/2024"
        date = MetadataExtractor.extract_date(text)

        assert date == "12/15/2024"

    def test_extract_date_dash_format(self):
        text = "Date: 12-15-2024"
        date = MetadataExtractor.extract_date(text)

        assert date == "12-15-2024"

    def test_extract_date_long_format(self):
        text = "Revision Date: December 15, 2024"
        date = MetadataExtractor.extract_date(text)

        assert date == "December 15, 2024"

    def test_extract_date_not_found(self):
        text = "Some text without a date"
        date = MetadataExtractor.extract_date(text)

        assert date is None

    def test_extract_revision_number_basic(self):
        text = "Revision Number: 2.1"
        rev = MetadataExtractor.extract_revision_number(text)

        assert rev == "2.1"

    def test_extract_revision_number_short_format(self):
        text = "Rev: 3.5"
        rev = MetadataExtractor.extract_revision_number(text)

        assert rev == "3.5"

    def test_extract_revision_number_version(self):
        text = "Version: v2.0"
        rev = MetadataExtractor.extract_revision_number(text)

        assert rev in ["v2.0", "2.0"]

    def test_extract_revision_number_not_found(self):
        text = "Some text without revision"
        rev = MetadataExtractor.extract_revision_number(text)

        assert rev is None


class TestContentExtractor:
    """Test suite for ContentExtractor."""

    def test_extract_paragraphs_single(self):
        text = "Paragraph 1: This is the first paragraph content."
        paragraphs = ContentExtractor.extract_paragraphs(text)

        assert len(paragraphs) == 1
        assert paragraphs[0]["title"] == "Paragraph 1"
        assert "first paragraph" in paragraphs[0]["text"]

    def test_extract_paragraphs_multiple(self):
        text = """
        Paragraph 1: First content here.
        Paragraph 2: Second content here.
        Paragraph 3: Third content here.
        """
        paragraphs = ContentExtractor.extract_paragraphs(text)

        assert len(paragraphs) == 3
        assert paragraphs[0]["title"] == "Paragraph 1"
        assert paragraphs[1]["title"] == "Paragraph 2"
        assert paragraphs[2]["title"] == "Paragraph 3"

    def test_extract_paragraphs_with_newlines(self):
        text = """Paragraph 1:\n\nThis is content with newlines.\nMore content."""
        paragraphs = ContentExtractor.extract_paragraphs(text)

        assert len(paragraphs) == 1
        assert "newlines" in paragraphs[0]["text"]

    def test_extract_paragraphs_empty_text(self):
        text = ""
        paragraphs = ContentExtractor.extract_paragraphs(text)

        assert paragraphs == []

    def test_clean_text(self):
        text = "  Multiple   spaces   and  \n newlines  "
        cleaned = ContentExtractor._clean_text(text)

        assert cleaned == "Multiple spaces and newlines"

    def test_clean_text_removes_artifacts(self):
        text = "Text\x00with\ufffdartifacts"
        cleaned = ContentExtractor._clean_text(text)

        assert "\x00" not in cleaned
        assert "\ufffd" not in cleaned


class TestDateParser:
    """Test suite for DateParser."""

    def test_parse_date_slash_format(self):
        date_obj = DateParser.parse_date("12/31/2024")

        assert date_obj is not None
        assert date_obj.year == 2024
        assert date_obj.month == 12
        assert date_obj.day == 31

    def test_parse_date_dash_format(self):
        date_obj = DateParser.parse_date("12-31-2024")

        assert date_obj is not None
        assert date_obj.year == 2024

    def test_parse_date_long_format(self):
        date_obj = DateParser.parse_date("December 31, 2024")

        assert date_obj is not None
        assert date_obj.year == 2024
        assert date_obj.month == 12

    def test_parse_date_iso_format(self):
        date_obj = DateParser.parse_date("2024-12-31")

        assert date_obj is not None
        assert date_obj.year == 2024

    def test_parse_date_invalid(self):
        date_obj = DateParser.parse_date("not a date")

        assert date_obj is None

    def test_parse_date_empty(self):
        date_obj = DateParser.parse_date("")

        assert date_obj is None

    def test_format_date(self):
        date_obj = datetime(2024, 12, 31)
        formatted = DateParser.format_date(date_obj)

        assert formatted == "2024-12-31"

    def test_format_date_custom_format(self):
        date_obj = datetime(2024, 12, 31)
        formatted = DateParser.format_date(date_obj, '%m/%d/%Y')

        assert formatted == "12/31/2024"

    def test_format_date_none(self):
        formatted = DateParser.format_date(None)

        assert formatted == ""