"""Service hybride SharePoint + MongoDB pour données sensibles"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from bson import ObjectId

from . import mongodb_service
from .sharepoint_service import sharepoint

logger = logging.getLogger(__name__)

class HybridFormationService:
    """
    Service hybride :
    - SharePoint : données non sensibles (catalogue, sessions, références)
    - MongoDB : données sensibles (justifications, budgets, décisions)
    """
    
    @staticmethod
    async def create_demande_sensible(
        sharepoint_item_id: str,
        employee_id: str,
        justification: str,
        budget_requested: float,
        ip_address: str = None
    ) -> str:
        """
        Créer UNIQUEMENT les données sensibles dans MongoDB
        L'item SharePoint est créé séparément avec les données non sensibles
        """
        sensitive_data = {
            "demande_sharepoint_id": sharepoint_item_id,
            "employee_id": employee_id,
            "justification": justification,
            "budget_requested": budget_requested,
            "budget_approved": None,
            "commentaire_manager": None,
            "commentaire_rh": None,
            "status_sensible": "pending",  # pending, manager_approved, rh_approved, rejected
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "ip_address": ip_address,
            "is_deleted": False
        }
        
        result = await mongodb_service.db.demandes_sensibles.insert_one(sensitive_data)
        logger.info(f"✅ Données sensibles créées pour demande SharePoint: {sharepoint_item_id}")
        return str(result.inserted_id)
    
    @staticmethod
    async def get_demande_complete(sharepoint_item_id: str) -> Dict[str, Any]:
        """
        Récupérer la demande complète :
        - Données non sensibles depuis SharePoint
        - Données sensibles depuis MongoDB
        """
        # 1. Récupérer depuis SharePoint
        sp_demande = await sharepoint.get_list_item_by_id("DemandesFormation", sharepoint_item_id)
        
        if not sp_demande:
            return None
        
        # 2. Récupérer les données sensibles depuis MongoDB
        sensitive = await mongodb_service.db.demandes_sensibles.find_one(
            {"demande_sharepoint_id": sharepoint_item_id, "is_deleted": False}
        )
        
        # 3. Fusionner (les données sensibles remplacent/ajoutent)
        complete = {
            "id_sharepoint": sharepoint_item_id,
            "titre": sp_demande.get("Titre"),
            "formation": sp_demande.get("Formation"),
            "date_souhaitee": sp_demande.get("DateSouhaitee"),
            "departement": sp_demande.get("Departement"),
            # Données sensibles (seulement si l'utilisateur a les droits)
            "justification": sensitive.get("justification") if sensitive else None,
            "budget_requested": sensitive.get("budget_requested") if sensitive else None,
            "commentaire_manager": sensitive.get("commentaire_manager") if sensitive else None,
            "commentaire_rh": sensitive.get("commentaire_rh") if sensitive else None,
        }
        
        return complete
    
    @staticmethod
    async def add_manager_decision(
        sharepoint_item_id: str,
        manager_email: str,
        decision: str,  # approved, rejected
        commentaire: str
    ) -> bool:
        """
        Ajouter la décision manager (donnée sensible dans MongoDB)
        """
        result = await mongodb_service.db.demandes_sensibles.update_one(
            {"demande_sharepoint_id": sharepoint_item_id},
            {
                "$set": {
                    "commentaire_manager": commentaire,
                    "manager_decision": decision,
                    "manager_email": manager_email,
                    "manager_decision_date": datetime.utcnow().isoformat(),
                    "status_sensible": "manager_approved" if decision == "approved" else "manager_rejected",
                    "updated_at": datetime.utcnow().isoformat()
                }
            }
        )
        
        # Optionnel: Mettre à jour un statut basique dans SharePoint
        if result.modified_count > 0:
            await sharepoint.update_item(
                "DemandesFormation",
                sharepoint_item_id,
                {"Statut": "Approuvée Manager" if decision == "approved" else "Refusée Manager"}
            )
        
        return result.modified_count > 0
    
    @staticmethod
    async def add_rh_decision(
        sharepoint_item_id: str,
        rh_email: str,
        decision: str,
        commentaire: str,
        budget_approved: float = None
    ) -> bool:
        """
        Ajouter la décision RH (donnée sensible dans MongoDB)
        """
        update_data = {
            "commentaire_rh": commentaire,
            "rh_decision": decision,
            "rh_email": rh_email,
            "rh_decision_date": datetime.utcnow().isoformat(),
            "status_sensible": "rh_approved" if decision == "approved" else "rh_rejected",
            "updated_at": datetime.utcnow().isoformat()
        }
        
        if budget_approved is not None:
            update_data["budget_approved"] = budget_approved
        
        result = await mongodb_service.db.demandes_sensibles.update_one(
            {"demande_sharepoint_id": sharepoint_item_id},
            {"$set": update_data}
        )
        
        # Mettre à jour le statut basique dans SharePoint
        if result.modified_count > 0:
            await sharepoint.update_item(
                "DemandesFormation",
                sharepoint_item_id,
                {"Statut": "Approuvée RH" if decision == "approved" else "Refusée RH"}
            )
        
        return result.modified_count > 0

# Instance globale
hybrid_service = HybridFormationService()