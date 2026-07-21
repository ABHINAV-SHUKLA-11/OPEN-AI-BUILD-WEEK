"""Incident service — CRUD operations for incidents."""
import json
import uuid
from datetime import datetime
from db.database import get_db


async def create_incident(title: str, description: str) -> dict:
    """Create a new incident record."""
    incident_id = str(uuid.uuid4())[:8]
    now = datetime.utcnow().isoformat()

    db = await get_db()
    try:
        await db.execute(
            "INSERT INTO incidents (id, title, description, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (incident_id, title, description, "active", now, now)
        )
        await db.commit()
    finally:
        await db.close()

    return {"id": incident_id, "title": title, "description": description, "status": "active", "created_at": now}


async def get_incident(incident_id: str) -> dict:
    """Get a single incident by ID."""
    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM incidents WHERE id = ?", (incident_id,))
        row = await cursor.fetchone()
        if not row:
            return None
        return dict(row)
    finally:
        await db.close()


async def list_incidents() -> list:
    """List all incidents."""
    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM incidents ORDER BY created_at DESC")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        await db.close()


async def update_incident(incident_id: str, **kwargs) -> dict:
    """Update incident fields."""
    db = await get_db()
    try:
        now = datetime.utcnow().isoformat()
        for key, value in kwargs.items():
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            await db.execute(f"UPDATE incidents SET {key} = ?, updated_at = ? WHERE id = ?", (value, now, incident_id))
        await db.commit()
    finally:
        await db.close()

    return await get_incident(incident_id)
