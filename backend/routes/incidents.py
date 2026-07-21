"""Incident CRUD API routes."""
from fastapi import APIRouter, HTTPException
from models.incident import IncidentCreate
from services.incident_service import create_incident, get_incident, list_incidents, update_incident

router = APIRouter(prefix="/api/incidents", tags=["incidents"])


@router.get("/")
async def get_incidents():
    """List all incidents."""
    incidents = await list_incidents()
    return {"incidents": incidents}


@router.get("/{incident_id}")
async def get_incident_by_id(incident_id: str):
    """Get a single incident."""
    incident = await get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.post("/")
async def create_new_incident(data: IncidentCreate):
    """Create a new incident."""
    incident = await create_incident(data.title, data.description)
    return incident


@router.put("/{incident_id}")
async def update_existing_incident(incident_id: str, data: dict):
    """Update an incident."""
    incident = await get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    updated = await update_incident(incident_id, **data)
    return updated
