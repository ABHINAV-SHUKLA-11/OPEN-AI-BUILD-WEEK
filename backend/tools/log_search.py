"""Log search tool — searches mock application logs."""
import json
from pathlib import Path

MOCK_DIR = Path(__file__).parent.parent / "mock_data" / "logs"

LOG_SEARCH_SCHEMA = {
    "type": "function",
    "function": {
        "name": "search_logs",
        "description": "Search application logs for a specific service. Returns matching log entries filtered by severity and keyword. Use this to investigate errors, warnings, and trace issues in service logs.",
        "parameters": {
            "type": "object",
            "properties": {
                "service_name": {
                    "type": "string",
                    "description": "Name of the service to search logs for (e.g., 'payment-service', 'api-gateway', 'database-service')"
                },
                "severity": {
                    "type": "string",
                    "enum": ["ERROR", "WARN", "INFO", "ALL"],
                    "description": "Filter logs by severity level. Use 'ALL' to see all levels."
                },
                "keyword": {
                    "type": "string",
                    "description": "Optional keyword to filter logs (e.g., 'ConnectionPool', 'timeout', 'failed')"
                }
            },
            "required": ["service_name"],
            "additionalProperties": False
        },
        "strict": True
    }
}


def search_logs(service_name: str, severity: str = "ALL", keyword: str = None) -> dict:
    """Search mock logs for a given service."""
    # Convert service name to filename format
    filename = service_name.replace("-", "_") + ".log"
    log_file = MOCK_DIR / filename

    if not log_file.exists():
        return {
            "service": service_name,
            "error": f"No logs found for service: {service_name}",
            "entries": [],
            "total_count": 0
        }

    lines = log_file.read_text().strip().split("\n")
    entries = []

    for line in lines:
        # Filter by severity
        if severity != "ALL" and severity not in line:
            continue
        # Filter by keyword
        if keyword and keyword.lower() not in line.lower():
            continue
        entries.append(line)

    return {
        "service": service_name,
        "entries": entries,
        "total_count": len(entries),
        "log_file": filename
    }
