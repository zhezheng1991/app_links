from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.chat import router as chat_router
from app.api.skills import router as skills_router
from app.config import get_settings
from app.db import init_db
from app.services.agent_service import AgentService
from app.services.chat_sessions import ChatSessionService

settings = get_settings()
app = FastAPI(title=settings.app_name)
agent_service = AgentService()
chat_session_service = ChatSessionService()

app.include_router(skills_router)
app.include_router(chat_router)
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")


@app.on_event("startup")
async def startup() -> None:
    await init_db()


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.websocket("/ws/chat")
async def chat_socket(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            message = data.get("message", "")
            session_id = data.get("session_id")
            if not session_id:
                await websocket.send_json({"type": "error", "payload": "session_id is required"})
                continue
            websocket_alive = True
            try:
                async for event in agent_service.stream_chat(message, session_id):
                    stored_event = await chat_session_service.append_event(session_id, event)
                    if not websocket_alive:
                        continue
                    try:
                        await websocket.send_json(stored_event.model_dump(mode="json"))
                    except Exception:
                        websocket_alive = False
                if not websocket_alive:
                    return
            except Exception as exc:
                error_event = await chat_session_service.append_event(
                    session_id,
                    {"type": "error", "payload": str(exc)},
                )
                if websocket_alive:
                    try:
                        await websocket.send_json(error_event.model_dump(mode="json"))
                    except Exception:
                        return
    except WebSocketDisconnect:
        return
