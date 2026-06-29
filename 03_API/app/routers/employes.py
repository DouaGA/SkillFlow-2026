"""Employés router - employee management"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import logging

from ..services import mongodb_service

logger = logging.getLogger(__name__)
router = APIRouter()


class EmployeBase(BaseModel):
    name: str
    email: str
    department: Optional[str] = None
    competences: List[str] = []


class EmployeCreate(EmployeBase):
    """Pour la création d'un employé - hérite de tous les champs de EmployeBase"""
    pass  # Pas besoin de redéfinir les champs, ils sont hérités !


class Employe(EmployeBase):
    id: str
    created_at: datetime
    updated_at: datetime


class CompetenceUpdate(BaseModel):
    competences: List[str]


class CertificatCreate(BaseModel):
    title: str
    issuer: str
    date_obtained: str


@router.get("/", response_model=List[Employe])
async def list_employes(skip: int = Query(0), limit: int = Query(10)):
    try:
        return await mongodb_service.list_employes(skip=skip, limit=limit)
    except Exception as e:
        logger.error(f"Error listing employes: {e}")
        raise HTTPException(status_code=500, detail="Error listing employes")


@router.post("/", status_code=201)
async def create_employe(employe: EmployeCreate):
    """Create a new employee"""
    try:
        employe_data = employe.dict()
        employe_data["created_at"] = datetime.utcnow().isoformat()
        employe_data["updated_at"] = datetime.utcnow().isoformat()
        employe_data["is_deleted"] = False
        employe_id = await mongodb_service.create_employe(employe_data)
        return {
            "id": employe_id,
            **employe_data
        }
    except Exception as e:
        logger.error(f"Error creating employe: {e}")
        raise HTTPException(status_code=500, detail=f"Error creating employe: {str(e)}")


@router.get("/email/{email}")
async def get_employe_by_email(email: str):
    """Get employee by email address"""
    try:
        emp = await mongodb_service.get_employe_by_email(email)
        if not emp:
            raise HTTPException(status_code=404, detail="Employee not found")
        emp["id"] = emp.pop("_id")
        return emp
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting employe by email: {e}")
        raise HTTPException(status_code=500, detail="Error getting employe by email")


@router.get("/{employe_id}", response_model=Employe)
async def get_employe(employe_id: str):
    try:
        emp = await mongodb_service.get_employe(employe_id)
        if not emp:
            raise HTTPException(status_code=404, detail="Employee not found")
        emp["id"] = emp.pop("_id")
        return emp
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting employe: {e}")
        raise HTTPException(status_code=500, detail="Error getting employe")


@router.put("/{employe_id}", response_model=Employe)
async def update_employe(employe_id: str, update_data: dict):
    try:
        update_data["updated_at"] = datetime.utcnow().isoformat()
        success = await mongodb_service.update_employe(employe_id, update_data)
        if not success:
            raise HTTPException(status_code=404, detail="Employee not found")
        emp = await mongodb_service.get_employe(employe_id)
        emp["id"] = emp.pop("_id")
        return emp
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating employe: {e}")
        raise HTTPException(status_code=500, detail="Error updating employe")


@router.get("/{employe_id}/competences")
async def get_employe_competences(employe_id: str):
    try:
        emp = await mongodb_service.get_employe(employe_id)
        if not emp:
            raise HTTPException(status_code=404, detail="Employee not found")
        return {"competences": emp.get("competences", [])}
    except Exception as e:
        logger.error(f"Error getting employe competences: {e}")
        raise HTTPException(status_code=500, detail="Error getting competences")


@router.put("/{employe_id}/competences")
async def update_employe_competences(employe_id: str, competence_update: CompetenceUpdate):
    try:
        success = await mongodb_service.update_employe(employe_id, {"competences": competence_update.competences})
        if not success:
            raise HTTPException(status_code=404, detail="Employee not found")
        emp = await mongodb_service.get_employe(employe_id)
        return {"competences": emp.get("competences", [])}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating employe competences: {e}")
        raise HTTPException(status_code=500, detail="Error updating competences")


@router.post("/{employe_id}/certificats")
async def add_certificat_to_employe(employe_id: str, certificat: CertificatCreate):
    try:
        emp = await mongodb_service.get_employe(employe_id)
        if not emp:
            raise HTTPException(status_code=404, detail="Employee not found")

        # add certificat record and reference in employe
        data = {
            "employee_id": employe_id,
            "title": certificat.title,
            "issuer": certificat.issuer,
            "date_obtained": certificat.date_obtained,
            "validated": False,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "is_deleted": False
        }
        cert_id = await mongodb_service.create_certificat(data)
        competences = emp.get("certificats", [])
        competences.append(cert_id)
        await mongodb_service.update_employe(employe_id, {"certificats": competences})

        return {"id": cert_id, "message": "Certificate added"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding certificat to employe: {e}")
        raise HTTPException(status_code=500, detail="Error adding certificate")
