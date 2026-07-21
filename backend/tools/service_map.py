"""Service map tool — queries service dependency graph."""
import json
from pathlib import Path

MOCK_DIR = Path(__file__).parent.parent / "mock_data"

SERVICE_MAP_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_service_map",
        "description": "Get the service dependency map showing how services are connected. Returns service status, dependencies (upstream/downstream), and health information. Use this to trace cascading failures.",
        "parameters": {
            "type": "object",
            "properties": {
                "service_name": {
                    "type": "string",
                    "description": "Optional: specific service to look up. If not provided, returns the full service map."
                }
            },
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    }
}


def get_service_map(service_name: str = None) -> dict:
    """Get service dependency information."""
    services_file = MOCK_DIR / "services.json"
    data = json.loads(services_file.read_text())
    services = data["services"]

    if service_name:
        # Find the specific service
        target = None
        for svc in services:
            if svc["name"] == service_name:
                target = svc
                break

        if not target:
            return {"error": f"Service not found: {service_name}"}

        # Find services that depend on this one (upstream dependents)
        dependents = []
        for svc in services:
            if service_name in svc.get("dependencies", []):
                dependents.append(svc["name"])

        return {
            "service": target,
            "upstream_dependents": dependents,
            "downstream_dependencies": target.get("dependencies", []),
            "status": target["status"]
        }

    # Return full map
    return {
        "services": services,
        "total_services": len(services),
        "critical_services": [s["name"] for s in services if s["status"] == "critical"],
        "degraded_services": [s["name"] for s in services if s["status"] == "degraded"],
        "healthy_services": [s["name"] for s in services if s["status"] == "healthy"]
    }
