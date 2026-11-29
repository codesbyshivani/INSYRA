import re
from typing import List, Dict, Any


def extract_modules(paragraphs: List[str], tables: List[List[List[str]]] = None) -> List[Dict[str, str]]:
    """
    Detect modules, components, and features from headings, paragraphs, and tables.
    Returns list of {"name": str, "purpose": str, "description": str}
    """
    modules: List[Dict[str, str]] = []
    seen_names = set()

    # Pattern 1: Inline definitions like "Module 1: Document Parser. Extracts text from paragraphs."
    # or "Component: Text Cleaner - Cleans whitespace."
    inline_pattern = re.compile(
        r"^(?:(?:module|component|feature)\s*(?:\d+)?\s*[:\-–]\s*)([^.\-–:]+)[.\-–:]\s*(.+)$",
        re.IGNORECASE
    )

    # Pattern 2: Heading-only: "Module: Document Parser" or "3. Module: Parser"
    heading_pattern = re.compile(
        r"^(?:\d+(?:\.\d+)*\s*[:.)\-–]?\s*)?(?:module|component|feature)\s*(?:\d+)?\s*[:\-–]\s*(.+)$",
        re.IGNORECASE
    )

    # 1. Scan paragraphs
    i = 0
    while i < len(paragraphs):
        p = paragraphs[i].strip()
        if not p:
            i += 1
            continue

        # Check inline format
        m_inline = inline_pattern.match(p)
        if m_inline:
            name = m_inline.group(1).strip()
            desc = m_inline.group(2).strip()
            if name.lower() not in seen_names:
                seen_names.add(name.lower())
                # First sentence can be purpose, full line or desc is description
                purpose = desc.split(".")[0].strip()
                modules.append({
                    "name": name,
                    "purpose": purpose,
                    "description": p
                })
            i += 1
            continue

        # Check heading format followed by description
        m_head = heading_pattern.match(p)
        if m_head:
            name = m_head.group(1).strip()
            purpose = ""
            desc = ""
            # Look at next paragraph for description
            if i + 1 < len(paragraphs) and not heading_pattern.match(paragraphs[i + 1]):
                next_p = paragraphs[i + 1].strip()
                purpose = next_p.split(".")[0].strip()
                desc = next_p
                i += 1  # consume next

            if name.lower() not in seen_names:
                seen_names.add(name.lower())
                modules.append({
                    "name": name,
                    "purpose": purpose,
                    "description": desc
                })
            i += 1
            continue

        i += 1

    # 2. Scan tables for module definitions (e.g. columns with "Module" or "Component")
    if tables:
        for table in tables:
            if not table or len(table) < 2:
                continue
            header = [c.lower() for c in table[0]]
            name_col = -1
            desc_col = -1
            purpose_col = -1

            for col_idx, col_name in enumerate(header):
                if any(k in col_name for k in ["module", "component", "feature", "name"]):
                    if name_col == -1:
                        name_col = col_idx
                elif any(k in col_name for k in ["purpose", "objective"]):
                    purpose_col = col_idx
                elif any(k in col_name for k in ["desc", "detail"]):
                    desc_col = col_idx

            if name_col != -1 and (desc_col != -1 or purpose_col != -1 or len(header) >= 2):
                desc_idx = desc_col if desc_col != -1 else (purpose_col if purpose_col != -1 else (1 if name_col != 1 else 0))
                for row in table[1:]:
                    if len(row) > name_col and row[name_col].strip():
                        name = row[name_col].strip()
                        desc = row[desc_idx].strip() if len(row) > desc_idx else ""
                        purpose = row[purpose_col].strip() if (purpose_col != -1 and len(row) > purpose_col) else (desc.split(".")[0].strip() if desc else "")
                        if name.lower() not in seen_names:
                            seen_names.add(name.lower())
                            modules.append({
                                "name": name,
                                "purpose": purpose,
                                "description": desc
                            })

    return modules
