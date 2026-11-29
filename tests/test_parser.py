import io
import docx
import pytest

from parser.docx_parser import parse_docx, DocxParsingError, EmptyDocumentError


def _create_sample_docx(paragraphs=None, tables=None) -> io.BytesIO:
    """Helper to generate an in-memory .docx file for testing."""
    doc = docx.Document()
    if paragraphs:
        for p in paragraphs:
            doc.add_paragraph(p)
    if tables:
        for t in tables:
            rows = len(t)
            cols = len(t[0]) if rows > 0 else 0
            table = doc.add_table(rows=rows, cols=cols)
            for r_idx, row in enumerate(t):
                for c_idx, val in enumerate(row):
                    table.cell(r_idx, c_idx).text = val

    stream = io.BytesIO()
    doc.save(stream)
    stream.seek(0)
    return stream


def test_parse_valid_docx_paragraphs():
    """Verify extraction of paragraphs from a valid DOCX."""
    stream = _create_sample_docx(paragraphs=[
        "1. Executive Summary",
        "SRS Vision AI is designed for interns.",
        "   ",  # should be filtered out
        "2. Scope and Features"
    ])

    result = parse_docx(stream, filename="sample.docx")
    assert result["filename"] == "sample.docx"
    assert result["total_paragraphs"] == 3
    assert result["paragraphs"] == [
        "1. Executive Summary",
        "SRS Vision AI is designed for interns.",
        "2. Scope and Features"
    ]
    assert "SRS Vision AI is designed for interns." in result["combined_text"]
    assert result["word_count"] > 0


def test_parse_valid_docx_with_tables():
    """Verify extraction of table text from a DOCX."""
    table_data = [
        ["Table ID", "Description"],
        ["T-1", "Projects Table"],
        ["T-2", "Documents Table"]
    ]
    stream = _create_sample_docx(
        paragraphs=["Database Section"],
        tables=[table_data]
    )

    result = parse_docx(stream)
    assert result["total_paragraphs"] == 1
    assert result["total_tables"] == 1
    assert len(result["tables"][0]) == 3
    assert result["tables"][0][0] == ["Table ID", "Description"]
    assert "Table ID | Description" in result["combined_text"]


def test_parse_empty_docx_raises_error():
    """Verify empty document raises EmptyDocumentError."""
    stream = _create_sample_docx(paragraphs=[], tables=[])

    with pytest.raises(EmptyDocumentError) as exc_info:
        parse_docx(stream)
    assert "Document appears to be empty." in str(exc_info.value)


def test_parse_whitespace_only_docx_raises_error():
    """Verify document with only whitespace paragraphs raises EmptyDocumentError."""
    stream = _create_sample_docx(paragraphs=["   ", "\t\t", "\n\n"])

    with pytest.raises(EmptyDocumentError) as exc_info:
        parse_docx(stream)
    assert "Document appears to be empty." in str(exc_info.value)


def test_parse_corrupt_docx_raises_error():
    """Verify corrupted or invalid binary raises DocxParsingError."""
    corrupt_stream = io.BytesIO(b"PK\x03\x04This is not a real DOCX file structure")

    with pytest.raises(DocxParsingError) as exc_info:
        parse_docx(corrupt_stream)
    assert "Unable to read this document." in str(exc_info.value)


def test_parse_non_zip_raises_error():
    """Verify plain garbage bytes raise DocxParsingError."""
    garbage_stream = io.BytesIO(b"plain text file renamed to docx")

    with pytest.raises(DocxParsingError) as exc_info:
        parse_docx(garbage_stream)
    assert "Unable to read this document." in str(exc_info.value)
