import re
from typing import List, Dict, Tuple, Optional

# Canonical section keys mapped to exact/phrase trigger keywords
CANONICAL_SECTIONS = {
    "executive_summary": ["executive summary", "summary", "project summary", "in a nutshell"],
    "introduction": ["introduction", "background", "project perspective", "overview", "overall description"],
    "purpose": ["purpose", "problem statement", "project purpose", "goals"],
    "scope": ["scope", "project scope", "system scope"],
    "objectives": ["objectives", "project objectives", "goals and objectives"],
    "requirements": ["requirements", "functional requirements", "system requirements", "features", "features and requirements"],
    "database": ["database", "database requirements", "data model", "database entities", "schema", "persistence"],
    "testing": ["testing", "test plan", "testing requirements", "verification", "unit testing"],
    "api": ["api", "api specifications", "endpoints", "interfaces", "external interfaces"],
    "architecture": ["architecture", "system architecture", "processing architecture", "design"]
}

# Regex to detect section numbering: e.g. "1. Executive Summary", "2.1 Purpose", "Section 3: Scope"
HEADING_NUMBER_PATTERN = re.compile(
    r"^(?:(?:section|part|chapter)\s+)?(?:\d+(?:\.\d+)*\s*[:.)\-–—]?\s*)",
    re.IGNORECASE
)


def normalize_heading(text: str) -> str:
    """Normalize a potential heading string by stripping numbering and punctuation."""
    cleaned = HEADING_NUMBER_PATTERN.sub("", text).strip().lower()
    # Strip leading/trailing punctuation (colons, dashes, etc.)
    cleaned = re.sub(r"^[\s:\-_–—]+", "", cleaned)
    cleaned = re.sub(r"[\s:\-_–—]+$", "", cleaned).strip()
    return cleaned


def match_section_name(normalized_heading: str) -> Optional[str]:
    """
    Match a normalized heading string against canonical section definitions.
    Uses exact phrase matching or boundary-aware matching.
    """
    if not normalized_heading:
        return None

    # Check exact match first
    for canonical, keywords in CANONICAL_SECTIONS.items():
        if normalized_heading in keywords:
            return canonical

    # Check if the normalized heading starts with or ends with a canonical keyword phrase
    for canonical, keywords in CANONICAL_SECTIONS.items():
        for kw in keywords:
            # Word-bounded regex match
            pattern = r"\b" + re.escape(kw) + r"\b"
            if re.search(pattern, normalized_heading):
                return canonical

    return None


def is_heading_candidate(paragraph: str) -> bool:
    """
    Determine if a paragraph looks like a section heading.
    Criteria:
    1. Relatively concise (length <= 80 characters, word count <= 10).
    2. Sentences ending with periods ('.') are body sentences, not headings
       (unless the period is only part of a section number like '1.2. Title').
    3. Has section numbering OR is a standalone title phrase.
    """
    p = paragraph.strip()
    if not p or len(p) > 80:
        return False

    words = p.split()
    if len(words) > 10:
        return False

    has_numbering = bool(HEADING_NUMBER_PATTERN.match(p))

    # If it ends with a period, but is not just a numbered title
    if p.endswith(".") and not has_numbering:
        return False

    # A body sentence containing multiple clauses / periods is not a heading
    if p.count(".") > 1 and not has_numbering:
        return False

    norm = normalize_heading(p)
    if not norm:
        return False

    # Must match a known canonical section
    return match_section_name(norm) is not None


def detect_sections(paragraphs: List[str]) -> Tuple[Dict[str, List[str]], List[str]]:
    """
    Scan a list of paragraphs and group them under identified canonical sections.

    Returns:
    - sections: Dict[canonical_section_name, list_of_paragraphs]
    - unassigned: List of paragraphs before the first recognized section (title/metadata)
    """
    sections: Dict[str, List[str]] = {}
    unassigned: List[str] = []
    current_section: Optional[str] = None

    for p in paragraphs:
        text = p.strip()
        if not text:
            continue

        if is_heading_candidate(text):
            norm = normalize_heading(text)
            matched = match_section_name(norm)
            if matched:
                current_section = matched
                if current_section not in sections:
                    sections[current_section] = []
                continue  # Do not include heading itself in section body

        # Append paragraph to the current active section or unassigned
        if current_section is not None:
            sections[current_section].append(text)
        else:
            unassigned.append(text)

    return sections, unassigned
