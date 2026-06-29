"""Demandes router - Training request workflow management"""

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum
import logging

from ..services import mongodb_service

logger = logging.getLogger(__name__)

router = APIRouter()


# Enums
class DemandeStatus(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    MANAGER_PENDING = "manager_pending"
    MANAGER_APPROVED = "manager_approved"
    MANAGER_REJECTED = "manager_rejected"
    RH_PENDING = "rh_pending"
    RH_APPROVED = "rh_approved"
    RH_REJECTED = "rh_rejected"
    COMPLETED = "completed"


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


# Pydantic models
class DemandeBase(BaseModel):
    employee_id: str
    formation_id: str
    justification: str
    intended_start_date: Optional[str] = None
    budget_requested: Optional[float] = None


class DemandeCreate(DemandeBase):
    pass


class Demande(DemandeBase):
    id: Optional[str] = None
    status: DemandeStatus = DemandeStatus.DRAFT
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ApprovalBase(BaseModel):
    demande_id: str
    approver_id: str
    approver_role: str  # manager, rh
    comments: Optional[str] = None


class ApprovalCreate(ApprovalBase):
    pass


class Approval(ApprovalBase):
    id: Optional[str] = None
    status: ApprovalStatus = ApprovalStatus.PENDING
    approved_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None


# === DEMANDES ENDPOINTS ===

@router.post("/", response_model=Demande, status_code=201)
async def create_demande(demande: DemandeCreate):
    """
    Create a new training request
    """
    try:
        demande_data = demande.dict()
        demande_data["status"] = DemandeStatus.SUBMITTED
        demande_data["created_at"] = datetime.utcnow().isoformat()
        demande_data["updated_at"] = datetime.utcnow().isoformat()
        
        demande_id = await mongodb_service.create_demande(demande_data)
        
        return {
            **demande.dict(),
            "id": demande_id,
            "status": DemandeStatus.SUBMITTED,
            "created_at": datetime.utcnow()
        }
    except Exception as e:
        logger.error(f"Error creating demande: {e}")
        raise HTTPException(status_code=500, detail="Error creating training request")


@router.get("/{demande_id}", response_model=Demande)
async def get_demande(demande_id: str):
    """
    Get a specific training request
    """
    try:
        demande = await mongodb_service.get_demande(demande_id)
        if not demande:
            raise HTTPException(status_code=404, detail="Training request not found")
        return demande
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting demande: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving training request")


@router.get("/employee/{employee_id}")
async def get_employee_demandes(employee_id: str):
    """
    Get all training requests for an employee
    """
    try:
        demandes = await mongodb_service.get_demandes_by_employee(employee_id)
        return demandes
    except Exception as e:
        logger.error(f"Error getting employee demandes: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving training requests")


@router.get("/status/{status}")
async def get_demandes_by_status(
    status: DemandeStatus,
    skip: int = Query(0),
    limit: int = Query(10)
):
    """
    Get training requests filtered by status
    """
    try:
        demandes = await mongodb_service.get_demandes_by_status(
            status.value,
            skip=skip,
            limit=limit
        )
        return demandes
    except Exception as e:
        logger.error(f"Error getting demandes by status: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving training requests")


@router.put("/{demande_id}", response_model=Demande)
async def update_demande(demande_id: str, update_data: dict):
    """
    Update a training request
    """
    try:
        update_data["updated_at"] = datetime.utcnow().isoformat()
        
        success = await mongodb_service.update_demande(demande_id, update_data)
        if not success:
            raise HTTPException(status_code=404, detail="Training request not found")
        
        demande = await mongodb_service.get_demande(demande_id)
        return demande
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating demande: {e}")
        raise HTTPException(status_code=500, detail="Error updating training request")


# === APPROVAL WORKFLOW ===

@router.post("/{demande_id}/submit-for-approval")
async def submit_for_approval(demande_id: str):
    """
    Submit a training request for manager approval
    """
    try:
        demande = await mongodb_service.get_demande(demande_id)
        if not demande:
            raise HTTPException(status_code=404, detail="Training request not found")
        
        # Update status to pending manager approval
        await mongodb_service.update_demande(
            demande_id,
            {"status": DemandeStatus.MANAGER_PENDING}
        )
        
        updated = await mongodb_service.get_demande(demande_id)
        return updated
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error submitting for approval: {e}")
        raise HTTPException(status_code=500, detail="Error submitting for approval")


@router.post("/{demande_id}/approve")
async def approve_demande(
    demande_id: str,
    approval: ApprovalCreate
):
    """
    Approve a training request (manager or RH)
    """
    try:
        demande = await mongodb_service.get_demande(demande_id)
        if not demande:
            raise HTTPException(status_code=404, detail="Training request not found")
        
        # Create approval record
        approval_data = approval.dict()
        approval_data["status"] = ApprovalStatus.APPROVED
        approval_data["approved_at"] = datetime.utcnow().isoformat()
        
        approval_id = await mongodb_service.create_approval(approval_data)
        
        # Update demande status based on approver role
        if approval.approver_role == "manager":
            new_status = DemandeStatus.MANAGER_APPROVED
        elif approval.approver_role == "rh":
            new_status = DemandeStatus.RH_APPROVED
        else:
            new_status = DemandeStatus.SUBMITTED
        
        await mongodb_service.update_demande(
            demande_id,
            {"status": new_status}
        )
        
        return {
            "id": approval_id,
            "status": "approved",
            "demande_id": demande_id,
            "message": f"Training request approved by {approval.approver_role}"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error approving demande: {e}")
        raise HTTPException(status_code=500, detail="Error approving training request")


@router.post("/{demande_id}/reject")
async def reject_demande(
    demande_id: str,
    approver_id: str,
    approver_role: str,
    reason: str
):
    """
    Reject a training request
    """
    try:
        demande = await mongodb_service.get_demande(demande_id)
        if not demande:
            raise HTTPException(status_code=404, detail="Training request not found")
        
        # Create rejection approval record
        rejection_data = {
            "demande_id": demande_id,
            "approver_id": approver_id,
            "approver_role": approver_role,
            "status": ApprovalStatus.REJECTED,
            "rejection_reason": reason,
            "approved_at": datetime.utcnow().isoformat()
        }
        
        approval_id = await mongodb_service.create_approval(rejection_data)
        
        # Update demande status
        if approver_role == "manager":
            new_status = DemandeStatus.MANAGER_REJECTED
        elif approver_role == "rh":
            new_status = DemandeStatus.RH_REJECTED
        else:
            new_status = DemandeStatus.SUBMITTED
        
        await mongodb_service.update_demande(
            demande_id,
            {"status": new_status}
        )
        
        return {
            "id": approval_id,
            "status": "rejected",
            "demande_id": demande_id,
            "reason": reason,
            "message": f"Training request rejected by {approver_role}"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error rejecting demande: {e}")
        raise HTTPException(status_code=500, detail="Error rejecting training request")


@router.get("/{demande_id}/approvals")
async def get_demande_approvals(demande_id: str):
    """
    Get all approvals for a training request
    """
    try:
        approvals = await mongodb_service.get_approvals_for_demande(demande_id)
        return approvals
    except Exception as e:
        logger.error(f"Error getting approvals: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving approvals")


@router.get("/pending/for-user/{user_id}")
async def get_pending_approvals(user_id: str):
    """
    Get pending approvals for a specific user (manager/RH)
    """
    try:
        approvals = await mongodb_service.get_pending_approvals_for_user(user_id)
        return approvals
    except Exception as e:
        logger.error(f"Error getting pending approvals: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving pending approvals")
