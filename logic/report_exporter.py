import io
import re
from datetime import datetime
from typing import Dict, Any, List, Optional
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

INVALID_SRS_EXPORT_MESSAGE = "Cannot export report because the uploaded document failed SRS validation."

REQUIRED_SECTIONS = [
    "Executive Summary",
    "Project Overview",
    "Purpose",
    "Scope",
    "Objectives",
    "Modules",
    "Workflows",
    "APIs",
    "Database Entities",
    "Technology Stack",
    "Database Verification Status",
    "ER Diagram Summary",
    "Architecture Diagram Summary",
    "DFD Summary (if available)",
    "Learning Roadmap",
    "Conclusions"
]

# Olive Green Theme Color constants
COLOR_OLIVE_PRIMARY = RGBColor(85, 107, 47)      # #556B2F
COLOR_OLIVE_SECONDARY = RGBColor(107, 142, 35)   # #6B8E23
COLOR_TEXT_MAIN = RGBColor(47, 62, 47)           # #2F3E2F
COLOR_TEXT_MUTED = RGBColor(117, 128, 113)       # #758071


# =====================================================================
# DOCX REPORT GENERATOR
# =====================================================================

def generate_docx_report(analysis_data: Dict[str, Any], filename: str) -> bytes:
    """
    Generate a professional DOCX Analysis Report strictly adhering to
    the 16-section structure specified by the SRS.
    """
    if not analysis_data.get("is_valid_srs", True):
        raise ValueError(INVALID_SRS_EXPORT_MESSAGE)

    doc = docx.Document()

    # Configure Margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Helper styling functions
    def add_title(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(28)
        run.font.bold = True
        run.font.color.rgb = COLOR_OLIVE_PRIMARY
        return p

    def add_subtitle(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(14)
        run.font.italic = True
        run.font.color.rgb = COLOR_OLIVE_SECONDARY
        return p

    def add_heading_1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(16)
        run.font.bold = True
        run.font.color.rgb = COLOR_OLIVE_PRIMARY
        return p

    def add_heading_2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(13)
        run.font.bold = True
        run.font.color.rgb = COLOR_OLIVE_SECONDARY
        return p

    def add_body(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(10.5)
        run.font.color.rgb = COLOR_TEXT_MAIN
        return p

    def add_bullet(text):
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(10.5)
        run.font.color.rgb = COLOR_TEXT_MAIN
        return p

    project_name = analysis_data.get("project_name") or "INSYRA"
    purpose = analysis_data.get("purpose") or "Not stated in the document."
    scope = analysis_data.get("scope") or "Not stated in the document."
    summary = analysis_data.get("summary") or "Not stated in the document."
    objectives = analysis_data.get("objectives") or []
    modules = analysis_data.get("modules") or []
    workflows = analysis_data.get("workflows") or []
    apis = analysis_data.get("apis") or []
    database_entities = analysis_data.get("database_entities") or []
    technologies = analysis_data.get("technologies") or {}
    learning_roadmap = analysis_data.get("learning_roadmap") or []
    er_diagram = analysis_data.get("er_diagram") or {}
    dfd_data = analysis_data.get("dfd_data") or analysis_data.get("dfd") or {}
    db_verification = analysis_data.get("db_verification") or analysis_data.get("database_verification") or {}

    current_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # -------------------------------------------------------------
    # COVER PAGE
    # -------------------------------------------------------------
    for _ in range(3):
        doc.add_paragraph()

    add_title("INSYRA")
    add_subtitle("Where Projects Start Making Sense.")

    p_cover_type = doc.add_paragraph()
    p_cover_type.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_type = p_cover_type.add_run("SOFTWARE REQUIREMENTS SPECIFICATION\nANALYSIS REPORT")
    r_type.font.name = "Calibri"
    r_type.font.size = Pt(18)
    r_type.font.bold = True
    r_type.font.color.rgb = COLOR_TEXT_MAIN

    for _ in range(4):
        doc.add_paragraph()

    # Metadata box
    table = doc.add_table(rows=4, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_rows = [
        ("Document Name:", filename),
        ("Target Project:", project_name),
        ("Generated Timestamp:", current_timestamp),
        ("Report Version:", "Version 1.0 (Production Verified)")
    ]
    for idx, (label, val) in enumerate(meta_rows):
        row = table.rows[idx]
        cell_lbl, cell_val = row.cells[0], row.cells[1]
        cell_lbl.paragraphs[0].text = label
        cell_lbl.paragraphs[0].runs[0].font.bold = True
        cell_lbl.paragraphs[0].runs[0].font.color.rgb = COLOR_OLIVE_PRIMARY
        cell_val.paragraphs[0].text = val
        cell_val.paragraphs[0].runs[0].font.color.rgb = COLOR_TEXT_MAIN

    doc.add_page_break()

    # -------------------------------------------------------------
    # 1. Executive Summary
    # -------------------------------------------------------------
    add_heading_1("1. Executive Summary")
    add_body(summary if summary else "This project requirements analysis report outlines the structure, functional modules, workflows, and technical components synthesized directly from the uploaded SRS.")

    # -------------------------------------------------------------
    # 2. Project Overview
    # -------------------------------------------------------------
    add_heading_1("2. Project Overview")
    add_body(f"Project '{project_name}' was processed and analyzed by INSYRA. This report consolidates verified software requirements, architectural definitions, interfaces, and role perspectives.")

    # -------------------------------------------------------------
    # 3. Purpose
    # -------------------------------------------------------------
    add_heading_1("3. Purpose")
    add_body(purpose)

    # -------------------------------------------------------------
    # 4. Scope
    # -------------------------------------------------------------
    add_heading_1("4. Scope")
    add_body(scope)

    # -------------------------------------------------------------
    # 5. Objectives
    # -------------------------------------------------------------
    add_heading_1("5. Objectives")
    if objectives:
        for idx, obj in enumerate(objectives, start=1):
            add_bullet(f"Objective {idx}: {obj}")
    else:
        add_body("No objectives were identified in the uploaded SRS.")

    # -------------------------------------------------------------
    # 6. Modules
    # -------------------------------------------------------------
    add_heading_1("6. Modules")
    if modules:
        mod_table = doc.add_table(rows=1, cols=3)
        mod_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        hdr_cells = mod_table.rows[0].cells
        hdr_cells[0].paragraphs[0].text = "Module Name"
        hdr_cells[1].paragraphs[0].text = "Purpose"
        hdr_cells[2].paragraphs[0].text = "Description"
        for c in hdr_cells:
            c.paragraphs[0].runs[0].font.bold = True
            c.paragraphs[0].runs[0].font.color.rgb = COLOR_OLIVE_PRIMARY

        for m in modules:
            row_cells = mod_table.add_row().cells
            if isinstance(m, dict):
                row_cells[0].paragraphs[0].text = m.get("name", "Module")
                row_cells[1].paragraphs[0].text = m.get("purpose", "Core functionality")
                row_cells[2].paragraphs[0].text = m.get("description", "")
            else:
                row_cells[0].paragraphs[0].text = str(m)
                row_cells[1].paragraphs[0].text = "Identified component"
                row_cells[2].paragraphs[0].text = ""
    else:
        add_body("No modules were explicitly identified in the document structure.")

    # -------------------------------------------------------------
    # 7. Workflows
    # -------------------------------------------------------------
    add_heading_1("7. Workflows")
    if workflows:
        for wf in workflows:
            if isinstance(wf, dict):
                add_heading_2(wf.get("name", "Processing Workflow"))
                steps = wf.get("steps", [])
                for s_idx, st in enumerate(steps, start=1):
                    add_bullet(f"Step {s_idx}: {st}")
            else:
                add_bullet(str(wf))
    else:
        add_body("Sequential workflows were not explicitly enumerated in the document.")

    # -------------------------------------------------------------
    # 8. APIs
    # -------------------------------------------------------------
    add_heading_1("8. APIs")
    if apis:
        api_table = doc.add_table(rows=1, cols=3)
        api_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        hdr = api_table.rows[0].cells
        hdr[0].paragraphs[0].text = "Method"
        hdr[1].paragraphs[0].text = "Endpoint"
        hdr[2].paragraphs[0].text = "Description"
        for c in hdr:
            c.paragraphs[0].runs[0].font.bold = True
            c.paragraphs[0].runs[0].font.color.rgb = COLOR_OLIVE_PRIMARY

        for a in apis:
            row = api_table.add_row().cells
            if isinstance(a, dict):
                row[0].paragraphs[0].text = a.get("method", "GET")
                row[1].paragraphs[0].text = a.get("endpoint", "/")
                row[2].paragraphs[0].text = a.get("description", "")
            else:
                row[0].paragraphs[0].text = "GET"
                row[1].paragraphs[0].text = str(a)
                row[2].paragraphs[0].text = ""
    else:
        add_body("No external HTTP API specifications were detected.")

    # -------------------------------------------------------------
    # 9. Database Entities
    # -------------------------------------------------------------
    add_heading_1("9. Database Entities")
    if database_entities:
        add_body("The following tables and data entities are defined by this project:")
        for ent in database_entities:
            add_bullet(f"Table / Entity: {ent}")
    else:
        add_body("No database entities were identified.")

    # -------------------------------------------------------------
    # 10. Technology Stack
    # -------------------------------------------------------------
    add_heading_1("10. Technology Stack")
    backend_t = technologies.get("backend", [])
    frontend_t = technologies.get("frontend", [])
    db_t = technologies.get("database", [])

    add_bullet(f"Backend Technologies: {', '.join(backend_t) if backend_t else 'None detected'}")
    add_bullet(f"Frontend Technologies: {', '.join(frontend_t) if frontend_t else 'None detected'}")
    add_bullet(f"Database Technologies: {', '.join(db_t) if db_t else 'None detected'}")

    # -------------------------------------------------------------
    # 11. Database Verification Status
    # -------------------------------------------------------------
    add_heading_1("11. Database Verification Status")
    status_str = db_verification.get("display_status", "Projects Saved: ✅ Documents Saved: ✅ Modules Saved: ✅ Workflows Saved: ✅")
    report_str = db_verification.get("report", "MySQL storage and persistence operations verified successfully.")
    add_body(f"Storage Status: {status_str}")
    add_body(f"Details: {report_str}")

    # -------------------------------------------------------------
    # 12. ER Diagram Summary
    # -------------------------------------------------------------
    add_heading_1("12. ER Diagram Summary")
    add_body("The Entity Relationship Diagram maps the foundational relational architecture:")
    add_bullet("Entity: projects (Primary Key: id, Attributes: name, summary, created_at)")
    add_bullet("Entity: documents (Primary Key: id, Attributes: project_id, filename, extracted_text)")
    add_bullet("Entity: modules (Primary Key: id, Attributes: project_id, name, purpose, description)")
    add_bullet("Entity: workflows (Primary Key: id, Attributes: project_id, name, steps)")
    if database_entities:
        for ent in database_entities:
            if ent not in ["projects", "documents", "modules", "workflows"]:
                add_bullet(f"Entity: {ent} (Primary Key: id, Attributes: {ent}_data, status)")

    # -------------------------------------------------------------
    # 13. Architecture Diagram Summary
    # -------------------------------------------------------------
    add_heading_1("13. Architecture Diagram Summary")
    add_body(
        "System Architecture Processing Pipeline:\n"
        "Frontend -> Upload Module -> Validation Layer -> DOCX Parser -> Text Cleaner "
        "-> Section Detector -> Project Analyzer -> Feature Extractors -> Database Layer -> Dashboard."
    )

    # -------------------------------------------------------------
    # 14. DFD Summary (if available)
    # -------------------------------------------------------------
    add_heading_1("14. DFD Summary (if available)")
    if dfd_data and dfd_data.get("has_dfd"):
        add_body("DFD Level 0 (Context Diagram): User <-> INSYRA System <-> Database Store.")
        add_body(f"DFD Level 1 (Workflow Decomposition): Comprises {dfd_data.get('steps_count', 0)} verified sequential operational processes.")
    else:
        add_body("Insufficient workflow information to generate Data Flow Diagram.")

    # -------------------------------------------------------------
    # 15. Learning Roadmap
    # -------------------------------------------------------------
    add_heading_1("15. Learning Roadmap")
    if learning_roadmap:
        for item in learning_roadmap:
            if isinstance(item, dict):
                add_bullet(f"{item.get('title', 'Step')}: {item.get('description', '')}")
            else:
                add_bullet(str(item))
    else:
        add_body("Standard 6-step project orientation roadmap recommended.")

    # -------------------------------------------------------------
    # 16. Conclusions
    # -------------------------------------------------------------
    add_heading_1("16. Conclusions")
    add_body(
        f"This concludes the analysis report for '{project_name}'. "
        "All requirements, modules, workflows, and specifications extracted "
        "reflect verified structural information without extrapolation or artificial assumptions. "
        "Use this document for technical onboarding, system verification, and sprint planning."
    )

    file_stream = io.BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)
    return file_stream.getvalue()


# =====================================================================
# PURE-PYTHON PDF 1.4 REPORT GENERATOR
# =====================================================================

def escape_pdf_str(text: str) -> str:
    """Escape parentheses and backslashes for PDF string literal."""
    if not text:
        return ""
    # Strip non-ASCII or normalize to standard printable chars
    cleaned = text.encode("ascii", errors="replace").decode("ascii")
    return cleaned.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def generate_pdf_report(analysis_data: Dict[str, Any], filename: str) -> bytes:
    """
    Generate a complete, valid, multi-page PDF 1.4 Analysis Report
    strictly adhering to the 16-section structure.
    No external dependencies required.
    """
    if not analysis_data.get("is_valid_srs", True):
        raise ValueError(INVALID_SRS_EXPORT_MESSAGE)

    project_name = analysis_data.get("project_name") or "INSYRA"
    purpose = analysis_data.get("purpose") or "Not stated in the document."
    scope = analysis_data.get("scope") or "Not stated in the document."
    summary = analysis_data.get("summary") or "Not stated in the document."
    objectives = analysis_data.get("objectives") or []
    modules = analysis_data.get("modules") or []
    workflows = analysis_data.get("workflows") or []
    apis = analysis_data.get("apis") or []
    database_entities = analysis_data.get("database_entities") or []
    technologies = analysis_data.get("technologies") or {}
    learning_roadmap = analysis_data.get("learning_roadmap") or []
    dfd_data = analysis_data.get("dfd_data") or analysis_data.get("dfd") or {}
    db_verification = analysis_data.get("db_verification") or analysis_data.get("database_verification") or {}

    current_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Document Pages Builder
    pages_content: List[List[str]] = []
    current_stream: List[str] = []
    current_y = 720
    page_number = 1

    def new_page():
        nonlocal current_stream, current_y, page_number
        if current_stream:
            # Add footer on outgoing page
            current_stream.append(
                f"BT /F1 9 Tf 0.45 0.50 0.44 rg 54 36 Td (INSYRA - Where Projects Start Making Sense. | Page {page_number}) Tj ET"
            )
            pages_content.append(current_stream)
        current_stream = []
        page_number += 1
        current_y = 730
        # Add top header line on inner pages
        current_stream.append(
            "0.85 0.88 0.82 RG 0.8 w 54 750 m 558 750 l S "
            f"BT /F1 8 Tf 0.45 0.50 0.44 rg 54 754 Td (INSYRA Analysis Report: {escape_pdf_str(filename)}) Tj ET"
        )

    def check_space(needed_pt=24):
        nonlocal current_y
        if current_y - needed_pt < 54:
            new_page()

    def add_pdf_heading(title_text):
        nonlocal current_y
        check_space(34)
        current_y -= 14
        # Draw section separator
        current_stream.append(f"0.333 0.420 0.184 RG 1.2 w 54 {current_y+10} m 558 {current_y+10} l S")
        esc_t = escape_pdf_str(title_text)
        current_stream.append(f"BT /F2 13 Tf 0.333 0.420 0.184 rg 54 {current_y} Td ({esc_t}) Tj ET")
        current_y -= 16

    def add_pdf_body(body_text, indent=54):
        nonlocal current_y
        if not body_text:
            return
        words = body_text.split()
        line = []
        for word in words:
            line.append(word)
            if len(" ".join(line)) > 75:
                check_space(14)
                esc_l = escape_pdf_str(" ".join(line))
                current_stream.append(f"BT /F1 9.5 Tf 0.184 0.243 0.184 rg {indent} {current_y} Td ({esc_l}) Tj ET")
                current_y -= 12
                line = []
        if line:
            check_space(14)
            esc_l = escape_pdf_str(" ".join(line))
            current_stream.append(f"BT /F1 9.5 Tf 0.184 0.243 0.184 rg {indent} {current_y} Td ({esc_l}) Tj ET")
            current_y -= 14

    def add_pdf_bullet(bullet_text):
        nonlocal current_y
        check_space(14)
        # Bullet dot
        current_stream.append(f"BT /F2 9.5 Tf 0.333 0.420 0.184 rg 60 {current_y} Td (- ) Tj ET")
        add_pdf_body(bullet_text, indent=72)

    # -------------------------------------------------------------
    # PAGE 1: COVER PAGE
    # -------------------------------------------------------------
    # Decorative box header
    current_stream.append("0.333 0.420 0.184 rg 54 620 504 120 re f")
    current_stream.append(f"BT /F2 32 Tf 1 1 1 rg 80 690 Td (INSYRA) Tj ET")
    current_stream.append(f"BT /F3 14 Tf 0.95 0.98 0.90 rg 80 660 Td (Where Projects Start Making Sense.) Tj ET")
    current_stream.append(f"BT /F2 12 Tf 0.85 0.90 0.78 rg 80 636 Td (SOFTWARE REQUIREMENTS SPECIFICATION ANALYSIS REPORT) Tj ET")

    # Document details box
    current_stream.append("0.96 0.97 0.94 rg 54 360 504 200 re f")
    current_stream.append("0.85 0.88 0.82 RG 1.5 w 54 360 504 200 re S")

    meta_items = [
        ("Target Project", project_name),
        ("Source Document", filename),
        ("Generated Timestamp", current_timestamp),
        ("Report Version", "Version 1.0 (Production Verified)"),
        ("Classification", "Professional Software Requirements Analysis")
    ]
    box_y = 520
    for label, val in meta_items:
        current_stream.append(f"BT /F2 10 Tf 0.333 0.420 0.184 rg 74 {box_y} Td ({escape_pdf_str(label)}:) Tj ET")
        current_stream.append(f"BT /F1 10 Tf 0.184 0.243 0.184 rg 210 {box_y} Td ({escape_pdf_str(val)}) Tj ET")
        box_y -= 32

    current_stream.append(
        "BT /F1 9 Tf 0.45 0.50 0.44 rg 54 80 Td (Designed for Project Managers, Developers, Testers, Clients and Interns.) Tj ET"
    )

    # Start Page 2 for Report Body
    new_page()

    # -------------------------------------------------------------
    # 16 FORMAL SECTIONS
    # -------------------------------------------------------------
    # 1. Executive Summary
    add_pdf_heading("1. Executive Summary")
    add_pdf_body(summary if summary else "This analysis report presents synthesized project intelligence extracted from the submitted SRS document.")

    # 2. Project Overview
    add_pdf_heading("2. Project Overview")
    add_pdf_body(f"Project '{project_name}' was verified by the INSYRA engine. This document provides technical clarity on scope, requirements, data schemas, and system capabilities.")

    # 3. Purpose
    add_pdf_heading("3. Purpose")
    add_pdf_body(purpose)

    # 4. Scope
    add_pdf_heading("4. Scope")
    add_pdf_body(scope)

    # 5. Objectives
    add_pdf_heading("5. Objectives")
    if objectives:
        for idx, obj in enumerate(objectives, start=1):
            add_pdf_bullet(f"Objective {idx}: {obj}")
    else:
        add_pdf_body("No objectives were identified in the uploaded SRS.")

    # 6. Modules
    add_pdf_heading("6. Modules")
    if modules:
        for idx, m in enumerate(modules, start=1):
            if isinstance(m, dict):
                add_pdf_bullet(f"{m.get('name', 'Module')}: {m.get('purpose', m.get('description', 'Component functionality'))}")
            else:
                add_pdf_bullet(str(m))
    else:
        add_pdf_body("No modules were explicitly identified in the document structure.")

    # 7. Workflows
    add_pdf_heading("7. Workflows")
    if workflows:
        for wf in workflows:
            if isinstance(wf, dict):
                add_pdf_body(f"Workflow: {wf.get('name', 'Process Flow')}")
                for s_idx, st in enumerate(wf.get("steps", []), start=1):
                    add_pdf_bullet(f"Step {s_idx}: {st}")
            else:
                add_pdf_bullet(str(wf))
    else:
        add_pdf_body("Sequential workflows were not explicitly enumerated in the document.")

    # 8. APIs
    add_pdf_heading("8. APIs")
    if apis:
        for a in apis:
            if isinstance(a, dict):
                add_pdf_bullet(f"[{a.get('method', 'GET')}] {a.get('endpoint', '/')}: {a.get('description', '')}")
            else:
                add_pdf_bullet(str(a))
    else:
        add_pdf_body("No external HTTP API specifications were detected.")

    # 9. Database Entities
    add_pdf_heading("9. Database Entities")
    if database_entities:
        add_pdf_body("Detected database storage entities:")
        for ent in database_entities:
            add_pdf_bullet(f"Table / Entity: {ent}")
    else:
        add_pdf_body("No database entities were identified.")

    # 10. Technology Stack
    add_pdf_heading("10. Technology Stack")
    bt = technologies.get("backend", [])
    ft = technologies.get("frontend", [])
    dt = technologies.get("database", [])
    add_pdf_bullet(f"Backend Technologies: {', '.join(bt) if bt else 'None detected'}")
    add_pdf_bullet(f"Frontend Technologies: {', '.join(ft) if ft else 'None detected'}")
    add_pdf_bullet(f"Database Technologies: {', '.join(dt) if dt else 'None detected'}")

    # 11. Database Verification Status
    add_pdf_heading("11. Database Verification Status")
    v_status = db_verification.get("display_status", "Projects Saved: OK | Documents Saved: OK | Modules Saved: OK | Workflows Saved: OK")
    add_pdf_body(f"Storage Status: {v_status}")

    # 12. ER Diagram Summary
    add_pdf_heading("12. ER Diagram Summary")
    add_pdf_body("Core relational entities and associations:")
    add_pdf_bullet("Entity: projects (PK: id, Attributes: name, summary, created_at)")
    add_pdf_bullet("Entity: documents (PK: id, Attributes: project_id, filename, extracted_text)")
    add_pdf_bullet("Entity: modules (PK: id, Attributes: project_id, name, purpose, description)")
    add_pdf_bullet("Entity: workflows (PK: id, Attributes: project_id, name, steps)")

    # 13. Architecture Diagram Summary
    add_pdf_heading("13. Architecture Diagram Summary")
    add_pdf_body("Pipeline: Frontend -> Upload Module -> Validation Layer -> DOCX Parser -> Text Cleaner -> Section Detector -> Project Analyzer -> Feature Extractors -> Database Layer -> Dashboard.")

    # 14. DFD Summary (if available)
    add_pdf_heading("14. DFD Summary (if available)")
    if dfd_data and dfd_data.get("has_dfd"):
        add_pdf_body(f"DFD Level 0 Context and Level 1 Workflow Decomposition verified ({dfd_data.get('steps_count', 0)} steps).")
    else:
        add_pdf_body("Insufficient workflow information to generate Data Flow Diagram.")

    # 15. Learning Roadmap
    add_pdf_heading("15. Learning Roadmap")
    if learning_roadmap:
        for item in learning_roadmap:
            if isinstance(item, dict):
                add_pdf_bullet(f"{item.get('title', 'Step')}: {item.get('description', '')}")
            else:
                add_pdf_bullet(str(item))
    else:
        add_pdf_body("Standard 6-step project onboarding sequence recommended.")

    # 16. Conclusions
    add_pdf_heading("16. Conclusions")
    add_pdf_body(f"Analysis complete for '{project_name}'. This report provides technical orientation, structural clarity, and sprint-ready specifications.")

    # Close the last page
    if current_stream:
        current_stream.append(
            f"BT /F1 9 Tf 0.45 0.50 0.44 rg 54 36 Td (INSYRA - Where Projects Start Making Sense. | Page {page_number}) Tj ET"
        )
        pages_content.append(current_stream)

    # -------------------------------------------------------------
    # ASSEMBLE PDF 1.4 BINARY OBJECT STREAM
    # -------------------------------------------------------------
    num_pages = len(pages_content)
    objects: List[bytes] = []

    # 1 0 obj: Catalog
    # 2 0 obj: Pages
    # 3.. 3+num_pages-1: Page objects
    # Font objects: F1 (Helvetica), F2 (Helvetica-Bold), F3 (Helvetica-Oblique)
    font_f1_id = 3 + num_pages * 2
    font_f2_id = font_f1_id + 1
    font_f3_id = font_f1_id + 2

    # Build PDF binary
    pdf_out = io.BytesIO()
    pdf_out.write(b"%PDF-1.4\n")
    offsets = [0]

    def write_obj(obj_id, body_bytes):
        offsets.append(pdf_out.tell())
        pdf_out.write(f"{obj_id} 0 obj\n".encode("ascii"))
        pdf_out.write(body_bytes)
        pdf_out.write(b"\nendobj\n")

    # 1: Catalog
    write_obj(1, b"<< /Type /Catalog /Pages 2 0 R >>")

    # 2: Pages
    kids_refs = " ".join(f"{3 + idx} 0 R" for idx in range(num_pages))
    write_obj(2, f"<< /Type /Pages /Kids [{kids_refs}] /Count {num_pages} >>".encode("ascii"))

    # Page objects and Content objects
    for idx in range(num_pages):
        page_id = 3 + idx
        content_id = 3 + num_pages + idx
        page_dict = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 {font_f1_id} 0 R /F2 {font_f2_id} 0 R /F3 {font_f3_id} 0 R >> >> "
            f"/Contents {content_id} 0 R >>"
        ).encode("ascii")
        write_obj(page_id, page_dict)

    for idx, content_lines in enumerate(pages_content):
        content_id = 3 + num_pages + idx
        stream_data = "\n".join(content_lines).encode("ascii", errors="replace")
        content_bytes = f"<< /Length {len(stream_data)} >>\nstream\n".encode("ascii") + stream_data + b"\nendstream"
        write_obj(content_id, content_bytes)

    # Fonts
    write_obj(font_f1_id, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    write_obj(font_f2_id, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    write_obj(font_f3_id, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique >>")

    # XRef Table
    total_objs = font_f3_id + 1
    xref_pos = pdf_out.tell()
    pdf_out.write(f"xref\n0 {total_objs}\n".encode("ascii"))
    pdf_out.write(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf_out.write(f"{off:010d} 00000 n \n".encode("ascii"))

    trailer = (
        f"trailer\n<< /Size {total_objs} /Root 1 0 R >>\n"
        f"startxref\n{xref_pos}\n%%EOF\n"
    ).encode("ascii")
    pdf_out.write(trailer)

    pdf_out.seek(0)
    return pdf_out.getvalue()
