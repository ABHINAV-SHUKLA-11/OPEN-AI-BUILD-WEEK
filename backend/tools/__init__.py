"""Tools package — exports all tool functions and schemas."""
from .log_search import search_logs, LOG_SEARCH_SCHEMA
from .metric_query import query_metrics, METRIC_QUERY_SCHEMA
from .runbook_search import search_runbooks, RUNBOOK_SEARCH_SCHEMA
from .service_map import get_service_map, SERVICE_MAP_SCHEMA
from .health_check import check_health, HEALTH_CHECK_SCHEMA

# Registry mapping tool names to their functions
TOOL_REGISTRY = {
    "search_logs": search_logs,
    "query_metrics": query_metrics,
    "search_runbooks": search_runbooks,
    "get_service_map": get_service_map,
    "check_health": check_health,
}

# All tool schemas for OpenAI function calling
ALL_TOOL_SCHEMAS = [
    LOG_SEARCH_SCHEMA,
    METRIC_QUERY_SCHEMA,
    RUNBOOK_SEARCH_SCHEMA,
    SERVICE_MAP_SCHEMA,
    HEALTH_CHECK_SCHEMA,
]

# Subsets for each agent
TRIAGE_TOOLS = [HEALTH_CHECK_SCHEMA, METRIC_QUERY_SCHEMA]
DIAGNOSIS_TOOLS = [LOG_SEARCH_SCHEMA, METRIC_QUERY_SCHEMA, SERVICE_MAP_SCHEMA]
FIX_TOOLS = [RUNBOOK_SEARCH_SCHEMA, SERVICE_MAP_SCHEMA]
POSTMORTEM_TOOLS = ALL_TOOL_SCHEMAS
