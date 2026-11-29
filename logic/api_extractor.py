import re
from typing import List, Dict, Any, Optional

HTTP_METHODS = {"GET", "POST", "PUT", "DELETE", "PATCH"}


def clean_endpoint(raw_ep: str) -> str:
    """Normalize and clean an extracted endpoint path."""
    ep = raw_ep.strip()
    while ep and ep[-1] in ".,;:!?)":
        ep = ep[:-1]
    return ep


def extract_apis(paragraphs: List[str], tables: Optional[List[List[List[str]]]] = None) -> List[Dict[str, str]]:
    """
    Priority 6: Audit and improve API extraction.
    Supports HTTP methods: GET, POST, PUT, DELETE, PATCH.
    Accurately detects:
    - Standard endpoints (e.g. /upload, /health, /analysis)
    - Dynamic parameterized endpoints (e.g. /user/{id}, /project/{id}/details)
    - Nested paths (e.g. /project/create, /api/v1/items)
    - Descriptions associated with endpoints.
    Ensures no API endpoints are missed and no random non-endpoints are created.
    """
    apis: List[Dict[str, str]] = []
    seen = set()

    # Pattern matches HTTP Method + Endpoint
    method_endpoint_pattern = re.compile(
        r"\b(GET|POST|PUT|DELETE|PATCH)\b\s+([/][a-zA-Z0-9_\-\/{}:]+)",
        re.IGNORECASE
    )

    # Standalone pattern for endpoints mentioned in API context
    standalone_endpoint_pattern = re.compile(
        r"(?<![a-zA-Z0-9_])(/(?:api/|v\d+/|[a-zA-Z0-9_\-]+/)[a-zA-Z0-9_\-\/{}:]+|/(?:upload|health|analysis|search|dashboard|login|logout|projects?|users?|items?)(?:/[a-zA-Z0-9_\-\/{}:]+)?)"
    )

    # 1. Scan paragraphs
    for p in paragraphs:
        text = p.strip()
        if not text:
            continue

        # A. Check for explicit HTTP method + endpoint pattern
        for match in method_endpoint_pattern.finditer(text):
            method = match.group(1).upper()
            raw_ep = match.group(2)
            endpoint = clean_endpoint(raw_ep)

            # Extract sentence description after the endpoint
            rest_of_text = text[match.end():].strip()
            desc = re.sub(r"^[:\-–—\s]+", "", rest_of_text).split(".")[0].strip()

            if endpoint.startswith("/") and len(endpoint) > 1:
                key = (method, endpoint)
                if key not in seen:
                    seen.add(key)
                    apis.append({
                        "endpoint": endpoint,
                        "method": method,
                        "description": desc or f"{method} request for {endpoint}"
                    })

        # B. Check standalone endpoints mentioned in API context
        text_lower = text.lower()
        if any(term in text_lower for term in ["api", "endpoint", "route", "service", "rest", "interface"]):
            for ep_match in standalone_endpoint_pattern.finditer(text):
                endpoint = clean_endpoint(ep_match.group(1))
                if endpoint.startswith("/") and len(endpoint) > 1 and not endpoint.endswith("/"):
                    # Check if an HTTP method appears in the sentence
                    found_method = "GET"
                    for m in HTTP_METHODS:
                        if re.search(r"\b" + m + r"\b", text, re.IGNORECASE):
                            found_method = m
                            break

                    key = (found_method, endpoint)
                    if key not in seen:
                        seen.add(key)
                        apis.append({
                            "endpoint": endpoint,
                            "method": found_method,
                            "description": text
                        })

    # 2. Scan tables (SRS API tables with Endpoint, Method, Purpose columns)
    if tables:
        for table in tables:
            if not table or len(table) < 2:
                continue

            header = [c.lower() for c in table[0]]
            ep_col = -1
            method_col = -1
            desc_col = -1

            for col_idx, col_name in enumerate(header):
                if any(k in col_name for k in ["endpoint", "route", "url", "path", "api"]):
                    ep_col = col_idx
                elif any(k in col_name for k in ["method", "type", "http", "verb"]):
                    method_col = col_idx
                elif any(k in col_name for k in ["purpose", "description", "action", "details"]):
                    desc_col = col_idx

            if ep_col != -1:
                for row in table[1:]:
                    if len(row) > ep_col:
                        raw_ep = row[ep_col].strip()
                        endpoint = clean_endpoint(raw_ep)

                        if endpoint.startswith("/") and len(endpoint) > 1:
                            method = "GET"
                            if method_col != -1 and len(row) > method_col:
                                m_cand = row[method_col].strip().upper()
                                if m_cand in HTTP_METHODS:
                                    method = m_cand
                            desc = row[desc_col].strip() if (desc_col != -1 and len(row) > desc_col) else ""

                            key = (method, endpoint)
                            if key not in seen:
                                seen.add(key)
                                apis.append({
                                    "endpoint": endpoint,
                                    "method": method,
                                    "description": desc or f"{method} request for {endpoint}"
                                })

    return apis
