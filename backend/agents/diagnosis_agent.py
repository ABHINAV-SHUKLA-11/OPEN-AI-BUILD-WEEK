"""Diagnosis Agent — Investigates root cause using logs, metrics, and service maps."""
import json
from openai import AsyncOpenAI
from config import OPENAI_API_KEY, MODEL_NAME
from tools import DIAGNOSIS_TOOLS, TOOL_REGISTRY

DIAGNOSIS_SYSTEM_PROMPT = """You are an expert Root Cause Analysis Specialist. Your job is to investigate production incidents and find the root cause.

## Your Responsibilities:
1. **Search Logs**: Look for errors and warnings in affected service logs
2. **Trace Dependencies**: Use the service map to understand cascading failures
3. **Correlate Timestamps**: Find when the issue started and how it propagated
4. **Build Evidence Chain**: Document each piece of evidence that supports your diagnosis
5. **Determine Root Cause**: Identify the fundamental cause, not just symptoms

## Instructions:
- Use `search_logs` to find errors in affected services (try ERROR severity first, then WARN)
- Use `query_metrics` to check for metric anomalies (latency, CPU, memory)
- Use `get_service_map` to understand service dependencies and trace cascading failures
- Start with the most-affected service and work upstream to find the root cause
- Look for the EARLIEST error timestamp — that's usually closest to the root cause
- Think step-by-step and show your reasoning
- Search logs for at least 2-3 services to build a complete picture

You will receive the triage results as context. Use them to focus your investigation."""

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def run_diagnosis_agent(incident_description: str, triage_result: dict, additional_context: str = "") -> dict:
    """Run the diagnosis agent to find root cause."""
    triage_context = json.dumps(triage_result, indent=2)

    messages = [
        {"role": "system", "content": DIAGNOSIS_SYSTEM_PROMPT},
        {"role": "user", "content": f"INCIDENT REPORT:\n{incident_description}\n\nTRIAGE RESULTS:\n{triage_context}\n\n{f'ADDITIONAL CONTEXT: {additional_context}' if additional_context else ''}\n\nPlease investigate the root cause. Search logs, check metrics, and trace service dependencies."}
    ]

    tool_calls_log = []

    # Tool-calling loop
    for _ in range(15):  # More iterations — diagnosis needs deeper investigation
        response = await client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=DIAGNOSIS_TOOLS,
        )

        choice = response.choices[0]

        if choice.finish_reason == "tool_calls" or (choice.message.tool_calls):
            messages.append(choice.message)
            for tool_call in choice.message.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)
                tool_calls_log.append({"tool": func_name, "args": func_args})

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
            break

    # Final structured output
    final_messages = messages + [{
        "role": "user",
        "content": "Based on your investigation, provide your diagnosis as a JSON object with these exact fields: root_cause (detailed string), evidence (array of objects with source, finding, timestamp), affected_components (array of strings), timeline (array of event descriptions in chronological order), confidence (0.0-1.0)"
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
        result = {"root_cause": result_text, "evidence": [], "affected_components": [], "timeline": [], "confidence": 0.5}

    return {
        "result": result,
        "tool_calls": tool_calls_log,
        "reasoning": choice.message.content if choice.message.content else ""
    }
