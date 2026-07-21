"""Diagnosis result structured output schema."""
from pydantic import BaseModel
from typing import List


class Evidence(BaseModel):
    source: str
    finding: str
    timestamp: str


class DiagnosisResult(BaseModel):
    root_cause: str
    evidence: List[Evidence]
    affected_components: List[str]
    timeline: List[str]
    confidence: float
