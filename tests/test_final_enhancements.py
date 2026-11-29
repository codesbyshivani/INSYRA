import pytest
from app import create_app
from logic.project_analyzer import validate_srs_document, extract_objectives, analyze_project, SRS_REJECTION_MESSAGE
from logic.keyword_extractor import extract_features
from logic.api_extractor import extract_apis
from logic.dashboard_service import (
    generate_er_diagram_data,
    generate_architecture_diagram,
    generate_dfd_data,
    generate_role_views,
    verify_database_storage,
    generate_statistics,
)


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


# =====================================================================
# PRIORITY 1: EMPTY SRS VALIDATION
# =====================================================================

@pytest.mark.parametrize("invalid_text", [
    "Hello World",
    "Testing",
    "This is a sample file",
    "Good morning everyone",
    "random meaningless text without software structure",
    ""
])
def test_empty_srs_validation_rejection(invalid_text):
    """
    Verify rejection of insufficient or meaningless documents.
    Must return exact message:
    'This document does not contain sufficient Software Requirements Specification information. Please upload a valid SRS document.'
    """
    parsed_doc = {
        "filename": "invalid.docx",
        "paragraphs": [invalid_text] if invalid_text else [],
        "combined_text": invalid_text,
        "word_count": len(invalid_text.split()),
        "tables": []
    }

    is_valid, error_msg = validate_srs_document(parsed_doc)
    assert is_valid is False
    assert error_msg == "This document does not contain sufficient Software Requirements Specification information. Please upload a valid SRS document."

    # When analyzed, must NOT generate modules, workflows, APIs, database entities, or objectives
    project_result = analyze_project(parsed_doc)
    assert project_result["is_valid_srs"] is False
    assert len(project_result["objectives"]) == 0
    assert project_result["purpose"] == ""
    assert project_result["scope"] == ""

    features_result = extract_features(parsed_doc)
    assert len(features_result["modules"]) == 0
    assert len(features_result["workflows"]) == 0
    assert len(features_result["apis"]) == 0
    assert len(features_result["database_entities"]) == 0


def test_valid_srs_document_acceptance():
    """Verify that a legitimate SRS document with structure is accepted."""
    valid_doc = {
        "filename": "valid_srs.docx",
        "paragraphs": [
            "Project Name: Online Library Management System",
            "1. Purpose",
            "The purpose of this software is to manage books, student borrowing records, and librarian cataloging.",
            "2. Scope",
            "Covers book registration, loan tracking, member notifications, and fine calculations.",
            "3. Functional Requirements",
            "The system shall authenticate librarians and students.",
            "The system shall record checkout transactions."
        ],
        "tables": []
    }
    is_valid, msg = validate_srs_document(valid_doc)
    assert is_valid is True
    assert msg == ""


# =====================================================================
# PRIORITY 2: DATABASE ER DIAGRAM
# =====================================================================

def test_er_diagram_generation_and_required_labels():
    """
    Verify ER Diagram generation has required labels:
    Entity, Primary Key, Attribute, Relationship.
    """
    entities = ["projects", "documents", "modules", "workflows", "borrowers"]
    erd_data = generate_er_diagram_data(entities)

    assert "entities" in erd_data
    assert "mermaid_code" in erd_data
    assert "legend" in erd_data

    # Check required labels in legend and entities
    legend = erd_data["legend"]
    assert "Entity" in legend["entity"]
    assert "Primary Key" in legend["primary_key"]
    assert "Attribute" in legend["attribute"]
    assert "Relationship" in legend["relationship"]

    # Check Mermaid code contains ER diagram relationships
    mermaid = erd_data["mermaid_code"]
    assert "erDiagram" in mermaid
    assert "PROJECTS ||--o{ DOCUMENTS" in mermaid
    assert "PK" in mermaid
    assert "Primary Key" in mermaid
    assert "Attribute" in mermaid
    assert "Relationship" in mermaid

    # Check that custom extracted entity is incorporated dynamically
    entity_names = [e["name"] for e in erd_data["entities"]]
    assert "borrowers" in entity_names


# =====================================================================
# PRIORITY 3: SYSTEM ARCHITECTURE DIAGRAM
# =====================================================================

def test_system_architecture_diagram():
    """
    Verify System Architecture diagram generation:
    Frontend -> Upload Module -> Validation Layer -> DOCX Parser -> Text Cleaner
    -> Section Detector -> Project Analyzer -> Feature Extractors -> Database Layer -> Dashboard
    """
    arch_data = generate_architecture_diagram([{"name": "Auth Module"}])
    assert "mermaid_code" in arch_data
    assert "steps" in arch_data

    steps = [s["name"] for s in arch_data["steps"]]
    assert "Frontend" in steps
    assert "Upload Module" in steps
    assert "Validation Layer" in steps
    assert "DOCX Parser" in steps
    assert "Text Cleaner" in steps
    assert "Section Detector" in steps
    assert "Project Analyzer" in steps
    assert "Feature Extractors" in steps
    assert "Database Layer" in steps
    assert "Dashboard" in steps


# =====================================================================
# PRIORITY 4: DFD (DATA FLOW DIAGRAM)
# =====================================================================

def test_dfd_generation_insufficient_workflows():
    """Verify DFD is not generated when workflow information is insufficient."""
    # Empty workflows
    dfd_empty = generate_dfd_data([], "INSYRA")
    assert dfd_empty["has_dfd"] is False
    assert dfd_empty["message"] == "Insufficient workflow information to generate Data Flow Diagram."

    # Single step workflow
    dfd_single = generate_dfd_data([{"name": "Short Flow", "steps": ["Single step"]}], "INSYRA")
    assert dfd_single["has_dfd"] is False
    assert dfd_single["message"] == "Insufficient workflow information to generate Data Flow Diagram."


def test_dfd_generation_sufficient_workflows():
    """Verify DFD Level 0 and Level 1 are generated when sufficient workflow exists."""
    workflows = [{
        "name": "Book Borrowing Flow",
        "steps": [
            "Search book by title",
            "Validate student card",
            "Issue book loan",
            "Update catalog inventory"
        ]
    }]
    dfd = generate_dfd_data(workflows, "LibraryMS")
    assert dfd["has_dfd"] is True
    assert "level_0_mermaid" in dfd
    assert "level_1_mermaid" in dfd

    # Level 0 shows External Entity, Process, Data Store, Data Flow
    l0 = dfd["level_0_mermaid"]
    assert "External Entity" in l0
    assert "Process" in l0 or "0.0" in l0
    assert "Data Store" in l0
    assert "Data Flow" in l0

    # Level 1 decomposes into extracted workflow steps
    l1 = dfd["level_1_mermaid"]
    assert "P1" in l1
    assert "Search book by title" in l1
    assert "Validate student card" in l1


# =====================================================================
# PRIORITY 5: TESTER VIEW IMPROVEMENT
# =====================================================================

def test_tester_view_structured_formatting():
    """Verify Tester View has numbered test cases, expected results, and grouped validation rules."""
    project_data = {
        "project_name": "Test App",
        "purpose": "A test application.",
        "scope": "Testing scope with file limit 16 MB.",
        "sections": {
            "requirements": ["System shall authenticate users.", "System shall reject unverified files."],
            "testing": ["Execute regression test suite.", "Verify database records."]
        }
    }
    feature_data = {
        "modules": [{"name": "Auth", "purpose": "Login"}],
        "workflows": [{"name": "Login Flow", "steps": ["Enter credentials", "Verify password", "Grant access"]}],
        "apis": [{"method": "POST", "endpoint": "/login", "description": "User login"}],
        "database_entities": ["users"]
    }

    views = generate_role_views(project_data, feature_data)
    assert "tester" in views
    tester_view = views["tester"]

    assert "test_cases" in tester_view
    assert len(tester_view["test_cases"]) >= 3
    for tc in tester_view["test_cases"]:
        assert "title" in tc
        assert "expected_result" in tc

    assert "grouped_validation_rules" in tester_view
    assert any("Validation Rule" in r for r in tester_view["grouped_validation_rules"])

    assert "grouped_requirements" in tester_view
    assert len(tester_view["grouped_requirements"]) > 0


# =====================================================================
# PRIORITY 6: API EXTRACTION IMPROVEMENT
# =====================================================================

def test_api_extraction_dynamic_ids_and_methods():
    """
    Verify extraction supports:
    GET, POST, PUT, DELETE, PATCH
    and detects:
    /upload, /user/{id}, /project/create, /api/v1/items
    """
    paragraphs = [
        "The system exposes POST /upload to handle document ingestion.",
        "Endpoint GET /user/{id} - returns detailed user profile.",
        "Use POST /project/create : Creates a new project workspace.",
        "Update items via PUT /api/v1/items - updates item records.",
        "Remove resource with DELETE /user/{id}/delete.",
        "Modify status using PATCH /user/{id}/status - partial update."
    ]

    apis = extract_apis(paragraphs)
    endpoints = [a["endpoint"] for a in apis]
    methods = [a["method"] for a in apis]

    assert "/upload" in endpoints
    assert "/user/{id}" in endpoints
    assert "/project/create" in endpoints
    assert "/api/v1/items" in endpoints
    assert "/user/{id}/delete" in endpoints
    assert "/user/{id}/status" in endpoints

    assert "GET" in methods
    assert "POST" in methods
    assert "PUT" in methods
    assert "DELETE" in methods
    assert "PATCH" in methods

    # Verify no trailing braces were cut off in dynamic IDs
    assert not any(ep.endswith("{id") for ep in endpoints)


# =====================================================================
# PRIORITY 7: DATABASE STORAGE VERIFICATION
# =====================================================================

def test_database_verification_status():
    """Verify database verification returns status badges and storage report."""
    status = verify_database_storage()
    assert "display_status" in status
    assert "report" in status
    assert "Projects Saved:" in status["display_status"]
    assert "Documents Saved:" in status["display_status"]
    assert "Modules Saved:" in status["display_status"]
    assert "Workflows Saved:" in status["display_status"]


# =====================================================================
# PRIORITY 8: OBJECTIVES SECTION RELIABILITY
# =====================================================================

def test_objectives_reliability():
    """Verify objectives extraction from Objectives, Goals, numbered and bullet lists."""
    sections_with_obj = {
        "objectives": [
            "1. Provide seamless document upload and validation.",
            "2. Generate interactive diagrams and visual insights.",
            "• Enable multi-role project understanding for interns."
        ]
    }
    objs = extract_objectives(sections_with_obj)
    assert len(objs) == 3
    assert "Provide seamless document upload and validation" in objs[0]

    # When no objectives exist, must return empty list (no fake objectives)
    sections_empty = {}
    objs_empty = extract_objectives(sections_empty)
    assert len(objs_empty) == 0


# =====================================================================
# DASHBOARD RENDERING & INTEGRATION
# =====================================================================

def test_dashboard_renders_with_insyra_enhancements(client):
    """Verify dashboard renders successfully with INSYRA branding and new enhancement sections."""
    response = client.get("/dashboard?file=sample_srs.docx")
    assert response.status_code == 200
    html = response.data.decode("utf-8")

    # Branding & Tagline
    assert "INSYRA" in html
    assert "Where Projects Start Making Sense." in html

    # Sections
    assert "System Architecture" in html
    assert "Database &amp; ER Diagram" in html or "Database & ER Diagram" in html
    assert "Entity" in html
    assert "Primary Key" in html
    assert "Attribute" in html
    assert "Relationship" in html
    assert "Database Verification Status" in html
    assert "Projects Saved:" in html
