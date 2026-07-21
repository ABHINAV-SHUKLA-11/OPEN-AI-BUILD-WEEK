"""Incident data models."""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum


class Severity(str, Enum):
    SEV1 = "SEV-1"
    SEV2 = "SEV-2"
    SEV3 = "SEV-3"


class IncidentStatus(str, Enum):
    ACTIVE = "active"
    INVESTIGATING = "investigating"
    IDENTIFIED = "identified"
    RESOLVED = "resolved"


class IncidentCategory(str, Enum):
    SERVICE_DEGRADATION = "Service Degradation"
    DATA_LOSS = "Data Loss"
    SECURITY = "Security Breach"
    NETWORK = "Network Issue"
    DEPLOYMENT = "Deployment Failure"
    INFRASTRUCTURE = "Infrastructure"


class Incident(BaseModel):
    id: Optional[str] = None
    title: str
    severity: Optional[str] = None
    category: Optional[str] = None
    status: str = "active"
    affected_services: List[str] = []
    description: str
    created_at: Optional[str] = None


class IncidentCreate(BaseModel):
    title: str
    description: str
