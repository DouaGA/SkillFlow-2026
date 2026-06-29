"""Formateurs router - trainer management"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import logging

from ..services import mongodb_service

logger = logging.getLogger(__name__)
router = APIRouter()


class FormateurBase(BaseModel):
    name: str
    email: str
    expertise: List[str] = []
    department: Optional[str] = None


class FormateurCreate(FormateurBase):
    pass


class Formateur(FormateurBase):
    id: str
    created_at: datetime
    updated_at: datetime


@router.get("/", response_model=List[Formateur])
async def list_formateurs(skip: int = Query(0), limit: int = Query(10)):
    try:
        return await mongodb_service.list_formateurs(skip=skip, limit=limit)
    except Exception as e:
        logger.error(f"Error listing formateurs: {e}")
        raise HTTPException(status_code=500, detail="Error listing formateurs")


@router.post("/", response_model=Formateur, status_code=201)
async def create_formateur(formateur: FormateurCreate):
    try:
        now = datetime.utcnow().isoformat()
        data = {
            **formateur.dict(),
            "created_at": now,
            "updated_at": now,
            "is_deleted": False
        }
        formateur_id = await mongodb_service.create_formateur(data)
        return {
            "id": formateur_id,
            **data
        }
    except Exception as e:
        logger.error(f"Error creating formateur: {e}")
        raise HTTPException(status_code=500, detail="Error creating formateur")


@router.get("/{formateur_id}", response_model=Formateur)
async def get_formateur(formateur_id: str):
    try:
        f = await mongodb_service.get_formateur(formateur_id)
        if not f:
            raise HTTPException(status_code=404, detail="Formateur not found")
        f["id"] = f.pop("_id")
        return f
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting formateur: {e}")
        raise HTTPException(status_code=500, detail="Error getting formateur")


@router.put("/{formateur_id}", response_model=Formateur)
async def update_formateur(formateur_id: str, update_data: dict):
    try:
        update_data["updated_at"] = datetime.utcnow().isoformat()
        success = await mongodb_service.update_formateur(formateur_id, update_data)
        if not success:
            raise HTTPException(status_code=404, detail="Formateur not found")
        f = await mongodb_service.get_formateur(formateur_id)
        f["id"] = f.pop("_id")
        return f
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating formateur: {e}")
        raise HTTPException(status_code=500, detail="Error updating formateur")


@router.delete("/{formateur_id}")
async def delete_formateur(formateur_id: str):
    try:
        deleted = await mongodb_service.delete_formateur(formateur_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Formateur not found")
        return {"message": "Formateur soft deleted"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting formateur: {e}")
        raise HTTPException(status_code=500, detail="Error deleting formateur")


@router.get("/{formateur_id}/sessions")
async def get_formateur_sessions(formateur_id: str):
    try:
        sessions = await mongodb_service.get_sessions_by_formateur(formateur_id)
        return sessions
    except Exception as e:
        logger.error(f"Error getting formateur sessions: {e}")
        raise HTTPException(status_code=500, detail="Error getting formateur sessions")
