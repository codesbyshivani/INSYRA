import re
from typing import Dict, Any, List, Tuple, Optional

from logic.section_detector import detect_sections
from logic.summary_builder import build_summary

SRS_REJECTION_MESSAGE = (
    "This document does not contain sufficient Software Requirements "
    "Specification information. Please upload a valid SRS document."
)


def validate_srs_document(parsed_data: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate that an uploaded document contains sufficient Software
    Requirements Specification (SRS) structure and content.

    Rejects:
    - Extremely low word count
    - No meaningful SRS sections detected
    - No purpose, scope, or requirements
    - Random text, greetings, single sample sentences, empty files
    """
    if not parsed_data or not isinstance(parsed_data, dict):
        return False, SRS_REJECTION_MESSAGE

    paragraphs = parsed_data.get("paragraphs", [])
    tables = parsed_data.get("tables", [])
    combined_text = parsed_data.get("combined_text", "")
    if not combined_text and paragraphs:
        combined_text = "\n\n".join(paragraphs)
    word_count = parsed_data.get("word_count")
    if word_count is None:
        word_count = len(combined_text.split())

    # 1. Reject empty documents or extremely low word count
    if word_count < 25 or not combined_text.strip():
        return False, SRS_REJECTION_MESSAGE

    # 2. Check for trivial random text, greetings, sample sentences
    trivial_phrases = [
        r"^hello\s+world$",
        r"^testing\s*$",
        r"^this\s+is\s+a\s+sample\s+file$",
        r"^sample\s+text$",
        r"^test\s+document$"
    ]
    cleaned_lower = combined_text.strip().lower()
    for pattern in trivial_phrases:
        if re.match(pattern, cleaned_lower):
            return False, SRS_REJECTION_MESSAGE

    # 3. Detect sections
    sections, unassigned = detect_sections(paragraphs)

    # Check for core software specification sections
    core_sections = {"purpose", "scope", "requirements", "objectives", "architecture", "database", "api", "executive_summary"}
    has_core_section = any(sec in sections and len(sections[sec]) > 0 for sec in core_sections)

    # Check for structural software specification markers
    spec_markers = [
        "software requirements", "specification", "srs", "functional requirements",
        "system requirements", "module", "workflow", "api", "database", "endpoint",
        "user requirements", "system architecture", "data model"
    ]
    has_spec_marker = any(marker in cleaned_lower for marker in spec_markers)

    # A document must have at least one recognized core section OR meaningful specification structure
    if not has_core_section and not (has_spec_marker and word_count >= 50):
        return False, SRS_REJECTION_MESSAGE

    return True, ""


def extract_project_name(paragraphs: List[str], unassigned: List[str]) -> str:
    """
    Extract project name from the document title or first suitable heading (BR-02).
    """
    candidates = unassigned if unassigned else paragraphs
    for line in candidates:
        cleaned = line.strip()
        if not cleaned:
            continue

        # Look for explicit project title markers
        match = re.search(r"^(?:project\s*(?:name|title)?\s*[:\-])\s*(.+)$", cleaned, re.IGNORECASE)
        if match:
            return match.group(1).strip()

        # If line contains title indicators (e.g. SRS, Specification, System)
        if any(marker in cleaned.upper() for marker in ["SRS", "SOFTWARE REQUIREMENTS", "SYSTEM", "PROJECT"]):
            # Strip generic document classification prefixes if standalone
            name = re.sub(r"^(?:software requirements specification\s+(?:for|of)?\s*)", "", cleaned, flags=re.IGNORECASE)
            return name.strip() or cleaned

    # Fallback to first non-empty line
    if candidates:
        return candidates[0].strip()

    return "Unnamed Project"


def extract_objectives(sections: Dict[str, List[str]], paragraphs: Optional[List[str]] = None) -> List[str]:
    """
    Priority 8: Objectives Section Reliability.
    Extract discrete objective statements from:
    - Objectives section
    - Goals section
    - Numbered objective lists
    - Bullet objective lists
    Returns discrete list of objectives, or empty list if none exist.
    Never hallucinates or generates fake objectives.
    """
    candidates = []

    # 1. Direct sections: objectives or goals
    if "objectives" in sections and sections["objectives"]:
        candidates.extend(sections["objectives"])
    if "goals" in sections and sections["goals"]:
        candidates.extend(sections["goals"])

    # 2. Check purpose, scope, and introduction for numbered or bulleted objectives
    secondary_sections = sections.get("purpose", []) + sections.get("scope", []) + sections.get("introduction", [])
    candidates.extend(secondary_sections)

    # 3. Check general paragraphs if sections list was empty
    if not candidates and paragraphs:
        candidates.extend(paragraphs)

    bullet_pattern = re.compile(r"^[\s*•\-\u2022\u2023\u25e6\u2043\u2219]\s*(.+)$")
    numbered_pattern = re.compile(r"^(?:(?:\d+|[a-zA-Z])[\.)]|\((?:\d+|[a-zA-Z])\))\s*(.+)$")
    objective_lead_pattern = re.compile(r"^(?:objective|goal)\s*(?:\d+)?\s*[:\-]\s*(.+)$", re.IGNORECASE)

    raw_items = []

    # If we have direct objectives section, all its lines are potential objectives
    if "objectives" in sections and sections["objectives"]:
        for line in sections["objectives"]:
            cleaned = line.strip()
            if cleaned:
                # Strip leading numbering or bullets
                unbulleted = re.sub(r"^(?:[-*•\u2022\u2023\u25e6\u2043\u2219]|\d+[\.)]|\([0-9]+\))\s*", "", cleaned).strip()
                if unbulleted:
                    raw_items.append(unbulleted)

    # Search for explicit bulleted or numbered items matching objective patterns
    for line in candidates:
        cleaned = line.strip()
        if not cleaned:
            continue

        m_lead = objective_lead_pattern.match(cleaned)
        if m_lead:
            raw_items.append(m_lead.group(1).strip())
            continue

        m_bullet = bullet_pattern.match(cleaned)
        if m_bullet:
            text = m_bullet.group(1).strip()
            # If line mentions objective, goal, enable, provide, allow, or is in objectives section
            if any(k in cleaned.lower() for k in ["objective", "goal", "enable", "provide", "ensure", "reduce", "automate", "support", "deliver"]):
                raw_items.append(text)
            elif "objectives" in sections:
                raw_items.append(text)
            continue

        m_num = numbered_pattern.match(cleaned)
        if m_num:
            text = m_num.group(1).strip()
            if any(k in cleaned.lower() for k in ["objective", "goal", "enable", "provide", "ensure", "reduce", "automate", "support", "deliver"]):
                raw_items.append(text)
            continue

    cleaned_objectives = []
    seen = set()

    for item in raw_items:
        # Clean trailing and leading punctuation
        c = re.sub(r"^(?:[-*•\u2022]|\d+[\.)]|\([0-9]+\))\s*", "", item.strip()).strip()
        # Require reasonable length (at least 2 words)
        if c and len(c.split()) >= 2:
            norm_key = c.lower()
            if norm_key not in seen:
                seen.add(norm_key)
                cleaned_objectives.append(c)

    return cleaned_objectives


def analyze_project(parsed_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze extracted document text using rule-based section detection,
    extract project purpose, scope, objectives, and generate nutshell summary.

    Output format:
    {
        "is_valid_srs": bool,
        "validation_error": str,
        "project_name": str,
        "purpose": str,
        "scope": str,
        "objectives": List[str],
        "sections": Dict[str, List[str]],
        "summary": str
    }
    """
    is_valid, val_error = validate_srs_document(parsed_data)
    if not is_valid:
        return {
            "is_valid_srs": False,
            "validation_error": val_error,
            "project_name": "",
            "purpose": "",
            "scope": "",
            "objectives": [],
            "sections": {},
            "summary": ""
        }

    paragraphs = parsed_data.get("paragraphs", [])

    # Step 1: Detect sections
    sections, unassigned = detect_sections(paragraphs)

    # Step 2: Extract project name (BR-02)
    project_name = extract_project_name(paragraphs, unassigned)

    # Step 3: Extract Purpose (BR-03)
    purpose = ""
    for sec_key in ["purpose", "executive_summary", "introduction"]:
        if sec_key in sections and sections[sec_key]:
            purpose = sections[sec_key][0].strip()
            break

    # Step 4: Extract Scope (BR-04)
    scope = ""
    if "scope" in sections and sections["scope"]:
        scope = sections["scope"][0].strip()

    # Step 5: Extract Objectives (FR-11, Priority 8)
    objectives = extract_objectives(sections, paragraphs)

    # Step 6: Build Nutshell Summary (FR-09)
    summary = build_summary(project_name, purpose, scope, objectives)

    return {
        "is_valid_srs": True,
        "validation_error": "",
        "project_name": project_name,
        "purpose": purpose,
        "scope": scope,
        "objectives": objectives,
        "sections": sections,
        "summary": summary
    }
