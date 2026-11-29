import pytest
from logic.text_cleaner import clean_text, clean_lines, clean_table_data


def test_clean_text_spaces_and_tabs():
    """Verify multiple spaces, tabs, and special whitespace are collapsed."""
    raw = "  SRS   Vision\t\tAI   –   Smart   Explainer  "
    cleaned = clean_text(raw)
    assert cleaned == "SRS Vision AI – Smart Explainer"


def test_clean_text_non_breaking_spaces():
    """Verify non-breaking space (\\xa0) and zero-width spaces are cleaned."""
    raw = "Introduction\xa0to\u200bSystem"
    cleaned = clean_text(raw)
    assert cleaned == "Introduction to System"


def test_clean_text_empty_input():
    """Verify empty or None text returns empty string."""
    assert clean_text("") == ""
    assert clean_text(None) == ""
    assert clean_text("     ") == ""


def test_clean_lines_drops_empty():
    """Verify empty lines and whitespace-only lines are removed."""
    input_lines = [
        "1. Executive Summary",
        "",
        "   ",
        "\t\t",
        "2. Scope",
        "   - Feature A   "
    ]
    cleaned = clean_lines(input_lines)
    assert cleaned == [
        "1. Executive Summary",
        "2. Scope",
        "- Feature A"
    ]


def test_clean_table_data():
    """Verify table matrix cleaning and empty row filtering."""
    raw_table = [
        ["  ID  ", "  Name  ", " Status "],
        ["  FR-01 ", " Upload DOCX  ", " Planned "],
        ["", "   ", "\t"],  # empty row, should be removed
        ["  FR-02 ", " Extract Text ", ""]
    ]
    cleaned = clean_table_data(raw_table)
    assert len(cleaned) == 3
    assert cleaned[0] == ["ID", "Name", "Status"]
    assert cleaned[1] == ["FR-01", "Upload DOCX", "Planned"]
    assert cleaned[2] == ["FR-02", "Extract Text", ""]
