import os
from pathlib import Path
from typing import Union, BinaryIO, Dict, Any, List

import docx
from docx.opc.exceptions import PackageNotFoundError

from logic.text_cleaner import clean_text, clean_lines, clean_table_data


class DocxParsingError(Exception):
    """Raised when a DOCX file is unreadable, corrupted, or invalid."""
    pass


class EmptyDocumentError(Exception):
    """Raised when a DOCX file contains no extractable text."""
    pass


def parse_docx(file_source: Union[str, Path, BinaryIO], filename: str = None) -> Dict[str, Any]:
    """
    Extract paragraphs and tables from a DOCX file, apply text cleaning,
    and return a structured internal representation.

    :param file_source: File path (str or Path) or binary stream (BytesIO/file object).
    :param filename: Optional display name for the document.
    :return: Structured dictionary with parsed content.
    :raises EmptyDocumentError: If document contains no readable text.
    :raises DocxParsingError: If document is corrupted, invalid, or unreadable.
    """
    doc_name = filename or (Path(file_source).name if isinstance(file_source, (str, Path)) else "document.docx")

    # Step 1: Open the document with python-docx
    try:
        doc = docx.Document(file_source)
    except (PackageNotFoundError, KeyError, ValueError, Exception) as exc:
        raise DocxParsingError("Unable to read this document.") from exc

    # Step 2: Extract paragraphs
    raw_paragraphs: List[str] = []
    for p in doc.paragraphs:
        raw_paragraphs.append(p.text)

    cleaned_paragraphs = clean_lines(raw_paragraphs)

    # Step 3: Extract tables
    cleaned_tables: List[List[List[str]]] = []
    table_lines: List[str] = []

    for table in doc.tables:
        raw_table_rows: List[List[str]] = []
        for row in table.rows:
            row_cells = [cell.text for cell in row.cells]
            raw_table_rows.append(row_cells)

        cleaned_table = clean_table_data(raw_table_rows)
        if cleaned_table:
            cleaned_tables.append(cleaned_table)
            # Add table text representation to table_lines for search/summary
            for row in cleaned_table:
                row_str = " | ".join(cell for cell in row if cell)
                if row_str:
                    table_lines.append(row_str)

    # Step 4: Check if document is empty
    if not cleaned_paragraphs and not cleaned_tables:
        raise EmptyDocumentError("Document appears to be empty.")

    # Step 5: Construct combined text representation
    all_sections = cleaned_paragraphs + table_lines
    combined_text = "\n\n".join(all_sections)

    # Word count estimation based on whitespace tokenization
    total_words = len(combined_text.split()) if combined_text else 0

    return {
        "filename": doc_name,
        "paragraphs": cleaned_paragraphs,
        "tables": cleaned_tables,
        "combined_text": combined_text,
        "total_paragraphs": len(cleaned_paragraphs),
        "total_tables": len(cleaned_tables),
        "word_count": total_words
    }
