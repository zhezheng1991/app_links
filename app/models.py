from datetime import datetime
from typing import Any
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


class SkillCreateRequest(BaseModel):
    slug: str = Field(min_length=1, max_length=64, pattern=r"^[a-z0-9-]+$")
    content: str = Field(min_length=1)
    source_url: HttpUrl | None = None
    enabled: bool = True


class SkillUpdateRequest(BaseModel):
    content: str = Field(min_length=1)
    enabled: bool = True


class RemoteSkillImportRequest(BaseModel):
    slug: str = Field(min_length=1, max_length=64, pattern=r"^[a-z0-9-]+$")
    source_url: HttpUrl
    enabled: bool = True


class SkillSummary(BaseModel):
    slug: str
    scope: Literal["local", "remote"]
    enabled: bool
    path: str
    source_url: HttpUrl | None = None
    updated_at: datetime | None = None


class SkillDetail(SkillSummary):
    content: str


class ChatCreateRequest(BaseModel):
    title: str | None = Field(default=None, max_length=200)


class ChatSessionSummary(BaseModel):
    session_id: str
    title: str
    created_at: datetime


class ChatMessageRequest(BaseModel):
    message: str = Field(min_length=1)


class ChatEvent(BaseModel):
    event_id: int
    session_id: str
    type: str
    payload: Any = None
    meta: dict[str, Any] | None = None
    created_at: datetime
