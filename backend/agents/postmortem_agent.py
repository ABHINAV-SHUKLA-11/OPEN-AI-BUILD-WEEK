"""Postmortem Agent — Generates a complete incident postmortem document."""
import json
from openai import AsyncOpenAI
from config import OPENAI_API_KEY, MODEL_NAME

POSTMORTEM_SYSTEM_PROMPT = """You are an expert Technical Writer specializing in incident postmortems. Generate a complete, professional postmortem document.

## Your Output Must Include:
1. **Title**: A clear, descriptive title for the incident
2. **Executive Summary**: 2-3 sentence overview for leadership
3. **Timeline**: Chronological list of key events with timestamps
4. **Root Cause**: Detailed technical explanation
5. **Impact**: User/business impact with numbers
6. **Resolution**: What was done to fix it
7. **Action Items**: Specific tasks to prevent recurrence (with assignee, priority, due date)
8. **Lessons Learned**: What the team learned from this incident

## Guidelines:
- Write in clear, blameless language (no finger-pointing)
- Be thorough but concise
- Include specific timestamps and numbers
- Action items should be SMART (Specific, Measurable, Achievable, Relevant, Time-bound)
- For assignees, use role names like 'Platform Team', 'SRE Team', 'Backend Team'"""

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def run_postmortem_agent(incident_description: str, triage_result: dict, diagnosis_result: dict, fix_result: dict) -> dict:
    """Run the postmortem agent to generate a complete document."""
    messages = [
        {"role": "system", "content": POSTMORTEM_SYSTEM_PROMPT},
        {"role": "user", "content": f"""Generate a complete incident postmortem based on the following information:

INCIDENT REPORT:
{incident_description}

TRIAGE ASSESSMENT:
{json.dumps(triage_result, indent=2)}

ROOT CAUSE DIAGNOSIS:
{json.dumps(diagnosis_result, indent=2)}

FIX APPLIED:
{json.dumps(fix_result, indent=2)}

Please generate a comprehensive postmortem as a JSON object with these exact fields:
- title (string)
- executive_summary (string)
- timeline (array of strings, each describing an event with timestamp)
- root_cause (detailed string)
- impact (string describing user and business impact)
- resolution (string describing what was done)
- action_items (array of objects with: description, assignee, priority (P0/P1/P2), due_date)
- lessons_learned (array of strings)"""}
    ]

    response = await client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        response_format={"type": "json_object"},
    )

    result_text = response.choices[0].message.content
    try:
        result = json.loads(result_text)
    except json.JSONDecodeError:
        result = {
            "title": "Incident Postmortem",
            "executive_summary": result_text,
            "timeline": [], "root_cause": "", "impact": "",
            "resolution": "", "action_items": [], "lessons_learned": []
        }

    return {
        "result": result,
        "tool_calls": [],
        "reasoning": ""
    }
