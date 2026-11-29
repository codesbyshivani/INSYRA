import re
from typing import List, Dict, Any


def extract_database_entities(paragraphs: List[str], tables: List[List[List[str]]] = None) -> List[str]:
    """
    Detect database entities, tables, models, and schemas from text and tables.
    Returns list of distinct entity/table names.
    """
    entities: List[str] = []
    seen = set()

    def add_entity(name: str):
        cleaned = name.strip().strip("`'\",:;")
        # Strip trailing prepositions/engines: e.g. "workflows in MySQL" -> "workflows"
        cleaned = re.sub(r"\s+(?:in|using|for|with)\s+[a-zA-Z0-9_]+.*$", "", cleaned, flags=re.IGNORECASE).strip()
        # Avoid generic false positives
        if not cleaned or len(cleaned) < 3 or len(cleaned) > 40:
            return
        if cleaned.lower() in {"table", "entity", "model", "database", "schema", "fields", "columns", "mysql", "sqlite"}:
            return
        if cleaned.lower() not in seen:
            seen.add(cleaned.lower())
            entities.append(cleaned)

    # Patterns matching table/entity declarations:
    # "Table: projects", "Entity: User", "tables for patients, doctors, appointments"
    # "CREATE TABLE IF NOT EXISTS projects"
    patterns = [
        re.compile(r"\b(?:table|entity|model)\s*[:\-–]\s*([a-zA-Z0-9_]+)", re.IGNORECASE),
        re.compile(r"\bcreate\s+table\s+(?:if\s+not\s+exists\s+)?([a-zA-Z0-9_]+)", re.IGNORECASE),
        re.compile(r"\btables?\s+(?:for|named|including|are)\s+([a-zA-Z0-9_,\s]+?)(?:\.|$|;)", re.IGNORECASE),
    ]

    # 1. Scan paragraphs
    for p in paragraphs:
        text = p.strip()
        if not text:
            continue

        for pat in patterns:
            for match in pat.finditer(text):
                matched_val = match.group(1).strip()
                # Split comma-separated lists e.g. "patients, doctors, appointments"
                if "," in matched_val or " and " in matched_val:
                    items = re.split(r",|\band\b", matched_val)
                    for item in items:
                        add_entity(item.strip())
                else:
                    add_entity(matched_val)

        # Lines like "projects: id, name, summary"
        colon_match = re.match(r"^([a-zA-Z0-9_]{3,30})\s*:\s*(?:id|primary\s+key|foreign\s+key)", text, re.IGNORECASE)
        if colon_match:
            add_entity(colon_match.group(1))

    # 2. Scan tables (SRS Database Requirements tables usually list entities)
    if tables:
        for table in tables:
            if not table or len(table) < 2:
                continue
            header = [c.lower() for c in table[0]]
            table_col = -1

            for col_idx, col_name in enumerate(header):
                if any(k == col_name or f"{k} name" in col_name or f"{k}s" in col_name for k in ["table", "entity", "model"]):
                    table_col = col_idx
                    break

            if table_col != -1:
                for row in table[1:]:
                    if len(row) > table_col and row[table_col].strip():
                        name = row[table_col].strip()
                        add_entity(name)

    return entities
