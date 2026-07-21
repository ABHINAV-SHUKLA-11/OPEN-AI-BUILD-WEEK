"""Triage result structured output schema."""
from pydantic import BaseModel
from typing import List


class TriageResult(BaseModel):
    severity: str
    category: str
    affected_services: List[str]
    impact_summary: str
    immediate_actions: List[str]
    confidence: float
