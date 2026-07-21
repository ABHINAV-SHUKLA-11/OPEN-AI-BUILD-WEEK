"""Voice service — Transcribes audio using OpenAI Whisper."""
from openai import AsyncOpenAI
from config import OPENAI_API_KEY
from pathlib import Path
import tempfile

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def transcribe_audio(audio_bytes: bytes, filename: str = "audio.webm") -> str:
    """Transcribe audio using OpenAI Whisper API."""
    try:
        # Write to a temp file (Whisper API needs a file)
        suffix = Path(filename).suffix or ".webm"
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        with open(tmp_path, "rb") as audio_file:
            transcript = await client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
            )

        # Cleanup
        Path(tmp_path).unlink(missing_ok=True)

        return transcript.text
    except Exception as e:
        return f"Transcription failed: {str(e)}"
