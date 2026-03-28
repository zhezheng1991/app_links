from __future__ import annotations

import json
from uuid import uuid4

import aiosqlite

from app.config import get_settings
from app.models import ChatCreateRequest, ChatEvent, ChatSessionSummary


class ChatSessionService:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def create_session(self, request: ChatCreateRequest) -> ChatSessionSummary:
        session_id = uuid4().hex
        title = request.title or "New chat"
        async with aiosqlite.connect(self.settings.database_path) as connection:
            await connection.execute(
                "INSERT INTO chat_sessions (session_id, title) VALUES (?, ?)",
                (session_id, title),
            )
            await connection.commit()
            cursor = await connection.execute(
                "SELECT session_id, title, created_at FROM chat_sessions WHERE session_id = ?",
                (session_id,),
            )
            row = await cursor.fetchone()
        return ChatSessionSummary(session_id=row[0], title=row[1], created_at=row[2])

    async def list_sessions(self) -> list[ChatSessionSummary]:
        async with aiosqlite.connect(self.settings.database_path) as connection:
            cursor = await connection.execute(
                "SELECT session_id, title, created_at FROM chat_sessions ORDER BY created_at DESC"
            )
            rows = await cursor.fetchall()
        return [ChatSessionSummary(session_id=row[0], title=row[1], created_at=row[2]) for row in rows]

    async def append_event(self, session_id: str, event: dict) -> ChatEvent:
        payload_json = json.dumps(event.get("payload"), ensure_ascii=False)
        meta_json = json.dumps(event.get("meta"), ensure_ascii=False) if event.get("meta") is not None else None
        async with aiosqlite.connect(self.settings.database_path) as connection:
            cursor = await connection.execute(
                (
                    "INSERT INTO chat_events (session_id, event_type, payload_json, meta_json) "
                    "VALUES (?, ?, ?, ?)"
                ),
                (session_id, event["type"], payload_json, meta_json),
            )
            await connection.commit()
            event_id = cursor.lastrowid
            row_cursor = await connection.execute(
                (
                    "SELECT event_id, session_id, event_type, payload_json, meta_json, created_at "
                    "FROM chat_events WHERE event_id = ?"
                ),
                (event_id,),
            )
            row = await row_cursor.fetchone()
        return self._to_chat_event(row)

    async def list_events(self, session_id: str, after_event_id: int = 0) -> list[ChatEvent]:
        async with aiosqlite.connect(self.settings.database_path) as connection:
            cursor = await connection.execute(
                (
                    "SELECT event_id, session_id, event_type, payload_json, meta_json, created_at "
                    "FROM chat_events WHERE session_id = ? AND event_id > ? ORDER BY event_id ASC"
                ),
                (session_id, after_event_id),
            )
            rows = await cursor.fetchall()
        return [self._to_chat_event(row) for row in rows]

    @staticmethod
    def _to_chat_event(row) -> ChatEvent:
        payload = json.loads(row[3]) if row[3] else None
        meta = json.loads(row[4]) if row[4] else None
        return ChatEvent(
            event_id=row[0],
            session_id=row[1],
            type=row[2],
            payload=payload,
            meta=meta,
            created_at=row[5],
        )
