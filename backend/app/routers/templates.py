from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    CreateTemplateRequest,
    TemplateListResponse,
    TemplateResponse,
)
from app.services import template_manager as tm

router = APIRouter(prefix="/api/templates", tags=["templates"])


@router.post("", response_model=TemplateResponse)
async def create_template(request: CreateTemplateRequest) -> TemplateResponse:
    criteria_dicts = [c.model_dump() for c in request.criteria]
    template = tm.create_template(
        name=request.name,
        domain=request.domain,
        criteria=criteria_dicts,
        description=request.description,
    )
    return TemplateResponse(**template)


@router.get("", response_model=TemplateListResponse)
async def list_templates(domain: str | None = None) -> TemplateListResponse:
    templates = tm.list_templates(domain=domain)
    return TemplateListResponse(templates=templates)


@router.get("/{template_id}", response_model=TemplateResponse)
async def get_template(template_id: str) -> TemplateResponse:
    template = tm.get_template(template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return TemplateResponse(**template)


@router.put("/{template_id}", response_model=TemplateResponse)
async def update_template(template_id: str, request: CreateTemplateRequest) -> TemplateResponse:
    criteria_dicts = [c.model_dump() for c in request.criteria]
    template = tm.update_template(
        template_id=template_id,
        name=request.name,
        domain=request.domain,
        criteria=criteria_dicts,
        description=request.description,
    )
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return TemplateResponse(**template)


@router.delete("/{template_id}")
async def delete_template(template_id: str) -> dict:
    if not tm.delete_template(template_id):
        raise HTTPException(status_code=404, detail="Template not found")
    return {"deleted": True}
