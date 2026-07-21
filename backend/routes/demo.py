"""Demo route — simulates a production outage for demo purposes."""
from fastapi import APIRouter
from services.incident_service import create_incident

router = APIRouter(prefix="/api/demo", tags=["demo"])

DEMO_INCIDENT = {
    "title": "🚨 Payment API Error Rate > 50%",
    "description": """ALERT TRIGGERED: Payment API error rate has exceeded 50% for the last 2 minutes.

Details:
- Payment service endpoint POST /api/payments/charge returning 502/503 errors
- Customer checkout flow is broken — users cannot complete purchases
- Error rate climbed from 0% to 52.3% starting at approximately 14:30 UTC
- Multiple customer complaints received via support channels
- Revenue impact estimated at $2,500/minute

Affected endpoints:
- POST /api/payments/charge (502 Bad Gateway)
- POST /api/payments/refund (502 Bad Gateway)
- POST /api/orders (500 Internal Server Error - downstream dependency failure)

This appears to be related to the payment-service backend, but the root cause is unknown."""
}


@router.post("/simulate-outage")
async def simulate_outage():
    """Create a simulated outage incident for demo purposes."""
    incident = await create_incident(
        title=DEMO_INCIDENT["title"],
        description=DEMO_INCIDENT["description"]
    )
    return {
        "incident": incident,
        "message": "🚨 Outage simulated! Connect via WebSocket to start the investigation pipeline."
    }
