"""Runbook search tool — searches mock runbook documents."""
from pathlib import Path

MOCK_DIR = Path(__file__).parent.parent / "mock_data" / "runbooks"

RUNBOOK_SEARCH_SCHEMA = {
    "type": "function",
    "function": {
        "name": "search_runbooks",
        "description": "Search internal runbooks for incident resolution procedures. Returns relevant runbook sections matching the query. Use this to find known fixes, diagnostic steps, and escalation procedures.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query describing the issue (e.g., 'connection pool exhaustion', 'high cpu', 'payment timeout')"
                }
            },
            "required": ["query"],
            "additionalProperties": False
        },
        "strict": True
    }
}


def search_runbooks(query: str) -> dict:
    """Search runbook files for matching content."""
    results = []
    query_terms = query.lower().split()

    if not MOCK_DIR.exists():
        return {"results": [], "total_matches": 0}

    for runbook_file in MOCK_DIR.glob("*.md"):
        content = runbook_file.read_text()
        content_lower = content.lower()

        # Score based on how many query terms match
        score = sum(1 for term in query_terms if term in content_lower)

        if score > 0:
            results.append({
                "runbook": runbook_file.stem.replace("_", " ").title(),
                "filename": runbook_file.name,
                "relevance_score": score / len(query_terms),
                "content": content
            })

    # Sort by relevance
    results.sort(key=lambda x: x["relevance_score"], reverse=True)

    return {
        "results": results,
        "total_matches": len(results),
        "query": query
    }
