from typing import List, Dict, Any

from logic.module_analyzer import extract_modules
from logic.workflow_extractor import extract_workflows
from logic.api_extractor import extract_apis
from logic.database_extractor import extract_database_entities


def extract_features(parsed_doc: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract modules, workflows, APIs, and database entities from parsed document.

    If the document has been flagged as invalid SRS or contains trivial/meaningless
    content (e.g. "Hello World", "Testing"), returns empty lists for all features.

    Expected Output Structure:
    {
        "modules": [
            {"name": str, "purpose": str, "description": str}
        ],
        "workflows": [
            {"name": str, "steps": List[str]}
        ],
        "apis": [
            {"endpoint": str, "method": str, "description": str}
        ],
        "database_entities": [
            str, ...
        ]
    }
    """
    if not parsed_doc or not isinstance(parsed_doc, dict):
        return {
            "modules": [],
            "workflows": [],
            "apis": [],
            "database_entities": []
        }

    # Strict rejection for explicitly invalid SRS
    if parsed_doc.get("is_valid_srs") is False:
        return {
            "modules": [],
            "workflows": [],
            "apis": [],
            "database_entities": []
        }

    paragraphs = parsed_doc.get("paragraphs", [])
    tables = parsed_doc.get("tables", [])

    combined = parsed_doc.get("combined_text", "")
    if not combined and paragraphs:
        combined = " ".join(paragraphs)

    cleaned_lower = combined.strip().lower()
    trivial_phrases = ["hello world", "testing", "this is a sample file", "sample text", "test document"]
    if cleaned_lower in trivial_phrases:
        return {
            "modules": [],
            "workflows": [],
            "apis": [],
            "database_entities": []
        }

    modules = extract_modules(paragraphs, tables)
    workflows = extract_workflows(paragraphs)
    apis = extract_apis(paragraphs, tables)
    database_entities = extract_database_entities(paragraphs, tables)

    return {
        "modules": modules,
        "workflows": workflows,
        "apis": apis,
        "database_entities": database_entities
    }
