"""Incident Commander — FastAPI Backend Entry Point."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from db.database import init_db
from config import CORS_ORIGINS
from routes import incidents, chat, ws, demo


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    await init_db()
    yield


app = FastAPI(
    title="Incident Commander API",
    description="AI-Powered Multi-Agent Incident Response System",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(incidents.router)
app.include_router(chat.router)
app.include_router(ws.router)
app.include_router(demo.router)


@app.get("/")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Incident Commander API",
        "version": "1.0.0",
        "agents": ["triage", "diagnosis", "fix", "postmortem"],
        "tools": ["log_search", "metric_query", "runbook_search", "service_map", "health_check"]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
