"""Metric query tool — queries mock metrics data."""
import json
from pathlib import Path

MOCK_DIR = Path(__file__).parent.parent / "mock_data" / "metrics"

METRIC_QUERY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "query_metrics",
        "description": "Query system metrics for services. Returns time-series data for CPU, memory, or request latency with anomaly detection flags. Use this to identify performance spikes and correlate with incidents.",
        "parameters": {
            "type": "object",
            "properties": {
                "metric_name": {
                    "type": "string",
                    "enum": ["cpu_metrics", "memory_metrics", "request_latency"],
                    "description": "The metric to query: cpu_metrics, memory_metrics, or request_latency"
                },
                "service_name": {
                    "type": "string",
                    "description": "Optional: filter for a specific service (e.g., 'payment-service'). If not provided, returns data for all services."
                }
            },
            "required": ["metric_name"],
            "additionalProperties": False
        },
        "strict": True
    }
}


def query_metrics(metric_name: str, service_name: str = None) -> dict:
    """Query mock metrics data."""
    metric_file = MOCK_DIR / f"{metric_name}.json"

    if not metric_file.exists():
        return {
            "error": f"Metric not found: {metric_name}",
            "data": {}
        }

    data = json.loads(metric_file.read_text())

    if service_name and service_name in data.get("data", {}):
        series = data["data"][service_name]
        # Detect anomalies (values > 2x the average of first 6 data points)
        if len(series) >= 6:
            baseline_avg = sum(p["value"] for p in series[:6]) / 6
            for point in series:
                point["anomaly"] = point["value"] > baseline_avg * 2
        return {
            "metric": data["metric"],
            "unit": data["unit"],
            "service": service_name,
            "data": series,
            "baseline_average": baseline_avg if len(series) >= 6 else None
        }

    # Return all services
    result = {
        "metric": data["metric"],
        "unit": data["unit"],
        "services": {}
    }
    for svc, series in data.get("data", {}).items():
        if len(series) >= 6:
            baseline_avg = sum(p["value"] for p in series[:6]) / 6
            for point in series:
                point["anomaly"] = point["value"] > baseline_avg * 2
        result["services"][svc] = series
    return result
