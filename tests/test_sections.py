import pytest
from logic.section_detector import detect_sections, normalize_heading, match_section_name
from logic.project_analyzer import analyze_project, extract_project_name
from logic.summary_builder import build_summary


def test_normalize_heading():
    """Verify heading normalization strips numbers and special chars."""
    assert normalize_heading("1. Executive Summary") == "executive summary"
    assert normalize_heading("2.1 Project Purpose:") == "project purpose"
    assert normalize_heading("Section 4 - Functional Requirements") == "functional requirements"


def test_match_section_name():
    """Verify matching normalized headings to canonical keys."""
    assert match_section_name("executive summary") == "executive_summary"
    assert match_section_name("purpose") == "purpose"
    assert match_section_name("scope") == "scope"
    assert match_section_name("database") == "database"
    assert match_section_name("unknown header") is None


def test_detect_sections_grouping():
    """Verify paragraphs are grouped under detected canonical sections."""
    paragraphs = [
        "SRS VISION AI – Project Document",
        "1. Executive Summary",
        "This project helps interns analyze SRS files.",
        "2. Scope",
        "In scope: document upload, parsing, and rule-based extraction.",
        "3. Database Requirements",
        "Requires MySQL tables for projects, documents, modules, and workflows.",
        "4. Testing",
        "Unit testing with pytest."
    ]

    sections, unassigned = detect_sections(paragraphs)

    assert "SRS VISION AI – Project Document" in unassigned
    assert "executive_summary" in sections
    assert "This project helps interns analyze SRS files." in sections["executive_summary"]
    assert "scope" in sections
    assert "database" in sections
    assert "testing" in sections


def test_extract_project_name():
    """Verify project name extraction from title or header lines."""
    paragraphs = [
        "SRS VISION AI – Smart Project Explainer",
        "1. Executive Summary"
    ]
    name = extract_project_name(paragraphs, ["SRS VISION AI – Smart Project Explainer"])
    assert "SRS VISION AI" in name or "Smart Project Explainer" in name


def test_build_summary():
    """Verify nutshell summary generation."""
    summary = build_summary(
        project_name="SRS Vision AI",
        purpose="Help interns understand SRS documents.",
        scope="Upload and analyze DOCX files.",
        objectives=["Parse paragraphs", "Extract tables"]
    )
    assert "SRS Vision AI" in summary
    assert "Help interns understand SRS documents." in summary
    assert "Scope:" in summary
    assert "Key objectives include:" in summary


def test_analyze_project_structure():
    """Verify analyze_project returns required structured output."""
    sample_parsed = {
        "filename": "sample.docx",
        "paragraphs": [
            "Project Name: HealthCare Portal",
            "1. Introduction",
            "A web portal for patient appointment scheduling.",
            "2. Scope",
            "Online booking and doctor schedule management.",
            "3. Objectives",
            "1. Reduce patient wait times.",
            "2. Automate notifications."
        ],
        "tables": []
    }

    result = analyze_project(sample_parsed)

    # Check required keys
    assert "project_name" in result
    assert "purpose" in result
    assert "scope" in result
    assert "objectives" in result
    assert "sections" in result
    assert "summary" in result

    assert result["project_name"] == "HealthCare Portal"
    assert result["purpose"] == "A web portal for patient appointment scheduling."
    assert result["scope"] == "Online booking and doctor schedule management."
    assert len(result["objectives"]) == 2
    assert "HealthCare Portal" in result["summary"]
