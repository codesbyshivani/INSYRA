import re
from typing import List, Dict, Any


def extract_workflows(paragraphs: List[str]) -> List[Dict[str, Any]]:
    """
    Detect workflow and process sections and extract ordered steps.
    Preserves detected order.
    Returns list of {"name": str, "steps": List[str]}
    """
    workflows: List[Dict[str, Any]] = []

    # Section triggers for workflows: e.g. "Processing Workflow", "2. Workflow", "Process Pipeline"
    workflow_heading_pattern = re.compile(
        r"^(?:\d+(?:\.\d+)*\s*[:.)\-–]?\s*)?.*?\b(?:workflow|process|pipeline|flow|lifecycle)\b.*$",
        re.IGNORECASE
    )

    # Step patterns:
    # Explicit step prefix: "Step 1: Ingest", "- Step 1: Validate"
    explicit_step_pattern = re.compile(
        r"^(?:[-*•]?\s*step\s*\d+[:\-.]?)\s*(.+)$",
        re.IGNORECASE
    )
    # Numbered step: "1. Upload", "2) Validate" (only accepted inside active workflow section)
    numbered_step_pattern = re.compile(
        r"^(?:\d+[\.)])\s*(.+)$"
    )

    current_workflow_name = ""
    current_steps: List[str] = []
    in_workflow_context = False

    def flush_workflow():
        nonlocal current_workflow_name, current_steps, in_workflow_context
        if current_steps:
            name = current_workflow_name or "Standard Process Workflow"
            workflows.append({
                "name": name,
                "steps": list(current_steps)
            })
            current_workflow_name = ""
            current_steps = []
        in_workflow_context = False

    i = 0
    while i < len(paragraphs):
        p = paragraphs[i].strip()
        if not p:
            i += 1
            continue

        # If we encounter a top-level section header or blank transition, flush
        if in_workflow_context:
            norm_p = p.lower()
            if any(sec in norm_p for sec in ["api", "database", "testing", "requirements", "architecture", "scope"]):
                flush_workflow()

        # Check if line indicates a workflow heading
        if workflow_heading_pattern.match(p):
            flush_workflow()
            current_workflow_name = p
            in_workflow_context = True
            i += 1
            continue

        # Explicit step ("Step 1: ...") works anywhere
        m_explicit = explicit_step_pattern.match(p)
        if m_explicit:
            step_text = m_explicit.group(1).strip()
            if step_text:
                current_steps.append(step_text)
            i += 1
            continue

        # Numbered step ("1. ...") only accepted if we are in a workflow context
        if in_workflow_context:
            m_numbered = numbered_step_pattern.match(p)
            if m_numbered:
                step_text = m_numbered.group(1).strip()
                if step_text:
                    current_steps.append(step_text)
                i += 1
                continue

        # Arrow flow: "Upload -> Validate -> Extract"
        if "->" in p or "→" in p:
            flush_workflow()
            delim = "->" if "->" in p else "→"
            steps = [s.strip() for s in p.split(delim) if s.strip()]
            if len(steps) >= 2:
                workflows.append({
                    "name": "Sequential Flow",
                    "steps": steps
                })
            i += 1
            continue

        # If a non-step line is encountered after capturing steps
        if current_steps and len(current_steps) >= 2 and (len(p.split()) > 15 or in_workflow_context):
            # End of step sequence
            flush_workflow()

        i += 1

    flush_workflow()
    return workflows
