import httpx

from fastapi import APIRouter, HTTPException

from app.models import RemoteSkillImportRequest, SkillCreateRequest, SkillUpdateRequest
from app.services.skill_registry import SkillRegistry

router = APIRouter(prefix="/api/skills", tags=["skills"])
registry = SkillRegistry()


@router.get("")
async def list_skills():
    return await registry.list_skills()


@router.post("/refresh")
async def refresh_skills():
    return await registry.sync_runtime_skills()


@router.get("/{scope}/{slug}")
async def get_skill(scope: str, slug: str):
    try:
        return await registry.get_skill(scope, slug)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/local")
async def create_local_skill(request: SkillCreateRequest):
    try:
        return await registry.create_local_skill(request)
    except FileExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.put("/local/{slug}")
async def update_local_skill(slug: str, request: SkillUpdateRequest):
    try:
        return await registry.update_local_skill(slug, request)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/remote/import")
async def import_remote_skill(request: RemoteSkillImportRequest):
    try:
        return await registry.import_remote_skill(request)
    except (ValueError, httpx.HTTPError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/remote/{slug}/refresh")
async def refresh_remote_skill(slug: str):
    try:
        return await registry.refresh_remote_skill(slug)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
