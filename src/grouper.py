from typing import List, Dict, Any
from difflib import SequenceMatcher
from src.document import PDFDocument


class DocumentGrouper:
    """Handles document similarity calculation and grouping."""

    def __init__(self, similarity_threshold: float = 0.85):
        self.similarity_threshold = similarity_threshold

    @staticmethod
    def calculate_similarity(doc1: PDFDocument, doc2: PDFDocument) -> float:
        """
        Calculate similarity between two documents using sequence matching.

        Args:
            doc1: First document
            doc2: Second document

        Returns:
            float: Similarity score between 0 and 1
        """
        text1 = doc1.get_text_content()
        text2 = doc2.get_text_content()

        if not text1 or not text2:
            return 0.0

        similarity = SequenceMatcher(None, text1, text2).ratio()
        return similarity

    @staticmethod
    def are_identical(doc1: PDFDocument, doc2: PDFDocument,
                      threshold: float = 0.98) -> bool:

        similarity = DocumentGrouper.calculate_similarity(doc1, doc2)
        return similarity >= threshold

    def group_documents(self, documents: List[PDFDocument]) -> List[Dict[str, Any]]:
        if not documents:
            return []

        groups = []
        grouped_indices = set()
        group_id_counter = 65  # ASCII code for 'A'

        for i, doc1 in enumerate(documents):
            if i in grouped_indices:
                continue

            # Start a new group
            group = {
                "groupId": chr(group_id_counter),
                "documents": [doc1],
                "indices": {i}
            }
            group_id_counter += 1

            # Find similar documents
            for j, doc2 in enumerate(documents):
                if j <= i or j in grouped_indices:
                    continue

                similarity = self.calculate_similarity(doc1, doc2)

                if similarity >= self.similarity_threshold:
                    group["documents"].append(doc2)
                    group["indices"].add(j)
                    grouped_indices.add(j)

            grouped_indices.add(i)
            groups.append(group)

        return groups

    def format_groups_for_output(self, groups: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Format groups into the required output structure.

        Args:
            groups: Raw groups from group_documents()

        Returns:
            Formatted groups for JSON output
        """
        output_groups = []

        for group in groups:
            group_data = {
                "groupId": group["groupId"],
                "documents": [doc.to_dict() for doc in group["documents"]],
                "isIdentical": False
            }

            # Check if all documents in group are identical
            if len(group["documents"]) > 1:
                all_identical = all(
                    self.are_identical(group["documents"][0], doc)
                    for doc in group["documents"][1:]
                )
                group_data["isIdentical"] = all_identical

            output_groups.append(group_data)

        return output_groups
