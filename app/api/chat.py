from fastapi import APIRouter, Query

from app.models import ChatCreateRequest
from app.services.chat_sessions import ChatSessionService

router = APIRouter(prefix="/api/chats", tags=["chat"])
service = ChatSessionService()


@router.get("")
async def list_chats():
    return await service.list_sessions()


@router.post("")
async def create_chat(request: ChatCreateRequest):
    return await service.create_session(request)


@router.get("/{session_id}/events")
async def list_chat_events(session_id: str, after_event_id: int = Query(default=0, ge=0)):
    return await service.list_events(session_id, after_event_id)
