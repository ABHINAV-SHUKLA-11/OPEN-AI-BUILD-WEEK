"""Fix Agent — Suggests remediation steps with exact commands."""
import json
from openai import AsyncOpenAI
from config import OPENAI_API_KEY, MODEL_NAME
from tools import FIX_TOOLS, TOOL_REGISTRY

FIX_SYSTEM_PROMPT = """You are an expert Site Reliability Engineer specializing in incident remediation. Your job is to suggest the best fix for a production incident.

## Your Responsibilities:
1. **Search Runbooks**: Find relevant runbooks for the identified issue
2. **Provide Exact Commands**: Give copy-paste-ready commands (kubectl, SQL, etc.)
3. **Include Rollback Plan**: Always provide a way to undo the fix
4. **Assess Risk**: Rate the risk level of the proposed fix
5. **Estimate Recovery Time**: How long until the service is back to normal

## Instructions:
- Use `search_runbooks` to find established procedures for this type of issue
- Use `get_service_map` to understand which services need to be restarted
- Provide specific, actionable commands — not vague suggestions
- Always include a rollback plan
- Consider the blast radius of your fix
- Prioritize the quickest path to recovery

You will receive both triage and diagnosis results as context."""

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def run_fix_agent(incident_description: str, triage_result: dict, diagnosis_result: dict) -> dict:
    """Run the fix agent to suggest remediation."""
    messages = [
        {"role": "system", "content": FIX_SYSTEM_PROMPT},
        {"role": "user", "content": f"INCIDENT:\n{incident_description}\n\nTRIAGE:\n{json.dumps(triage_result, indent=2)}\n\nDIAGNOSIS:\n{json.dumps(diagnosis_result, indent=2)}\n\nPlease search runbooks and suggest the best fix with exact commands."}
    ]

    tool_calls_log = []

    for _ in range(10):
        response = await client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=FIX_TOOLS,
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

    final_messages = messages + [{
        "role": "user",
        "content": "Provide your fix suggestion as a JSON object with these exact fields: summary (string), steps (array of step descriptions), commands (array of exact commands to run), rollback_plan (string with rollback command), risk_level (LOW/MEDIUM/HIGH), estimated_recovery_time (string like '5 minutes')"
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
        result = {"summary": result_text, "steps": [], "commands": [], "rollback_plan": "", "risk_level": "MEDIUM", "estimated_recovery_time": "Unknown"}

    return {
        "result": result,
        "tool_calls": tool_calls_log,
        "reasoning": choice.message.content if choice.message.content else ""
    }
