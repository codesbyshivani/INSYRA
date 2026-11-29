from typing import List


def build_summary(project_name: str, purpose: str, scope: str, objectives: List[str]) -> str:
    """
    Construct a clean 'Project in a Nutshell' summary paragraph strictly
    from identified SRS information without inventing facts.
    """
    components = []

    if project_name:
        components.append(f"{project_name} is a software project defined by this requirements specification.")

    if purpose:
        # Avoid duplicate sentences if purpose already contains the project name
        if project_name and purpose.startswith(project_name):
            components.append(purpose)
        else:
            components.append(f"Its primary purpose is: {purpose}")

    if scope:
        components.append(f"Scope: {scope}")

    if objectives:
        obj_text = "; ".join(objectives[:3])  # Top objectives
        components.append(f"Key objectives include: {obj_text}.")

    if not components:
        return "No summary information could be synthesized from the document."

    return " ".join(components)
