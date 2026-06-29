"""Certificats router - certification management"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import logging

from ..services import mongodb_service

logger = logging.getLogger(__name__)
router = APIRouter()


class CertificatBase(BaseModel):
    employee_id: str
    title: str
    issuer: str
    date_obtained: str


class CertificatCreate(CertificatBase):
    pass


class Certificat(CertificatBase):
    id: str
    validated: bool = False
    validated_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


@router.get("/", response_model=List[Certificat])
async def list_certificats(skip: int = Query(0), limit: int = Query(10)):
    try:
        return await mongodb_service.list_certificats(skip=skip, limit=limit)
    except Exception as e:
        logger.error(f"Error listing certificats: {e}")
        raise HTTPException(status_code=500, detail="Error listing certificats")


@router.post("/", response_model=Certificat, status_code=201)
async def create_certificat(certificat: CertificatCreate):
    try:
        now = datetime.utcnow().isoformat()
        data = {
            **certificat.dict(),
            "validated": False,
            "validated_at": None,
            "created_at": now,
            "updated_at": now,
            "is_deleted": False
        }
        cert_id = await mongodb_service.create_certificat(data)
        return {"id": cert_id, **data}
    except Exception as e:
        logger.error(f"Error creating certificat: {e}")
        raise HTTPException(status_code=500, detail="Error creating certificat")


@router.get("/{certificat_id}", response_model=Certificat)
async def get_certificat(certificat_id: str):
    try:
        cert = await mongodb_service.get_certificat(certificat_id)
        if not cert:
            raise HTTPException(status_code=404, detail="Certificat not found")
        cert["id"] = cert.pop("_id")
        return cert
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting certificat: {e}")
        raise HTTPException(status_code=500, detail="Error getting certificat")


@router.put("/{certificat_id}/valider")
async def validate_certificat(certificat_id: str):
    try:
        now = datetime.utcnow().isoformat()
        updated = await mongodb_service.update_certificat(certificat_id, {"validated": True, "validated_at": now, "updated_at": now})
        if not updated:
            raise HTTPException(status_code=404, detail="Certificat not found")
        cert = await mongodb_service.get_certificat(certificat_id)
        cert["id"] = cert.pop("_id")
        return cert
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error validating certificat: {e}")
        raise HTTPException(status_code=500, detail="Error validating certificat")


@router.delete("/{certificat_id}")
async def delete_certificat(certificat_id: str):
    try:
        deleted = await mongodb_service.delete_certificat(certificat_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Certificat not found")
        return {"message": "Certificat soft deleted"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting certificat: {e}")
        raise HTTPException(status_code=500, detail="Error deleting certificat")
