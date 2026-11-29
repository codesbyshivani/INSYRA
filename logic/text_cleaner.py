import re
import unicodedata
from typing import List


def clean_text(text: str) -> str:
    """
    Clean and normalize a single text string.
    - Normalizes unicode characters (e.g. smart quotes, accented chars)
    - Replaces non-breaking spaces and tabs with standard space
    - Collapses multiple consecutive spaces into a single space
    - Strips leading and trailing whitespace
    """
    if not text:
        return ""

    # Normalize unicode to standard NFKC representation
    text = unicodedata.normalize("NFKC", text)

    # Replace non-breaking spaces, form feeds, tabs with standard space
    text = re.sub(r"[\t\r\f\v\u00a0\u200b]", " ", text)

    # Collapse multiple consecutive horizontal spaces
    text = re.sub(r" {2,}", " ", text)

    return text.strip()


def clean_lines(lines: List[str]) -> List[str]:
    """
    Clean a list of text lines or paragraphs.
    - Cleans each line using clean_text
    - Drops lines that are empty after cleaning
    """
    cleaned = []
    for line in lines:
        c = clean_text(line)
        if c:
            cleaned.append(c)
    return cleaned


def clean_table_data(rows: List[List[str]]) -> List[List[str]]:
    """
    Clean a 2D table matrix of cell strings.
    - Cleans cell text
    - Removes rows where every cell is empty
    """
    cleaned_rows = []
    for row in rows:
        cleaned_cells = [clean_text(cell) for cell in row]
        # Keep row if at least one cell has content
        if any(bool(cell) for cell in cleaned_cells):
            cleaned_rows.append(cleaned_cells)
    return cleaned_rows
