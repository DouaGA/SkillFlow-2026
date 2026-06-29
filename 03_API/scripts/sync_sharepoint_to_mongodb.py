"""Script pour synchroniser les listes SharePoint vers MongoDB"""
import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from motor.motor_asyncio import AsyncIOMotorClient
from app.services.sharepoint_service import sharepoint
from app.config import settings
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def sync_all():
    """Synchroniser toutes les listes SharePoint vers MongoDB"""
    
    # Connexion MongoDB
    client = AsyncIOMotorClient(settings.mongodb_url)
    db = client[settings.mongodb_database]
    
    # Connexion SharePoint
    await sharepoint.connect()
    
    try:
        # 1. SYNC CATALOGUE FORMATIONS
        logger.info("📚 Synchronisation des formations...")
        sp_formations = await sharepoint.get_list_items("CatalogueFormations")
        formations_count = 0
        
        for sp_f in sp_formations:
            formation_data = {
                "title": sp_f.get("Titre", sp_f.get("Title", "")),
                "description": sp_f.get("Description", ""),
                "duration": int(sp_f.get("DureeJours", 1) or 1) * 8,
                "level": sp_f.get("Niveau", "Débutant").lower(),
                "provider": "Alight",
                "cost": float(sp_f.get("Prix", 0) or 0),
                "code": sp_f.get("Code", ""),
                "domaine": sp_f.get("Domaine", "Technique"),
                "skills": [],
                "actif": sp_f.get("Actif", True),
                "sharepoint_id": sp_f.get("Id", sp_f.get("ID")),
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
                "is_deleted": False
            }
            
            await db.formations.update_one(
                {"code": formation_data["code"]} if formation_data["code"] else {"sharepoint_id": formation_data["sharepoint_id"]},
                {"$set": formation_data},
                upsert=True
            )
            formations_count += 1
        
        logger.info(f"✅ {formations_count} formations synchronisées")
        
        # 2. SYNC DEMANDES
        logger.info("📝 Synchronisation des demandes...")
        sp_demandes = await sharepoint.get_list_items("DemandesFormation")
        demandes_count = 0
        
        for sp_d in sp_demandes:
            # Chercher l'employé correspondant
            manager_email = sp_d.get("ManagerEmail", "")
            employe = await db.employes.find_one({"email": manager_email})
            
            # Chercher la formation correspondante
            formation_title = sp_d.get("Formation", sp_d.get("Title", ""))
            formation = await db.formations.find_one({"title": formation_title})
            
            demande_data = {
                "employee_id": str(employe["_id"]) if employe else None,
                "employee_email": manager_email,
                "employee_name": sp_d.get("ManagerNom", ""),
                "formation_id": str(formation["_id"]) if formation else None,
                "formation_title": formation_title,
                "justification": sp_d.get("Justification", ""),
                "intended_start_date": sp_d.get("DateSouhaitee", ""),
                "budget_requested": float(sp_d.get("Budget", 0) or 0),
                "status": map_sharepoint_status(sp_d.get("Statut", "Soumise")),
                "sharepoint_id": sp_d.get("Id", sp_d.get("ID")),
                "created_at": sp_d.get("Created", datetime.utcnow().isoformat()),
                "updated_at": datetime.utcnow().isoformat(),
                "is_deleted": False
            }
            
            await db.demandes.update_one(
                {"sharepoint_id": demande_data["sharepoint_id"]},
                {"$set": demande_data},
                upsert=True
            )
            demandes_count += 1
        
        logger.info(f"✅ {demandes_count} demandes synchronisées")
        
        # 3. SYNC SESSIONS
        logger.info("📅 Synchronisation des sessions...")
        sp_sessions = await sharepoint.get_list_items("Sessions")
        sessions_count = 0
        
        for sp_s in sp_sessions:
            session_data = {
                "title": sp_s.get("Titre", ""),
                "formation_id": sp_s.get("FormationId", ""),
                "formateur_id": sp_s.get("FormateurId", ""),
                "date": sp_s.get("DateDebut", ""),
                "date_fin": sp_s.get("DateFin", ""),
                "heure_debut": sp_s.get("HeureDebut", ""),
                "heure_fin": sp_s.get("HeureFin", ""),
                "location": sp_s.get("Salle", ""),
                "capacity": int(sp_s.get("PlacesMax", 20) or 20),
                "attendees": [],
                "status": "scheduled",
                "sharepoint_id": sp_s.get("Id", sp_s.get("ID")),
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
                "is_deleted": False
            }
            
            await db.sessions.update_one(
                {"sharepoint_id": session_data["sharepoint_id"]},
                {"$set": session_data},
                upsert=True
            )
            sessions_count += 1
        
        logger.info(f"✅ {sessions_count} sessions synchronisées")
        
        # 4. SYNC EMPLOYES
        logger.info("👥 Synchronisation des employés...")
        sp_employes = await sharepoint.get_list_items("Employes")
        employes_count = 0
        
        for sp_e in sp_employes:
            employe_data = {
                "name": sp_e.get("Titre", sp_e.get("Title", "")),
                "email": sp_e.get("Email", ""),
                "department": sp_e.get("Departement", ""),
                "competences": [],
                "role": "employee",
                "sharepoint_id": sp_e.get("Id", sp_e.get("ID")),
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
                "is_deleted": False
            }
            
            if employe_data["email"]:
                await db.employes.update_one(
                    {"email": employe_data["email"]},
                    {"$set": employe_data},
                    upsert=True
                )
                employes_count += 1
        
        logger.info(f"✅ {employes_count} employés synchronisés")
        
        # 5. AFFICHER LES STATISTIQUES
        logger.info("\n📊 STATISTIQUES FINALES:")
        logger.info(f"   Formations: {await db.formations.count_documents({})}")
        logger.info(f"   Demandes: {await db.demandes_sensibles.count_documents({})}")
        logger.info(f"   Sessions: {await db.sessions.count_documents({})}")
        logger.info(f"   Employés: {await db.employes.count_documents({})}")
        logger.info(f"   Certificats: {await db.certificats.count_documents({})}")
        logger.info(f"   Formateurs: {await db.formateurs.count_documents({})}")
        
    except Exception as e:
        logger.error(f"❌ Erreur lors de la synchronisation: {e}")
    finally:
        await sharepoint.disconnect()
        client.close()

def map_sharepoint_status(statut: str) -> str:
    """Mapper les statuts SharePoint vers les statuts MongoDB"""
    status_map = {
        "Soumise": "submitted",
        "En attente manager": "manager_pending",
        "Approuvée manager": "manager_approved",
        "En attente RH": "rh_pending",
        "Approuvée RH": "rh_approved",
        "Refusée": "rejected",
        "Validée": "completed"
    }
    return status_map.get(statut, "submitted")

if __name__ == "__main__":
    asyncio.run(sync_all())