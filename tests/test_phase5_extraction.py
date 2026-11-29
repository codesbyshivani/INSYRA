import pytest
from logic.module_analyzer import extract_modules
from logic.workflow_extractor import extract_workflows
from logic.api_extractor import extract_apis
from logic.database_extractor import extract_database_entities
from logic.keyword_extractor import extract_features


def test_extract_modules_from_paragraphs():
    """Verify module detection from paragraph headings and descriptions."""
    paragraphs = [
        "Module 1: Document Parser. Extracts text from paragraphs and tables.",
        "Module 2: Text Cleaner. Removes empty lines and normalizes spaces.",
        "Component: Search Engine - Searches extracted SRS text using keywords."
    ]
    modules = extract_modules(paragraphs)
    assert len(modules) == 3

    assert modules[0]["name"] == "Document Parser"
    assert modules[0]["purpose"] == "Extracts text from paragraphs and tables"
    assert "Document Parser. Extracts text" in modules[0]["description"]

    assert modules[1]["name"] == "Text Cleaner"
    assert modules[2]["name"] == "Search Engine"


def test_extract_modules_from_tables():
    """Verify module extraction from table structures."""
    table = [
        ["Module Name", "Purpose", "Description"],
        ["API Manager", "Handles external endpoints", "Full REST controller"],
        ["Database Layer", "Persists records", "Uses PyMySQL connector"]
    ]
    modules = extract_modules([], tables=[table])
    assert len(modules) == 2
    assert modules[0]["name"] == "API Manager"
    assert modules[0]["purpose"] == "Handles external endpoints"
    assert modules[1]["name"] == "Database Layer"


def test_extract_workflows_ordered_steps():
    """Verify sequential workflow detection and step preservation."""
    paragraphs = [
        "Processing Workflow",
        "1. Upload DOCX file",
        "2. Validate file type and size",
        "3. Extract paragraphs and tables",
        "4. Clean and normalize text",
        "5. Detect sections"
    ]
    workflows = extract_workflows(paragraphs)
    assert len(workflows) == 1
    assert workflows[0]["name"] == "Processing Workflow"
    assert len(workflows[0]["steps"]) == 5
    # Verify order is preserved
    assert workflows[0]["steps"][0] == "Upload DOCX file"
    assert workflows[0]["steps"][1] == "Validate file type and size"
    assert workflows[0]["steps"][4] == "Detect sections"


def test_extract_workflows_arrow_flow():
    """Verify sequential flow using arrow notation."""
    paragraphs = [
        "Upload -> Validation -> Extraction -> Cleaning -> Summary"
    ]
    workflows = extract_workflows(paragraphs)
    assert len(workflows) == 1
    assert workflows[0]["steps"] == ["Upload", "Validation", "Extraction", "Cleaning", "Summary"]


def test_extract_apis():
    """Verify detection of HTTP methods, endpoints, and API keywords."""
    paragraphs = [
        "The system exposes POST /upload to handle document ingestion.",
        "Call GET /analysis to retrieve the structured output.",
        "Search endpoint is available at POST /search for keyword queries.",
        "Health check route GET /health returns status."
    ]
    apis = extract_apis(paragraphs)
    assert len(apis) == 4

    endpoints = [a["endpoint"] for a in apis]
    methods = [a["method"] for a in apis]

    assert "/upload" in endpoints
    assert "/analysis" in endpoints
    assert "/search" in endpoints
    assert "/health" in endpoints

    assert "POST" in methods
    assert "GET" in methods


def test_extract_apis_from_table():
    """Verify API extraction from specification table."""
    table = [
        ["Endpoint", "Method", "Purpose"],
        ["/modules", "GET", "Return detected modules"],
        ["/tour", "GET", "Return guided tour steps"]
    ]
    apis = extract_apis([], tables=[table])
    assert len(apis) == 2
    assert apis[0]["endpoint"] == "/modules"
    assert apis[0]["method"] == "GET"
    assert apis[0]["description"] == "Return detected modules"


def test_extract_database_entities():
    """Verify extraction of database entities from text and tables."""
    paragraphs = [
        "The system defines tables for projects, documents, modules, and workflows.",
        "Table: user_accounts with fields for username and hash."
    ]
    table = [
        ["Table", "Purpose"],
        ["audit_logs", "Stores system actions"]
    ]
    entities = extract_database_entities(paragraphs, tables=[table])
    assert "projects" in entities
    assert "documents" in entities
    assert "modules" in entities
    assert "workflows" in entities
    assert "user_accounts" in entities
    assert "audit_logs" in entities


def test_extract_features_structure():
    """Verify extract_features returns the exact required dictionary structure."""
    dummy_doc = {
        "paragraphs": [
            "Module 1: Parser. Parses DOCX.",
            "Pipeline Flow",
            "1. Ingest",
            "2. Process",
            "POST /ingest - accepts documents",
            "Tables for projects and documents."
        ],
        "tables": []
    }
    result = extract_features(dummy_doc)

    assert "modules" in result
    assert "workflows" in result
    assert "apis" in result
    assert "database_entities" in result

    assert isinstance(result["modules"], list)
    assert isinstance(result["workflows"], list)
    assert isinstance(result["apis"], list)
    assert isinstance(result["database_entities"], list)
    assert len(result["modules"]) >= 1
    assert len(result["workflows"]) >= 1
    assert len(result["apis"]) >= 1
    assert len(result["database_entities"]) >= 1
