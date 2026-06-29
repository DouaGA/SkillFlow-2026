"""Dashboard router - stats endpoints"""

from fastapi import APIRouter, HTTPException
from ..services import mongodb_service
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/stats")
async def stats_global():
    try:
        db = await mongodb_service.get_db()
        total_demandes = await db.demandes.count_documents({"is_deleted": {"$ne": True}})
        total_sessions = await db.sessions.count_documents({"is_deleted": {"$ne": True}})
        total_formateurs = await db.formateurs.count_documents({"is_deleted": {"$ne": True}})
        total_employes = await db.employes.count_documents({})
        return {
            "total_demandes": total_demandes,
            "total_sessions": total_sessions,
            "total_formateurs": total_formateurs,
            "total_employes": total_employes
        }
    except Exception as e:
        logger.error(f"Error getting global stats: {e}")
        raise HTTPException(status_code=500, detail="Error fetching dashboard stats")


@router.get("/employe/{employe_id}")
async def stats_employe(employe_id: str):
    try:
        db = await mongodb_service.get_db()
        demandes = await mongodb_service.get_demandes_by_employee(employe_id)
        certificats = await mongodb_service.get_certificats_by_employee(employe_id)
        
        # Calculate budget spent
        budget_total = 2000.0  # Default budget
        budget_spent = sum(float(d.get("budget_requested", 0)) for d in demandes if d.get("status") in ["rh_approved", "completed"])
        
        return {
            "total_demandes": len(demandes),
            "completed_demandes": sum(1 for d in demandes if d.get("status") in ["rh_approved", "completed"]),
            "formations_suivies": sum(1 for d in demandes if d.get("status") == "completed"),
            "certifications": len(certificats),
            "budget_restant": budget_total - budget_spent,
            "budget_total": budget_total
        }
    except Exception as e:
        logger.error(f"Error getting employe stats: {e}")
        raise HTTPException(status_code=500, detail="Error fetching employe stats")


@router.get("/manager/{manager_id}")
async def stats_manager(manager_id: str):
    try:
        db = await mongodb_service.get_db()
        pending = await db.demandes.count_documents({"status": "manager_pending", "manager_id": manager_id, "is_deleted": {"$ne": True}})
        return {"pending_approvals": pending}
    except Exception as e:
        logger.error(f"Error getting manager stats: {e}")
        raise HTTPException(status_code=500, detail="Error fetching manager stats")


@router.get("/rh")
async def stats_rh():
    try:
        db = await mongodb_service.get_db()
        pending = await db.demandes.count_documents({"status": "rh_pending", "is_deleted": {"$ne": True}})
        return {"pending_rh_approvals": pending}
    except Exception as e:
        logger.error(f"Error getting rh stats: {e}")
        raise HTTPException(status_code=500, detail="Error fetching rh stats")
