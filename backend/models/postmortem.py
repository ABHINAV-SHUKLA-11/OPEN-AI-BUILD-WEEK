"""Fix and postmortem result structured output schemas."""
from pydantic import BaseModel
from typing import List


class ActionItem(BaseModel):
    description: str
    assignee: str
    priority: str
    due_date: str


class FixResult(BaseModel):
    summary: str
    steps: List[str]
    commands: List[str]
    rollback_plan: str
    risk_level: str
    estimated_recovery_time: str


class PostmortemResult(BaseModel):
    title: str
    executive_summary: str
    timeline: List[str]
    root_cause: str
    impact: str
    resolution: str
    action_items: List[ActionItem]
    lessons_learned: List[str]
