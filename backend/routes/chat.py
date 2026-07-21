"""Chat, vision, and voice API routes."""
import base64
from fastapi import APIRouter, UploadFile, File
from services.vision_service import analyze_screenshot
from services.voice_service import transcribe_audio

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/analyze-image")
async def analyze_image(file: UploadFile = File(...)):
    """Upload a screenshot for Vision analysis."""
    contents = await file.read()
    image_base64 = base64.b64encode(contents).decode("utf-8")
    analysis = await analyze_screenshot(image_base64)
    return {"analysis": analysis}


@router.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    """Upload audio for Whisper transcription."""
    contents = await file.read()
    text = await transcribe_audio(contents, file.filename)
    return {"text": text}
