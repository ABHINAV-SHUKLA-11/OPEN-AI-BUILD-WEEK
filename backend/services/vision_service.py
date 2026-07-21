"""Vision service — Analyzes dashboard screenshots using GPT-4o Vision."""
import base64
from openai import AsyncOpenAI
from config import OPENAI_API_KEY, MODEL_NAME

client = AsyncOpenAI(api_key=OPENAI_API_KEY)

VISION_SYSTEM_PROMPT = """You are an expert at analyzing monitoring dashboards and system metrics screenshots.

When given a screenshot, extract:
1. **Metric names and values** — What metrics are shown and their current values
2. **Anomalies** — Any spikes, drops, or unusual patterns
3. **Time ranges** — When did anomalies start/end
4. **Service names** — Which services are shown in the dashboard
5. **Severity indicators** — Any red/yellow/critical indicators

Be specific with numbers, timestamps, and metric names. This information will be used for incident diagnosis."""


async def analyze_screenshot(image_base64: str) -> str:
    """Analyze a monitoring dashboard screenshot using GPT Vision."""
    try:
        response = await client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": VISION_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Analyze this monitoring dashboard screenshot. Extract all relevant metrics, anomalies, and timestamps."},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_base64}"}}
                    ]
                }
            ],
            max_tokens=1000,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Vision analysis failed: {str(e)}"
