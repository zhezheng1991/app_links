import aiosqlite

from app.config import get_settings


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS skills (
    slug TEXT NOT NULL,
    scope TEXT NOT NULL,
    source_url TEXT,
    enabled INTEGER NOT NULL DEFAULT 1,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (slug, scope)
);

CREATE TABLE IF NOT EXISTS chat_sessions (
    session_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chat_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    payload_json TEXT,
    meta_json TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES chat_sessions (session_id)
);

CREATE INDEX IF NOT EXISTS idx_chat_events_session_id_event_id
ON chat_events (session_id, event_id);
"""


async def init_db() -> None:
    settings = get_settings()
    async with aiosqlite.connect(settings.database_path) as connection:
        await connection.executescript(SCHEMA_SQL)
        await connection.commit()
