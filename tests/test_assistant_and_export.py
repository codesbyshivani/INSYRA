import io
import pytest
from docx import Document
from app import create_app
from logic.assistant_service import (
    answer_assistant_question,
    is_unrelated_query,
    FALLBACK_MESSAGE,
    SAFETY_RESPONSE,
)
from logic.report_exporter import (
    generate_docx_report,
    generate_pdf_report,
    REQUIRED_SECTIONS,
)
from routes.upload import INVALID_SRS_EXPORT_MESSAGE


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def sample_context():
    """Rich sample context based strictly on extracted SRS data."""
    return {
        "is_valid_srs": True,
        "project_name": "Online Library Management System",
        "purpose": "To automate book borrowing, returns, catalog searches, and member management for university libraries.",
        "scope": "Covers student registration, librarian cataloging, fine calculations, and automated email reminders.",
        "summary": "A web-based system designed to streamline library circulation and catalog tracking.",
        "objectives": [
            "Provide automated book search and loan tracking.",
            "Reduce manual register overhead for librarians by 90%.",
            "Calculate late return fines automatically."
        ],
        "modules": [
            {
                "name": "Authentication Module",
                "description": "Handles login and role-based access for students and librarians."
            },
            {
                "name": "Book Catalog Module",
                "description": "Allows search, filtering, and stock updates for books."
            },
            {
                "name": "Borrowing Module",
                "description": "Tracks issue dates, return due dates, and renewals."
            }
        ],
        "workflows": [
            {
                "name": "Book Checkout Workflow",
                "steps": [
                    "Student scans library card",
                    "System verifies membership validity",
                    "Librarian scans book barcode",
                    "System issues loan and sets due date"
                ]
            }
        ],
        "apis": [
            {"method": "GET", "endpoint": "/api/books", "description": "Retrieve catalog list"},
            {"method": "POST", "endpoint": "/api/loans", "description": "Create a new checkout loan"}
        ],
        "database_entities": [
            {"name": "users", "columns": ["id", "username", "role", "email"]},
            {"name": "books", "columns": ["id", "isbn", "title", "author", "copies"]},
            {"name": "loans", "columns": ["id", "user_id", "book_id", "due_date"]}
        ],
        "technologies": {
            "backend": ["Python", "Flask"],
            "frontend": ["HTML", "CSS", "JavaScript"],
            "database": ["MySQL"]
        },
        "developer_mode": {
            "what_is_this_project": "Online Library Management System",
            "what_problem_does_it_solve": "Automates library circulation and catalog tracking.",
            "main_modules": ["Authentication Module", "Book Catalog Module", "Borrowing Module"],
            "database_overview": ["users", "books", "loans"],
            "apis_overview": ["GET /api/books", "POST /api/loans"],
            "workflow_overview": ["Book Checkout Workflow"],
            "what_to_learn_first": "Start with Project Overview and database schema."
        },
        "learning_roadmap": [
            {"step_number": 1, "title": "Project Overview", "description": "Read purpose and scope."},
            {"step_number": 2, "title": "Database Understanding", "description": "Study users, books, loans."},
            {"step_number": 3, "title": "Modules", "description": "Understand authentication and cataloging."},
            {"step_number": 4, "title": "APIs", "description": "Explore /api/books and /api/loans."},
            {"step_number": 5, "title": "Workflow", "description": "Review checkout workflow."},
            {"step_number": 6, "title": "System Architecture", "description": "Review end-to-end pipeline."}
        ],
        "er_diagram": {
            "entities": [
                {"name": "users", "pk": "id", "attributes": ["username", "role"], "relationships": ["loans"]},
                {"name": "books", "pk": "id", "attributes": ["isbn", "title"], "relationships": ["loans"]},
                {"name": "loans", "pk": "id", "attributes": ["user_id", "book_id"], "relationships": ["users", "books"]}
            ]
        },
        "architecture_diagram": {
            "steps": [
                {"name": "Frontend", "desc": "User UI"},
                {"name": "Flask App", "desc": "Business Logic"}
            ]
        },
        "dfd_data": {
            "has_dfd": True,
            "steps_count": 4
        },
        "db_verification": {
            "display_status": "Projects Saved: ✅ Documents Saved: ✅ Modules Saved: ✅ Workflows Saved: ✅",
            "report": "All tables verified in MySQL."
        }
    }


# =====================================================================
# FEATURE 1: INSYRA ASSISTANT LOGIC TESTS
# =====================================================================

def test_assistant_answers_purpose(sample_context):
    """Verify assistant correctly answers questions about project purpose."""
    answer = answer_assistant_question("What is the purpose?", sample_context)
    assert sample_context["purpose"] in answer
    assert "Purpose" in answer


def test_assistant_answers_scope(sample_context):
    """Verify assistant correctly answers questions about project scope."""
    answer = answer_assistant_question("What is the scope?", sample_context)
    assert sample_context["scope"] in answer
    assert "Scope" in answer


def test_assistant_answers_objectives(sample_context):
    """Verify assistant correctly answers questions about project objectives."""
    answer = answer_assistant_question("Show objectives", sample_context)
    assert "Objectives" in answer
    assert "automated book search" in answer


def test_assistant_answers_problem_solved(sample_context):
    """Verify assistant correctly explains the problem the project solves."""
    answer = answer_assistant_question("What problem does this project solve?", sample_context)
    assert "Problem Solved" in answer
    assert "automate book borrowing" in answer or "circulation" in answer


def test_assistant_answers_modules(sample_context):
    """Verify assistant correctly lists and explains modules."""
    answer1 = answer_assistant_question("Show modules", sample_context)
    assert "Authentication Module" in answer1
    assert "Book Catalog Module" in answer1

    answer2 = answer_assistant_question("Explain modules", sample_context)
    assert "Authentication Module" in answer2
    assert "Handles login" in answer2


def test_assistant_answers_workflows(sample_context):
    """Verify assistant correctly answers workflow questions."""
    answer = answer_assistant_question("Show workflow", sample_context)
    assert "Book Checkout Workflow" in answer
    assert "Student scans library card" in answer

    answer_explain = answer_assistant_question("Explain workflow", sample_context)
    assert "Book Checkout Workflow" in answer_explain


def test_assistant_answers_apis(sample_context):
    """Verify assistant correctly answers API questions."""
    answer = answer_assistant_question("Show APIs", sample_context)
    assert "[GET] /api/books" in answer
    assert "[POST] /api/loans" in answer


def test_assistant_answers_database_entities(sample_context):
    """Verify assistant correctly answers database questions."""
    answer = answer_assistant_question("Show database entities", sample_context)
    assert "users" in answer
    assert "books" in answer
    assert "loans" in answer


def test_assistant_answers_technologies(sample_context):
    """Verify assistant correctly reports detected technologies."""
    answer = answer_assistant_question("What technologies are used?", sample_context)
    assert "Python" in answer
    assert "Flask" in answer
    assert "MySQL" in answer


def test_assistant_answers_summary_and_what_it_does(sample_context):
    """Verify assistant handles 'Summarize this project' and 'What does this project do?'."""
    ans1 = answer_assistant_question("Summarize this project", sample_context)
    assert "Online Library Management System" in ans1

    ans2 = answer_assistant_question("What does this project do?", sample_context)
    assert "Online Library Management System" in ans2


def test_assistant_answers_developer_learning_first(sample_context):
    """Verify assistant guides a new developer on what to learn first."""
    answer = answer_assistant_question("What should a new developer learn first?", sample_context)
    assert "Step 1:" in answer or "First:" in answer or "Start with" in answer


def test_assistant_missing_data_safe_fallback():
    """
    If data does not exist in the uploaded SRS:
    Display: 'That information is not available in the uploaded SRS document.'
    """
    empty_context = {
        "is_valid_srs": True,
        "project_name": "Minimal Project",
        "purpose": "",
        "scope": "",
        "summary": "",
        "objectives": [],
        "modules": [],
        "workflows": [],
        "apis": [],
        "database_entities": [],
        "technologies": {}
    }
    ans_apis = answer_assistant_question("Show APIs", empty_context)
    assert ans_apis == FALLBACK_MESSAGE
    assert ans_apis == "That information is not available in the uploaded SRS document."

    ans_db = answer_assistant_question("Show database entities", empty_context)
    assert ans_db == FALLBACK_MESSAGE

    ans_wf = answer_assistant_question("Show workflow", empty_context)
    assert ans_wf == FALLBACK_MESSAGE


def test_assistant_unrelated_queries_safety_response(sample_context):
    """
    If the user asks questions unrelated to the uploaded SRS:
    Must return the exact safety rule response and must never attempt to hallucinate.
    """
    unrelated_queries = [
        "Who won IPL?",
        "Tell me a joke.",
        "What is Artificial Intelligence?",
        "Write Python code.",
        "How do I build a website?",
        "Give relationship advice.",
        "What is the weather today?",
        "Who is the president of USA?",
        "Write a poem about nature"
    ]
    for query in unrelated_queries:
        assert is_unrelated_query(query) is True
        ans = answer_assistant_question(query, sample_context)
        assert ans == SAFETY_RESPONSE
        assert "INSYRA Assistant can only answer questions based on the uploaded SRS document." in ans
        assert "contact the project owner, team lead, project manager" in ans


# =====================================================================
# FEATURE 1: ASSISTANT HTTP API ENDPOINT TESTS
# =====================================================================

def test_assistant_api_success(client):
    """Verify /api/assistant endpoint returns structured JSON response."""
    response = client.post(
        "/api/assistant",
        json={"question": "What is the purpose?", "file": "sample_srs.docx"}
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "success"
    assert "question" in data
    assert "answer" in data
    assert len(data["answer"]) > 0


def test_assistant_api_missing_question(client):
    """Verify /api/assistant returns 400 when question is empty."""
    response = client.post("/api/assistant", json={"question": ""})
    assert response.status_code == 400
    data = response.get_json()
    assert data["status"] == "error"
    assert "Please provide a question" in data["message"]


# =====================================================================
# FEATURE 2: EXPORT ANALYSIS REPORT TESTS
# =====================================================================

def test_docx_report_generation_structure_and_16_sections(sample_context):
    """
    Verify DOCX report contains:
    - Cover page: INSYRA, 'Where Projects Start Making Sense.', Analysis Report, Version 1.0, document name, timestamp.
    - All 16 standard sections in exact order.
    """
    file_bytes = generate_docx_report(sample_context, "library_srs.docx")
    assert file_bytes.startswith(b"PK\x03\x04")

    # Open with python-docx and inspect text content
    doc = Document(io.BytesIO(file_bytes))
    full_text = "\n".join([p.text for p in doc.paragraphs])

    # Check cover page
    assert "INSYRA" in full_text
    assert "Where Projects Start Making Sense." in full_text
    assert "Analysis Report" in full_text
    assert "Version 1.0" in full_text
    assert "library_srs.docx" in full_text

    # Check all 16 required sections in exact order
    for idx, section_name in enumerate(REQUIRED_SECTIONS, 1):
        expected_title = f"{idx}. {section_name}"
        assert expected_title in full_text, f"Missing section title in DOCX: {expected_title}"


def test_pdf_report_generation_structure_and_16_sections(sample_context):
    """
    Verify PDF report generates valid PDF 1.4 output with:
    - %PDF-1.4 header
    - Cover page and all 16 sections
    - Valid %%EOF trailer
    """
    file_bytes = generate_pdf_report(sample_context, "library_srs.docx")
    assert file_bytes.startswith(b"%PDF-1.4")
    assert b"%%EOF" in file_bytes

    # Convert bytes to string (latin-1 preserves PDF text streams)
    pdf_str = file_bytes.decode("latin-1", errors="ignore")
    assert "INSYRA" in pdf_str
    assert "Where Projects Start Making Sense." in pdf_str
    assert "Analysis Report" in pdf_str

    for idx, section_name in enumerate(REQUIRED_SECTIONS, 1):
        expected_title = f"{idx}. {section_name}"
        assert expected_title in pdf_str, f"Missing section title in PDF: {expected_title}"


def test_export_docx_endpoint(client):
    """Verify /export/docx endpoint produces a downloadable attachment with correct headers."""
    response = client.get("/export/docx?file=sample_srs.docx")
    assert response.status_code == 200
    assert "application/vnd.openxmlformats-officedocument.wordprocessingml.document" in response.content_type
    assert "attachment;" in response.headers.get("Content-Disposition", "")
    assert response.data.startswith(b"PK\x03\x04")


def test_export_pdf_endpoint(client):
    """Verify /export/pdf endpoint produces a downloadable PDF attachment with correct headers."""
    response = client.get("/export/pdf?file=sample_srs.docx")
    assert response.status_code == 200
    assert "application/pdf" in response.content_type
    assert "attachment;" in response.headers.get("Content-Disposition", "")
    assert response.data.startswith(b"%PDF-1.4")


def test_invalid_srs_cannot_be_exported(client, tmp_path):
    """
    Invalid SRS Rule:
    Invalid documents must not be exported.
    Return exact error message: 'Cannot export report because the uploaded document failed SRS validation.'
    """
    # Create an invalid document containing only greetings
    from docx import Document as NewDoc
    doc = NewDoc()
    doc.add_paragraph("Hello world. This is just a test sentence.")
    invalid_file = tmp_path / "invalid_test_srs.docx"
    doc.save(str(invalid_file))

    # Test via mock / upload directory
    import shutil
    from flask import current_app
    with client.application.app_context():
        upload_folder = current_app.config["UPLOAD_FOLDER"]
        dest = f"{upload_folder}/invalid_test_srs.docx"
        shutil.copy(str(invalid_file), dest)

    try:
        # Request JSON export for invalid file
        response = client.get(
            "/export/pdf?file=invalid_test_srs.docx",
            headers={"Accept": "application/json"}
        )
        assert response.status_code == 400
        data = response.get_json()
        assert data["status"] == "error"
        assert data["message"] == "Cannot export report because the uploaded document failed SRS validation."
        assert data["message"] == INVALID_SRS_EXPORT_MESSAGE
    finally:
        import os
        if os.path.exists(dest):
            os.remove(dest)


def test_dashboard_renders_assistant_and_export_components(client):
    """Verify dashboard UI contains Assistant card and Export Analysis Report card."""
    response = client.get("/dashboard?file=sample_srs.docx")
    assert response.status_code == 200
    html = response.data.decode("utf-8")

    # Feature 1: Assistant UI elements
    assert "INSYRA Assistant" in html
    assert "Ask questions about the uploaded SRS document." in html
    assert "What is the purpose?" in html
    assert "Show modules" in html
    assert "Show APIs" in html
    assert "Show workflow" in html
    assert "Show objectives" in html
    assert "What technologies are used?" in html
    assert "Summarize this project" in html

    # Feature 2: Export UI elements
    assert "Export Analysis Report" in html
    assert "Download PDF Report" in html
    assert "Download DOCX Report" in html
    assert "/export/pdf" in html
    assert "/export/docx" in html
