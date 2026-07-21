"""WebSocket endpoint for real-time agent pipeline streaming."""
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from agents.orchestrator import run_incident_pipeline
from services.incident_service import get_incident, update_incident

router = APIRouter()


@router.websocket("/ws/incident/{incident_id}")
async def websocket_incident(websocket: WebSocket, incident_id: str):
    """WebSocket endpoint for real-time incident pipeline updates."""
    await websocket.accept()

    try:
        # Wait for the client to send the initial message to start the pipeline
        data = await websocket.receive_text()
        message = json.loads(data)

        incident_description = message.get("description", "")
        additional_context = message.get("additional_context", "")
        image_analysis = message.get("image_analysis", None)

        # Run the pipeline and stream results
        async for update in run_incident_pipeline(
            incident_description=incident_description,
            additional_context=additional_context,
            image_analysis=image_analysis
        ):
            await websocket.send_text(json.dumps(update))

            # Update the incident record in DB based on pipeline stage
            if update["type"] == "triage_result":
                await update_incident(incident_id,
                    severity=update["data"].get("severity"),
                    category=update["data"].get("category"),
                    affected_services=json.dumps(update["data"].get("affected_services", [])),
                    triage_result=json.dumps(update["data"]),
                    status="investigating"
                )
            elif update["type"] == "diagnosis_result":
                await update_incident(incident_id,
                    diagnosis_result=json.dumps(update["data"]),
                    status="identified"
                )
            elif update["type"] == "fix_result":
                await update_incident(incident_id,
                    fix_result=json.dumps(update["data"])
                )
            elif update["type"] == "postmortem_result":
                await update_incident(incident_id,
                    postmortem=json.dumps(update["data"]),
                    status="resolved"
                )

    except WebSocketDisconnect:
        print(f"Client disconnected from incident {incident_id}")
    except Exception as e:
        try:
            await websocket.send_text(json.dumps({"type": "error", "message": str(e)}))
        except:
            pass
