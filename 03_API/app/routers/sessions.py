"""Sessions router - training session management"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import logging

from ..services import mongodb_service

logger = logging.getLogger(__name__)
router = APIRouter()


class SessionBase(BaseModel):
    formation_id: str
    formateur_id: str
    date: datetime
    duration_hours: int = Field(..., gt=0)
    capacity: int = Field(..., ge=1)
    location: Optional[str] = None


class SessionCreate(SessionBase):
    pass


class Session(SessionBase):
    id: str
    attendees: List[str] = []
    status: str = "scheduled"
    created_at: datetime
    updated_at: datetime


@router.get("/", response_model=List[Session])
async def list_sessions(skip: int = Query(0), limit: int = Query(10)):
    try:
        sessions = await mongodb_service.list_sessions(skip=skip, limit=limit)
        return sessions
    except Exception as e:
        logger.error(f"Error listing sessions: {e}")
        raise HTTPException(status_code=500, detail="Error listing sessions")


@router.post("/", response_model=Session, status_code=201)
async def create_session(session: SessionCreate):
    try:
        now = datetime.utcnow().isoformat()
        data = {
            **session.dict(),
            "status": "scheduled",
            "attendees": [],
            "created_at": now,
            "updated_at": now,
            "is_deleted": False
        }
        session_id = await mongodb_service.create_session(data)
        return {
            "id": session_id,
            **data
        }
    except Exception as e:
        logger.error(f"Error creating session: {e}")
        raise HTTPException(status_code=500, detail="Error creating session")


@router.get("/{session_id}", response_model=Session)
async def get_session(session_id: str):
    try:
        session = await mongodb_service.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        session["id"] = session.pop("_id")
        return session
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session: {e}")
        raise HTTPException(status_code=500, detail="Error getting session")


@router.put("/{session_id}", response_model=Session)
async def update_session(session_id: str, update_data: dict):
    try:
        update_data["updated_at"] = datetime.utcnow().isoformat()
        updated = await mongodb_service.update_session(session_id, update_data)
        if not updated:
            raise HTTPException(status_code=404, detail="Session not found")
        session = await mongodb_service.get_session(session_id)
        session["id"] = session.pop("_id")
        return session
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating session: {e}")
        raise HTTPException(status_code=500, detail="Error updating session")


@router.delete("/{session_id}")
async def delete_session(session_id: str):
    try:
        deleted = await mongodb_service.delete_session(session_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Session not found")
        return {"message": "Session soft deleted"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting session: {e}")
        raise HTTPException(status_code=500, detail="Error deleting session")


@router.post("/{session_id}/presence")
async def mark_presence(session_id: str, employee_id: str):
    try:
        session = await mongodb_service.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        if employee_id in session.get("attendees", []):
            return {"message": "Employee already marked present"}

        attendees = session.get("attendees", []) + [employee_id]
        await mongodb_service.update_session(session_id, {"attendees": attendees})
        return {"message": "Presence marked", "attendee_count": len(attendees)}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error marking presence: {e}")
        raise HTTPException(status_code=500, detail="Error marking presence")


@router.get("/sync/sharepoint/sessions")
async def sync_sharepoint_sessions():
    """Synchroniser les sessions depuis SharePoint"""
    try:
        # Placeholder: synchronize sessions from SharePoint; mock for now
        return {"message": "SharePoint sessions sync is not implemented yet"}
    except Exception as e:
        logger.error(f"Error syncing SharePoint sessions: {e}")
        raise HTTPException(status_code=500, detail="Error syncing SharePoint sessions")
