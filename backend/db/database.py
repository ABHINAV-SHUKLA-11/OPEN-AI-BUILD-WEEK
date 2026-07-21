"""Database initialization and connection helpers."""
import aiosqlite
from pathlib import Path

DB_PATH = Path(__file__).parent / "incident_commander.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"


async def get_db():
    """Get an async database connection."""
    db = await aiosqlite.connect(str(DB_PATH))
    db.row_factory = aiosqlite.Row
    return db


async def init_db():
    """Initialize database with schema."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    schema_sql = SCHEMA_PATH.read_text()
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.executescript(schema_sql)
        await db.commit()
    print("✅ Database initialized")
