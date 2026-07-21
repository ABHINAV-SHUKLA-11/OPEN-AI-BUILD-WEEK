"""Orchestrator — Controls the multi-agent incident response pipeline."""
import json
from typing import AsyncGenerator
from .triage_agent import run_triage_agent
from .diagnosis_agent import run_diagnosis_agent
from .fix_agent import run_fix_agent
from .postmortem_agent import run_postmortem_agent


async def run_incident_pipeline(
    incident_description: str,
    additional_context: str = "",
    image_analysis: str = None
) -> AsyncGenerator[dict, None]:
    """
    Run the full incident response pipeline.
    Yields intermediate results for real-time streaming.
    
    Pipeline: Triage → Diagnosis → Fix → Postmortem
    Each agent's output feeds into the next.
    """
    # Combine additional context
    full_context = additional_context
    if image_analysis:
        full_context += f"\n\nSCREENSHOT ANALYSIS (from Vision):\n{image_analysis}"

    # ========== STAGE 1: TRIAGE ==========
    yield {"type": "triage_start", "message": "🔍 Triage Agent activated — assessing severity..."}

    try:
        triage_output = await run_triage_agent(incident_description, full_context)
        triage_result = triage_output["result"]

        yield {
            "type": "triage_result",
            "data": triage_result,
            "tool_calls": triage_output["tool_calls"],
            "message": f"Triage complete: {triage_result.get('severity', 'Unknown')} — {triage_result.get('category', 'Unknown')}"
        }
    except Exception as e:
        yield {"type": "error", "message": f"Triage failed: {str(e)}"}
        return

    # ========== STAGE 2: DIAGNOSIS ==========
    yield {"type": "diagnosis_start", "message": "🔬 Diagnosis Agent activated — investigating root cause..."}

    try:
        diagnosis_output = await run_diagnosis_agent(incident_description, triage_result, full_context)
        diagnosis_result = diagnosis_output["result"]

        yield {
            "type": "diagnosis_result",
            "data": diagnosis_result,
            "tool_calls": diagnosis_output["tool_calls"],
            "message": f"Root cause identified: {diagnosis_result.get('root_cause', 'Unknown')[:100]}..."
        }
    except Exception as e:
        yield {"type": "error", "message": f"Diagnosis failed: {str(e)}"}
        return

    # ========== STAGE 3: FIX ==========
    yield {"type": "fix_start", "message": "🔧 Fix Agent activated — searching for remediation..."}

    try:
        fix_output = await run_fix_agent(incident_description, triage_result, diagnosis_result)
        fix_result = fix_output["result"]

        yield {
            "type": "fix_result",
            "data": fix_result,
            "tool_calls": fix_output["tool_calls"],
            "message": f"Fix ready: {fix_result.get('summary', 'Fix suggested')[:100]}..."
        }
    except Exception as e:
        yield {"type": "error", "message": f"Fix generation failed: {str(e)}"}
        return

    # ========== STAGE 4: POSTMORTEM ==========
    yield {"type": "postmortem_start", "message": "📝 Postmortem Agent activated — generating report..."}

    try:
        postmortem_output = await run_postmortem_agent(incident_description, triage_result, diagnosis_result, fix_result)
        postmortem_result = postmortem_output["result"]

        yield {
            "type": "postmortem_result",
            "data": postmortem_result,
            "tool_calls": postmortem_output["tool_calls"],
            "message": "Postmortem generated successfully"
        }
    except Exception as e:
        yield {"type": "error", "message": f"Postmortem generation failed: {str(e)}"}
        return

    # ========== PIPELINE COMPLETE ==========
    yield {
        "type": "pipeline_complete",
        "message": "✅ Incident response pipeline complete",
        "summary": {
            "severity": triage_result.get("severity"),
            "root_cause": diagnosis_result.get("root_cause", "")[:200],
            "fix_summary": fix_result.get("summary", ""),
            "postmortem_title": postmortem_result.get("title", "")
        }
    }
