"""Health check tool — checks service health status."""
import json
import random
from pathlib import Path

MOCK_DIR = Path(__file__).parent.parent / "mock_data"

HEALTH_CHECK_SCHEMA = {
    "type": "function",
    "function": {
        "name": "check_health",
        "description": "Check the health status of services. Returns current status, response time, and error rate for each service. Use this for initial triage to understand which services are affected.",
        "parameters": {
            "type": "object",
            "properties": {
                "service_name": {
                    "type": "string",
                    "description": "Service to check (e.g., 'payment-service'). Use 'all' to check all services."
                }
            },
            "required": ["service_name"],
            "additionalProperties": False
        },
        "strict": True
    }
}

# Simulated health data based on status
HEALTH_PROFILES = {
    "healthy": {"response_time_ms": (10, 50), "error_rate": (0.0, 0.5), "status_code": 200},
    "degraded": {"response_time_ms": (500, 2000), "error_rate": (5.0, 25.0), "status_code": 200},
    "critical": {"response_time_ms": (5000, 15000), "error_rate": (50.0, 99.0), "status_code": 503},
}


def check_health(service_name: str = "all") -> dict:
    """Check health of services."""
    services_file = MOCK_DIR / "services.json"
    data = json.loads(services_file.read_text())
    services = data["services"]

    def get_health(svc):
        profile = HEALTH_PROFILES.get(svc["status"], HEALTH_PROFILES["healthy"])
        rt_range = profile["response_time_ms"]
        er_range = profile["error_rate"]
        return {
            "name": svc["name"],
            "status": svc["status"],
            "response_time_ms": random.randint(rt_range[0], rt_range[1]),
            "error_rate_percent": round(random.uniform(er_range[0], er_range[1]), 1),
            "status_code": profile["status_code"],
            "port": svc["port"],
            "health_endpoint": svc["health_endpoint"]
        }

    if service_name == "all":
        results = [get_health(svc) for svc in services]
        return {
            "services": results,
            "summary": {
                "total": len(results),
                "healthy": sum(1 for r in results if r["status"] == "healthy"),
                "degraded": sum(1 for r in results if r["status"] == "degraded"),
                "critical": sum(1 for r in results if r["status"] == "critical")
            }
        }

    for svc in services:
        if svc["name"] == service_name:
            return get_health(svc)

    return {"error": f"Service not found: {service_name}"}


def get_live_host_metrics() -> dict:
    """Return current CPU and memory utilization from the host machine."""
    try:
        import psutil

        return {
            "source": "live_host",
            "available": True,
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "memory_percent": psutil.virtual_memory().percent,
        }
    except Exception as exc:
        return {
            "source": "live_host",
            "available": False,
            "error": str(exc),
        }
