import json
import logging
import re
from pathlib import Path
from typing import Dict, Any, List, Tuple
from src.document import PDFDocument
from src.grouper import DocumentGrouper
from src.utils.date_parser import DateParser
from datetime import datetime


class DocumentAnalyzer:
    def __init__(self, pdf_directory: str, similarity_threshold: float = 0.85):
        """
        Args:
            pdf_directory: Directory containing PDF files
            similarity_threshold: Similarity threshold for grouping (0-1)
        """
        self.pdf_directory = Path(pdf_directory)
        self.similarity_threshold = similarity_threshold
        self.documents: List[PDFDocument] = []
        self.grouper = DocumentGrouper(similarity_threshold)
        self.logger = logging.getLogger(__name__)

        if not self.pdf_directory.exists():
            raise ValueError(f"Directory does not exist: {self.pdf_directory}")
        if not self.pdf_directory.is_dir():
            raise ValueError(f"Path is not a directory: {self.pdf_directory}")

    def load_documents(self) -> int:
        pdf_files = sorted(self.pdf_directory.glob("*.pdf"))

        if not pdf_files:
            self.logger.warning(f"No PDF files found in {self.pdf_directory}")
            return 0

        self.logger.info(f"Found {len(pdf_files)} PDF files")

        successful_loads = 0
        for pdf_file in pdf_files:
            try:
                self.logger.info(f"Loading {pdf_file.name}...")
                doc = PDFDocument(pdf_file)

                if doc.extract_content():
                    self.documents.append(doc)
                    successful_loads += 1
                    self.logger.debug(
                        f"Revision: {doc.revision_number}, "
                        f"Date: {doc.revision_date}, "
                        f"Paragraphs: {len(doc.paragraphs)}"
                    )

            except Exception as e:
                self.logger.error(f"Failed to load {pdf_file.name}: {e}")

        self.logger.info(f"\nSuccessfully loaded {successful_loads}/{len(pdf_files)} documents")
        return successful_loads

    def analyze_and_group(self) -> Dict[str, Any]:
        if not self.documents:
            self.logger.warning("No documents to analyze")
            return {"groups": []}

        self.logger.info("\nGrouping documents by similarity...")
        raw_groups = self.grouper.group_documents(self.documents)

        # Format for output
        output_groups = self.grouper.format_groups_for_output(raw_groups)

        for group in output_groups:
            doc_names = [d["fileName"] for d in group["documents"]]
            identical_str = " (identical)" if group["isIdentical"] else ""
            self.logger.info(
                f"  Group {group['groupId']}: {len(doc_names)} documents{identical_str}"
            )
            for name in doc_names:
                self.logger.info(f" - {name}")

        return {"groups": output_groups}

    def find_most_recent_and_authoritative(self) -> Tuple[str, str]:
        """
        Find the most recent and authoritative document.

        Returns:
            Tuple of (document_name, reasoning)
        """
        if not self.documents:
            return None, "No documents found"

        best_doc = None
        best_score = -1

        for doc in self.documents:
            score = self._calculate_document_score(doc)

            if score > best_score:
                best_score = score
                best_doc = doc

        if best_doc:
            reason = self._generate_reasoning(best_doc, best_score)
            return best_doc.file_name, reason

        return None, "Unable to determine most recent document"

    def _calculate_document_score(self, doc: PDFDocument) -> float:
        score = 0.0

        # Score based on revision number (the most important factor)
        if doc.revision_number:
            version_score = self._parse_version_number(doc.revision_number)
            score += version_score * 1000  # High weight for version

        # Score based on revision date
        if doc.revision_date:
            date_obj = DateParser.parse_date(doc.revision_date)
            if date_obj:
                # Days since epoch (scaled down)
                days_since_epoch = (date_obj - datetime(2000, 1, 1)).days
                if days_since_epoch < 0:
                    days_since_epoch = 0
                score += days_since_epoch * 0.1

        # Score based on content completeness
        score += len(doc.paragraphs) * 10
        score += len(doc.images) * 5

        return score

    @staticmethod
    def _parse_version_number(version_str: str) -> float:
        try:
            # Extract numeric version
            version_match = re.search(r'(\d+)\.?(\d*)', version_str)
            if version_match:
                # assuming only one number after decimal point
                major = int(version_match.group(1))
                minor = int(version_match.group(2)) if version_match.group(2) else 0
                return major + (minor * 0.1)

        except:
            pass

        return 0.0

    def _generate_reasoning(self, doc: PDFDocument, score: float) -> str:
        reasons = []

        if doc.revision_number:
            reasons.append(f"revision number {doc.revision_number}")

        if doc.revision_date:
            reasons.append(f"date {doc.revision_date}")

        reasons.append(f"{len(doc.paragraphs)} paragraphs")
        reasons.append(f"{len(doc.images)} images")

        reason = f"Highest score ({score:.2f}) based on: {', '.join(reasons)}"
        return reason

    def save_output(self, output_file: str = "output.json") -> Dict[str, Any]:
        self.logger.info("\nGenerating output...")

        # Generate grouped output
        output = self.analyze_and_group()

        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

        self.logger.info(f"\nOutput saved to: {output_path.absolute()}")

        # Find and log most recent document
        most_recent, reason = self.find_most_recent_and_authoritative()
        self.logger.info(f"\nMost Recent/Authoritative Document: {most_recent}")
        self.logger.info(f"Reasoning: {reason}")

        return output
