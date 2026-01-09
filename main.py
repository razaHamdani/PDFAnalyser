"""
PDF Document Analysis System

Main entry point for the document analysis system.
"""

import sys
import argparse
from pathlib import Path
from src.analyzer import DocumentAnalyzer
from src.utils.logger import setup_logger


def parse_arguments():
    parser = argparse.ArgumentParser(
        description='Analyze PDF documents and extract structured information',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                          # Analyze PDFs in current directory
  %(prog)s /path/to/pdfs            # Analyze PDFs in specific directory
  %(prog)s ./data -o output.json    # Specify output file
  %(prog)s ./data -v                # Enable verbose logging
  %(prog)s ./data --similarity-threshold 0.9  # Custom similarity threshold
        """
    )

    parser.add_argument(
        'input_dir',
        type=str,
        nargs='?',
        default='.',
        help='Directory containing PDF files (default: current directory)'
    )

    parser.add_argument(
        '-o', '--output',
        type=str,
        default='output.json',
        help='Output JSON file path (default: output.json)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    parser.add_argument(
        '--similarity-threshold',
        type=float,
        default=0.85,
        help='Similarity threshold for grouping documents (default: 0.85, range: 0.0-1.0)'
    )

    return parser.parse_args()


def validate_arguments(args):
    # Validate similarity threshold
    if not 0.0 <= args.similarity_threshold <= 1.0:
        print(f"Error: Similarity threshold must be between 0.0 and 1.0")
        return False

    # Check if input directory exists
    input_path = Path(args.input_dir)
    if not input_path.exists():
        print(f"Error: Directory does not exist: {args.input_dir}")
        return False

    if not input_path.is_dir():
        print(f"Error: Path is not a directory: {args.input_dir}")
        return False

    return True


def main():
    args = parse_arguments()

    if not validate_arguments(args):
        return 1

    # Setup logging
    logger = setup_logger(verbose=args.verbose)

    logger.info("=" * 70)
    logger.info("PDF Document Analysis System - Highland Ag Tech")
    logger.info("=" * 70)
    logger.info(f"Source Directory: {args.input_dir}")
    logger.info(f"Output File: {args.output}")
    logger.info(f"Similarity Threshold: {args.similarity_threshold}")
    logger.info("=" * 70)
    logger.info("")

    try:
        # Create analyzer
        analyzer = DocumentAnalyzer(
            pdf_directory=args.input_dir,
            similarity_threshold=args.similarity_threshold
        )

        # Load and process documents
        doc_count = analyzer.load_documents()

        if doc_count == 0:
            logger.warning("No PDF documents found in the specified directory.")
            logger.info("\nPlease ensure:")
            logger.info("  1. The directory contains PDF files")
            logger.info("  2. The PDF files have .pdf extension")
            logger.info("  3. You have permission to read the files")
            return 1

        # Generate output
        logger.info("")
        analyzer.save_output(args.output)

        logger.info("\n" + "=" * 70)
        logger.info("Processing Complete!")
        logger.info("=" * 70)

        return 0

    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return 1

    except Exception as e:
        logger.error(f"Error during processing: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())