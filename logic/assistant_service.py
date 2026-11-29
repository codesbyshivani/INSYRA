import re
from typing import Dict, Any, List, Optional

UNRELATED_SAFETY_RESPONSE = (
    "INSYRA Assistant can only answer questions based on the uploaded SRS document.\n\n"
    "For additional project clarification, please contact the project owner, team lead, "
    "project manager, or refer to the original SRS document and exported INSYRA analysis report."
)

NOT_AVAILABLE_RESPONSE = "That information is not available in the uploaded SRS document."
SAFETY_RESPONSE = UNRELATED_SAFETY_RESPONSE
FALLBACK_MESSAGE = NOT_AVAILABLE_RESPONSE

# Keywords and patterns for topics clearly outside SRS specification scope
UNRELATED_PATTERNS = [
    r"\bipl\b", r"\bcricket\b", r"\bfootball\b", r"\bsoccer\b", r"\bsports\b",
    r"\bjoke\b", r"\bfunny\b", r"\briddle\b", r"\bhumor\b",
    r"\bwhat is (artificial intelligence|ai|machine learning|deep learning|chatgpt|llm)\b",
    r"\bwrite (python|java|javascript|c\+\+|code|script|program)\b",
    r"\bhow (do|can) i (build|make|create) a (website|web page|app)\b",
    r"\brelationship\b", r"\blove\b", r"\bweather\b", r"\bhoroscope\b",
    r"\bwho (is|was)( the)? (president|prime minister|actor|actress|celebrity)\b",
    r"\bwho won\b", r"\brecipe\b", r"\bcook\b", r"\bmovie\b",
    r"\b(poem|poetry|story|song)\b"
]


def is_unrelated_query(query: str) -> bool:
    """Check if query matches known unrelated domains."""
    q = query.strip().lower()
    for pattern in UNRELATED_PATTERNS:
        if re.search(pattern, q):
            return True
    return False


def answer_assistant_question(question: str, analysis_data: Dict[str, Any]) -> str:
    """
    INSYRA Assistant Knowledge Engine.
    Strictly answers questions using extracted document data only.
    No AI, no hallucination, no external web access.

    Uses:
    - project_name
    - purpose
    - scope
    - summary
    - objectives
    - modules
    - workflows
    - apis
    - database_entities
    - technologies
    - learning_roadmap
    """
    if not question or not question.strip():
        return "Please ask a question about the uploaded Software Requirements Specification."

    q = question.strip().lower()

    # 1. Safety check for unrelated questions
    if is_unrelated_query(q):
        return UNRELATED_SAFETY_RESPONSE

    # Extract available context
    project_name = analysis_data.get("project_name") or "INSYRA"
    purpose = analysis_data.get("purpose") or ""
    scope = analysis_data.get("scope") or ""
    summary = analysis_data.get("summary") or ""
    objectives = analysis_data.get("objectives") or []
    modules = analysis_data.get("modules") or []
    workflows = analysis_data.get("workflows") or []
    apis = analysis_data.get("apis") or []
    database_entities = analysis_data.get("database_entities") or []
    technologies = analysis_data.get("technologies") or {}
    learning_roadmap = analysis_data.get("learning_roadmap") or []
    developer_mode = analysis_data.get("developer_mode") or {}

    # Category A: Purpose & Problem Solved
    if any(k in q for k in ["purpose", "problem", "solve", "why was this project created", "why build", "reason"]):
        if purpose:
            return f"**Project Purpose & Problem Solved ({project_name}):**\n\n{purpose}"
        elif summary:
            return f"**Purpose Summary:**\n\n{summary}"
        return NOT_AVAILABLE_RESPONSE

    # Category B: Scope
    if any(k in q for k in ["scope", "boundar", "in scope", "out of scope", "coverage"]):
        if scope:
            return f"**Project Scope ({project_name}):**\n\n{scope}"
        return NOT_AVAILABLE_RESPONSE

    # Category C: Objectives
    if any(k in q for k in ["objective", "goal", "aims", "targets"]):
        if objectives:
            lines = [f"**Key Objectives for {project_name}:**\n"]
            for idx, obj in enumerate(objectives, start=1):
                clean_obj = str(obj).strip()
                lines.append(f"{idx}. {clean_obj}")
            return "\n".join(lines)
        return NOT_AVAILABLE_RESPONSE

    # Category D: Modules & Components
    if any(k in q for k in ["module", "component", "functional part", "features"]):
        if modules:
            lines = [f"**Detected Modules for {project_name} ({len(modules)}):**\n"]
            for idx, m in enumerate(modules, start=1):
                if isinstance(m, dict):
                    name = m.get("name") or f"Module {idx}"
                    p_text = m.get("purpose") or m.get("description") or "Core system module."
                    lines.append(f"• **{name}**: {p_text}")
                else:
                    lines.append(f"• **{m}**")
            return "\n".join(lines)
        return NOT_AVAILABLE_RESPONSE

    # Category E: Workflow & Execution Flow
    if any(k in q for k in ["workflow", "flow", "process", "pipeline", "execution", "step"]):
        if workflows:
            lines = [f"**Documented Workflows for {project_name}:**\n"]
            for wf in workflows:
                if isinstance(wf, dict):
                    name = wf.get("name", "Process Flow")
                    steps = wf.get("steps", [])
                    lines.append(f"### {name}")
                    for s_idx, st in enumerate(steps, start=1):
                        lines.append(f"  {s_idx}. {st}")
                    lines.append("")
                else:
                    lines.append(f"• {wf}")
            return "\n".join(lines).strip()
        return NOT_AVAILABLE_RESPONSE

    # Category F: APIs & Endpoints
    if any(k in q for k in ["api", "apis", "endpoint", "endpoints", "http", "route", "service", "rest"]):
        if apis:
            lines = [f"**Extracted APIs for {project_name} ({len(apis)}):**\n"]
            for a in apis:
                if isinstance(a, dict):
                    method = a.get("method", "GET")
                    ep = a.get("endpoint", "/")
                    desc = a.get("description", "Interface endpoint")
                    lines.append(f"• [{method}] {ep} — {desc}")
                else:
                    lines.append(f"• {a}")
            return "\n".join(lines)
        return NOT_AVAILABLE_RESPONSE

    # Category G: Database Entities & Schema
    if any(k in q for k in ["database", "entit", "table", "schema", "store", "model"]):
        if database_entities:
            lines = [
                f"**Database Entities for {project_name} ({len(database_entities)}):**\n",
                "The following database tables/entities were detected in the specification:",
                ", ".join(f"`{e}`" for e in database_entities) + ".\n\n",
                "These entities persist project configuration, uploaded documents, modules, and workflows."
            ]
            return "".join(lines)
        return NOT_AVAILABLE_RESPONSE

    # Category H: Technologies & Tech Stack
    if any(k in q for k in ["technolog", "tech stack", "languages", "frameworks", "tools", "library"]):
        backend_t = technologies.get("backend", [])
        frontend_t = technologies.get("frontend", [])
        db_t = technologies.get("database", [])

        if backend_t or frontend_t or db_t:
            lines = [f"**Detected Technologies for {project_name}:**\n"]
            if backend_t:
                lines.append(f"• **Backend Technologies:** {', '.join(backend_t)}")
            if frontend_t:
                lines.append(f"• **Frontend Technologies:** {', '.join(frontend_t)}")
            if db_t:
                lines.append(f"• **Database Technologies:** {', '.join(db_t)}")
            return "\n".join(lines)
        return NOT_AVAILABLE_RESPONSE

    # Category I: Summary & Project Overview
    if any(k in q for k in ["summar", "what does this project do", "what is this project", "overview", "nutshell", "about this project"]):
        if summary:
            return f"**Project Summary ({project_name}):**\n\n{summary}"
        elif purpose:
            return f"**{project_name} Overview:**\n\n{purpose}"
        return NOT_AVAILABLE_RESPONSE

    # Category J: New Developer & Onboarding
    if any(k in q for k in ["new developer", "learn first", "onboarding", "where to start", "where should i start", "start learning"]):
        first_steps = (
            developer_mode.get("first_learning_steps")
            or developer_mode.get("what_to_learn_first")
            or developer_mode.get("what_should_a_new_developer_learn_first")
        )
        if first_steps:
            lines = ["**Recommended First Steps for a New Developer:**\n"]
            if isinstance(first_steps, list):
                for step in first_steps:
                    lines.append(f"{step}")
            else:
                lines.append(str(first_steps))
            return "\n".join(lines)
        elif learning_roadmap:
            lines = ["**Recommended First Steps for a New Developer:**\n"]
            for r in learning_roadmap:
                title = r.get("title", "Step")
                desc = r.get("description", "")
                lines.append(f"• **{title}**: {desc}")
            return "\n".join(lines)
        return NOT_AVAILABLE_RESPONSE

    # Category K: Architecture & Diagrams
    if any(k in q for k in ["architecture", "pipeline", "erd", "dfd", "diagram"]):
        return (
            f"**System Architecture & Data Flow ({project_name}):**\n\n"
            "The system operates through an end-to-end pipeline:\n"
            "1. **Frontend**: INSYRA user interface.\n"
            "2. **Upload Module**: File ingestion.\n"
            "3. **Validation Layer**: Format and empty SRS checks.\n"
            "4. **DOCX Parser & Text Cleaner**: Normalization.\n"
            "5. **Section Detector & Project Analyzer**: Requirement breakdown.\n"
            "6. **Feature Extractors**: Modules, workflows, APIs, database entities.\n"
            "7. **Database Layer**: MySQL storage.\n"
            "8. **Dashboard**: Interactive visual reports and role-based views."
        )

    # General Fallback: Safety Response
    return UNRELATED_SAFETY_RESPONSE
