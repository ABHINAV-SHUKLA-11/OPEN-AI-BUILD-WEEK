"""Triage Agent — Assesses incident severity and categorizes the issue."""
import json
from openai import AsyncOpenAI
from config import OPENAI_API_KEY, MODEL_NAME
from tools import TRIAGE_TOOLS, TOOL_REGISTRY

TRIAGE_SYSTEM_PROMPT = """You are an expert Incident Triage Specialist. Your job is to rapidly assess the severity and category of a production incident.

## Your Responsibilities:
1. **Assess Severity**: Determine if this is SEV-1 (critical, customer-facing), SEV-2 (major, partial impact), or SEV-3 (minor, limited impact)
2. **Categorize**: Identify the incident type (Service Degradation, Data Loss, Security Breach, Network Issue, Deployment Failure, Infrastructure)
3. **Identify Affected Services**: List all services impacted
4. **Estimate Impact**: Describe the user/business impact
5. **Recommend Immediate Actions**: List urgent first-response steps

## Instructions:
- Use the `check_health` tool to check service health status
- Use the `query_metrics` tool to check error rates and latency
- Base your severity assessment on DATA, not assumptions
- Be specific about which services are affected and why
- Always check health of 'all' services first for a broad picture

Respond with your triage assessment after gathering data from tools."""

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def run_triage_agent(incident_description: str, additional_context: str = "") -> dict:
    """Run the triage agent to assess incident severity."""
    messages = [
        {"role": "system", "content": TRIAGE_SYSTEM_PROMPT},
        {"role": "user", "content": f"INCIDENT REPORT:\n{incident_description}\n\n{f'ADDITIONAL CONTEXT: {additional_context}' if additional_context else ''}"}
    ]

    tool_calls_log = []

    # Tool-calling loop
    for _ in range(10):  # Max 10 iterations to prevent infinite loops
        response = await client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=TRIAGE_TOOLS,
        )

        choice = response.choices[0]

        if choice.finish_reason == "tool_calls" or (choice.message.tool_calls):
            # Process tool calls
            messages.append(choice.message)
            for tool_call in choice.message.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)
                tool_calls_log.append({"tool": func_name, "args": func_args})

                # Execute the tool
                if func_name in TOOL_REGISTRY:
                    result = TOOL_REGISTRY[func_name](**func_args)
                else:
                    result = {"error": f"Unknown tool: {func_name}"}

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result)
                })
        else:
            # No more tool calls — get the final structured response
            break

    # Final call for structured output
    final_messages = messages + [{
        "role": "user",
        "content": "Based on your investigation, provide your triage assessment as a JSON object with these exact fields: severity (SEV-1/SEV-2/SEV-3), category, affected_services (array), impact_summary, immediate_actions (array), confidence (0.0-1.0)"
    }]

    final_response = await client.chat.completions.create(
        model=MODEL_NAME,
        messages=final_messages,
        response_format={"type": "json_object"},
    )

    result_text = final_response.choices[0].message.content
    try:
        result = json.loads(result_text)
    except json.JSONDecodeError:
        result = {"severity": "SEV-1", "category": "Unknown", "affected_services": [], "impact_summary": result_text, "immediate_actions": [], "confidence": 0.5}

    return {
        "result": result,
        "tool_calls": tool_calls_log,
        "reasoning": choice.message.content if choice.message.content else ""
    }
