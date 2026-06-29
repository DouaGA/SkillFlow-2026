# app/main_no_auth.py - Version stable et simplifiée
from fastapi import FastAPI, HTTPException, Request, UploadFile, File, Form, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Any, Dict
from datetime import datetime
import logging
import traceback
import tempfile
import subprocess
import json
import os

# =============================================================
# CORRECTION POUR L'INCOMPATIBILITÉ motor/pymongo
# =============================================================
import pymongo.cursor
if not hasattr(pymongo.cursor, '_QUERY_OPTIONS'):
    pymongo.cursor._QUERY_OPTIONS = None

from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId

# Configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# =============================================================
# MODÈLES PYDANTIC SIMPLIFIÉS
# =============================================================
class FormationCreate(BaseModel):
    title: str
    description: str
    duration: int
    level: str
    provider: str
    cost: Optional[float] = None
    skills: List[str] = []
    code: Optional[str] = None
    domaine: Optional[str] = None

class EmployeCreate(BaseModel):
    name: str
    email: str
    department: Optional[str] = None
    competences: List[str] = []

class DemandeCreate(BaseModel):
    employee_id: str
    formation_id: str
    justification: str
    intended_start_date: Optional[str] = None
    budget_requested: Optional[float] = None
    employee_email: Optional[str] = None
    employee_name: Optional[str] = None
    formation_title: Optional[str] = None

class ChatbotQuestion(BaseModel):
    question: str
    user_id: Optional[str] = None
    context: Optional[str] = None

class ChatbotResponse(BaseModel):
    question: str
    answer: str
    confidence: float
    model_used: str = "skillflow-local"

# =============================================================
# CRÉATION DE L'APPLICATION
# =============================================================
app = FastAPI(title="SkillFlow API", version="1.0.0")

# CORS - Configuration ouverte pour le développement
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration MongoDB
MONGODB_URL = "mongodb://localhost:27017"
MONGODB_DB = "skillflow_db"

client = None
db = None

# Middleware pour logs et PNA (Private Network Access)
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"📥 {request.method} {request.url.path}")
    
    if request.method == "OPTIONS":
        response = await call_next(request)
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Private-Network"] = "true"
        return response
        
    response = await call_next(request)
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Private-Network"] = "true"
    return response

# =============================================================
# STARTUP / SHUTDOWN
# =============================================================
@app.on_event("startup")
async def startup_db_client():
    global client, db
    try:
        client = AsyncIOMotorClient(MONGODB_URL)
        db = client[MONGODB_DB]
        await client.admin.command('ping')
        logger.info(f"✅ MongoDB connecté à {MONGODB_DB}")
        
        # Vérifier les collections
        collections = await db.list_collection_names()
        logger.info(f"📚 Collections: {collections}")
        
    except Exception as e:
        logger.error(f"❌ Erreur MongoDB: {e}")

@app.on_event("shutdown")
async def shutdown_db_client():
    global client
    if client:
        client.close()
        logger.info("✅ MongoDB déconnecté")

# =============================================================
# ENDPOINTS DE BASE (LES PLUS SIMPLES POUR TESTER)
# =============================================================

@app.get("/")
async def root():
    return {"message": "SkillFlow API", "status": "running", "version": "1.0.0"}

@app.get("/health")
async def health():
    """Endpoint de santé - Correction truth value testing"""
    try:
        collections_count = {}
        # CORRECTION: Utiliser 'is not None' au lieu de 'if db:'
        if db is not None:
            for name in await db.list_collection_names():
                try:
                    collections_count[name] = await db[name].count_documents({})
                except:
                    collections_count[name] = -1
        
        return {
            "status": "healthy",
            "mongodb": db is not None,
            "collections": collections_count,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Erreur dans health: {e}")
        return {
            "status": "error",
            "error": str(e),
            "mongodb": db is not None
        }

# =============================================================
# FORMATIONS ENDPOINTS
# =============================================================

@app.get("/api/v1/formations")
async def get_formations():
    """Lister toutes les formations"""
    try:
        if db is None:
            return []
        
        formations = []
        cursor = db.formations.find().limit(100)
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            formations.append(doc)
        
        logger.info(f"✅ {len(formations)} formations récupérées")
        return formations
    except Exception as e:
        logger.error(f"❌ Erreur get_formations: {e}")
        logger.error(traceback.format_exc())
        return []  # Retourne [] au lieu de 500 pour éviter l'erreur

@app.post("/api/v1/formations")
async def create_formation(formation: FormationCreate):
    """Créer une nouvelle formation"""
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="MongoDB not connected")
        
        now = datetime.now().isoformat()
        formation_dict = formation.model_dump()
        formation_dict["created_at"] = now
        formation_dict["updated_at"] = now
        formation_dict["actif"] = True
        
        if not formation_dict.get("code"):
            formation_dict["code"] = formation_dict["title"][:10].upper().replace(" ", "-")
        
        result = await db.formations.insert_one(formation_dict)
        formation_dict["id"] = str(result.inserted_id)
        
        return formation_dict
    except Exception as e:
        logger.error(f"❌ Erreur create_formation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/formations/sync/sharepoint")
async def sync_formations_sharepoint(request: Request):
    """Synchroniser les formations depuis SharePoint vers MongoDB (utilise le token du Front)"""
    try:
        from app.services.sharepoint_service import sharepoint
        
        # Récupérer le token depuis le header Authorization si présent
        auth_header = request.headers.get("Authorization")
        token = auth_header.split(" ")[1] if auth_header and " " in auth_header else None
        
        items = await sharepoint.get_list_items("CatalogueFormations", token=token)
        
        count = 0
        for item in items:
            doc = {
                "title": item.get("Titre") or item.get("Title"),
                "description": item.get("Description"),
                "duration": item.get("DureeJours", 0) * 8,
                "level": item.get("Niveau"),
                "cost": item.get("Prix"),
                "provider": "SharePoint Sync",
                "actif": True,
                "updated_at": datetime.now().isoformat()
            }
            await db.formations.update_one({"title": doc["title"]}, {"$set": doc}, upsert=True)
            count += 1
            
        return {"status": "success", "synced": count}
    except Exception as e:
        logger.error(f"❌ Erreur sync_formations: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================
# EMPLOYÉS ENDPOINTS
# =============================================================

@app.get("/api/v1/employes")
async def get_employes():
    """Lister tous les employés"""
    try:
        if db is None:
            return []
        
        employes = []
        cursor = db.employes.find().limit(100)
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            employes.append(doc)
        
        return employes
    except Exception as e:
        logger.error(f"❌ Erreur get_employes: {e}")
        return []

@app.post("/api/v1/employes")
async def create_employe(employe: EmployeCreate):
    """Créer un nouvel employé"""
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="MongoDB not connected")
        
        now = datetime.now().isoformat()
        employe_dict = employe.model_dump()
        employe_dict["created_at"] = now
        employe_dict["updated_at"] = now
        
        existing = await db.employes.find_one({"email": employe_dict["email"]})
        if existing:
            raise HTTPException(status_code=400, detail="Email already exists")
        
        result = await db.employes.insert_one(employe_dict)
        employe_dict["id"] = str(result.inserted_id)
        
        return employe_dict
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erreur create_employe: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/employes/email/{email}")
async def get_employe_by_email(email: str):
    """Récupérer un employé par email"""
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="MongoDB not connected")
        
        employe = await db.employes.find_one({"email": email})
        if not employe:
            raise HTTPException(status_code=404, detail="Employé non trouvé")
        
        employe["id"] = str(employe.pop("_id"))
        return employe
    except HTTPException:
        raise
    except Exception as e:
        return employe["id"]
        return employe
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erreur get_employe_by_email: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/employes/sync/sharepoint")
async def sync_employes_sharepoint():
    """Synchroniser les employés depuis SharePoint vers MongoDB"""
    try:
        from app.services.sharepoint_service import sharepoint
        items = await sharepoint.get_list_items("Employes")
        
        count = 0
        for item in items:
            doc = {
                "name": item.get("Title"),
                "email": item.get("Email"),
                "department": item.get("Departement"),
                "updated_at": datetime.now().isoformat()
            }
            if doc["email"]:
                await db.employes.update_one(
                    {"email": doc["email"]},
                    {"$set": doc},
                    upsert=True
                )
                count += 1
                
        return {"status": "success", "synced": count}
    except Exception as e:
        logger.error(f"❌ Erreur sync_employes: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================
# DEMANDES ENDPOINTS (utilise demandes_sensibles)
# =============================================================

@app.get("/api/v1/demandes")
async def get_demandes():
    """Lister toutes les demandes sensibles"""
    try:
        if db is None:
            return []
        
        demandes = []
        cursor = db.demandes_sensibles.find().limit(100)
        async for doc in cursor:
            demandes.append({
                "id": str(doc.get("_id")),
                "sharepoint_id": doc.get("demande_sharepoint_id"),
                "employee_id": doc.get("employee_id"),
                "status": doc.get("status", doc.get("status_sensible", "pending")),
                "created_at": doc.get("created_at"),
                "formation_id": doc.get("formation_id"),
                "formation_title": doc.get("formation_title", "Formation"),
                "intended_start_date": doc.get("intended_start_date", ""),
                "justification": doc.get("justification", ""),
                "budget_requested": doc.get("budget_requested", 0),
                "employee_email": doc.get("employee_email", doc.get("employee_id", "")),
                "employee_name": doc.get("employee_name", "Utilisateur")
            })
        
        return demandes
    except Exception as e:
        logger.error(f"❌ Erreur get_demandes: {e}")
        return []

@app.post("/api/v1/demandes")
async def create_demande(demande: DemandeCreate):
    """Créer une demande de formation"""
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="MongoDB not connected")
        
        now = datetime.now().isoformat()
        demande_dict = demande.model_dump()
        demande_dict["created_at"] = now
        demande_dict["updated_at"] = now
        demande_dict["status"] = "En attente"
        
        result = await db.demandes_sensibles.insert_one(demande_dict)
        demande_dict["id"] = str(result.inserted_id)
        
        logger.info(f"✅ Demande créée")
        return demande_dict
    except Exception as e:
        logger.error(f"❌ Erreur create_demande: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================
# LOGS D'ACCÈS ENDPOINTS
# =============================================================

@app.get("/api/v1/logs/acces")
async def get_logs():
    """Lister les logs d'accès"""
    try:
        if db is None: return []
        logs = []
        cursor = db.logs_acces.find().sort("timestamp", -1).limit(100)
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            logs.append(doc)
        return logs
    except Exception as e:
        logger.error(f"❌ Erreur get_logs: {e}")
        return []

@app.post("/api/v1/logs/acces")
async def create_log(log_data: dict):
    """Créer un log d'accès"""
    try:
        if db is None: return {"status": "error"}
        log_data["timestamp"] = datetime.now().isoformat()
        await db.logs_acces.insert_one(log_data)
        return {"status": "success"}
    except Exception as e:
        logger.error(f"❌ Erreur create_log: {e}")
        return {"status": "error"}

# =============================================================
# SESSIONS ENDPOINTS
# =============================================================

@app.get("/api/v1/sessions")
async def get_sessions():
    """Lister toutes les sessions"""
    try:
        if db is None:
            return []
        
        sessions = []
        cursor = db.sessions.find().limit(100)
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            sessions.append(doc)
        
        return sessions
    except Exception as e:
        logger.error(f"❌ Erreur get_sessions: {e}")
        return []

# =============================================================
# FORMATEURS ENDPOINTS
# =============================================================

@app.get("/api/v1/formateurs")
async def get_formateurs():
    """Lister tous les formateurs"""
    try:
        if db is None:
            return []
        
        formateurs = []
        cursor = db.formateurs.find().limit(100)
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            formateurs.append(doc)
        
        return formateurs
    except Exception as e:
        logger.error(f"❌ Erreur get_formateurs: {e}")
        return []

# =============================================================
# CERTIFICATS ENDPOINTS
# =============================================================

@app.get("/api/v1/certificats")
async def get_certificats():
    """Lister tous les certificats"""
    try:
        if db is None:
            return []
        
        certificats = []
        cursor = db.certificats.find().limit(100)
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            certificats.append(doc)
        
        return certificats
    except Exception as e:
        logger.error(f"❌ Erreur get_certificats: {e}")
        return []

# =============================================================
# CHATBOT ENDPOINTS
# =============================================================

@app.post("/api/v1/chatbot/ask", response_model=ChatbotResponse)
async def ask_chatbot(question: ChatbotQuestion):
    """Question au chatbot"""
    try:
        answer = f"Réponse à: {question.question}. Base MongoDB connectée: {db is not None}"
        return ChatbotResponse(
            question=question.question,
            answer=answer,
            confidence=0.95,
            model_used="skillflow-local"
        )
    except Exception as e:
        logger.error(f"❌ Erreur chatbot: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================
# DASHBOARD ENDPOINTS
# =============================================================

@app.get("/api/v1/dashboard/stats")
async def get_stats():
    """Statistiques globales"""
    try:
        if db is None:
            return {"total_formations": 0, "total_employes": 0, "total_demandes": 0}
        
        formations_count = await db.formations.count_documents({})
        employes_count = await db.employes.count_documents({})
        demandes_count = await db.demandes_sensibles.count_documents({})
        
        return {
            "total_formations": formations_count,
            "total_employes": employes_count,
            "total_demandes": demandes_count,
        }
    except Exception as e:
        logger.error(f"❌ Erreur get_stats: {e}")
        return {"error": str(e)}

# =============================================================
# CERTIFICATS ENDPOINTS
# =============================================================

@app.get("/api/v1/certificats/employe/{employe_id}")
async def get_certificats(employe_id: str):
    """Récupérer les certificats d'un employé"""
    try:
        if db is None: return []
        employe = await db.employes.find_one({"_id": ObjectId(employe_id)})
        if not employe:
            return []
        return employe.get("certifications", [])
    except Exception as e:
        logger.error(f"❌ Erreur get_certificats: {e}")
        return []

@app.post("/api/v1/certificats/upload")
async def upload_certificat(
    email: str = Form(...),
    file: UploadFile = File(...)
):
    """Upload et analyse OCR d'un certificat"""
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="Base de données non connectée")
            
        # 1. Sauvegarder le fichier temporairement
        fd, temp_path = tempfile.mkstemp(suffix=os.path.splitext(file.filename)[1])
        open(fd, 'wb').write(await file.read())
        
        # 2. Appeler l'analyseur OCR (Script Python séparé)
        python_exe = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\venv_main\Scripts\python.exe"
        script_path = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\M3_ANALYSE\run_ocr_cli.py"
        
        logger.info(f"🚀 Lancement OCR sur {temp_path}")
        result = subprocess.run([python_exe, script_path, temp_path], capture_output=True, text=True)
        
        # Nettoyer le fichier temp
        try: os.unlink(temp_path)
        except: pass
        
        if result.returncode != 0:
            logger.error(f"❌ Erreur OCR: {result.stderr}")
            raise HTTPException(status_code=500, detail="L'analyse OCR a échoué")
            
        # 3. Parser le JSON renvoyé par le script
        stdout = result.stdout
        if "---CERTIFICAT_JSON_START---" not in stdout:
            logger.error(f"❌ Output inattendu OCR: {stdout}")
            raise HTTPException(status_code=500, detail="Format OCR inattendu")
            
        json_str = stdout.split("---CERTIFICAT_JSON_START---")[1].split("---CERTIFICAT_JSON_END---")[0].strip()
        data = json.loads(json_str)
        
        if not data.get("success"):
            return {"status": "error", "message": data.get("erreur", "Erreur OCR inconnue")}
            
        infos = data.get("informations", {})
        
        # 4. Mettre à jour l'employé dans MongoDB
        nouvelle_certif = {
            "id": str(ObjectId()),
            "titre": infos.get("formation") or ("Formation " + (infos.get("organisme") or "Inconnue")),
            "organisme": infos.get("organisme") or "Organisme non détecté",
            "date": infos.get("date_obtention") or datetime.now().strftime("%Y-%m-%d"),
            "statut": "Obtenue"
        }
        
        nouveaux_skills = infos.get("competences", [])
        
        update_query = {"$push": {"certifications": nouvelle_certif}}
        if nouveaux_skills:
            update_query["$addToSet"] = {"competences": {"$each": nouveaux_skills}}
            
        update_result = await db.employes.update_one(
            {"email": email},
            update_query
        )
        
        return {
            "status": "success",
            "certification": nouvelle_certif,
            "competences_ajoutees": nouveaux_skills,
            "modified": update_result.modified_count > 0,
            "raw_ocr": infos
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur upload_certificat: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================
# MISSING SPFx ENDPOINTS - Added for compatibility
# =============================================================

@app.get("/api/v1/certificats/employee/{employe_id}")
async def get_certificats_employee(employe_id: str):
    """Récupérer les certificats d'un employé (alias for employe endpoint)"""
    try:
        if db is None:
            return []
        employe = await db.employes.find_one({"_id": ObjectId(employe_id)})
        if not employe:
            return []
        return employe.get("certifications", [])
    except Exception as e:
        logger.error(f"❌ Erreur get_certificats_employee: {e}")
        return []

@app.get("/api/v1/dashboard/employe/{employe_id}")
async def get_employe_dashboard(employe_id: str):
    """Récupérer le dashboard d'un employé"""
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="Base de données non connectée")
        
        # Get employe data
        employe = await db.employes.find_one({"_id": ObjectId(employe_id)})
        if not employe:
            raise HTTPException(status_code=404, detail="Employé non trouvé")
        
        employe["id"] = str(employe.pop("_id"))
        
        # Get demandes for this employe
        demandes = []
        cursor = db.demandes_sensibles.find({"employee_email": employe.get("email", "")})
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            demandes.append(doc)
        
        # Get formations count
        formations_count = await db.formations.count_documents({})
        
        # Get certificats/certifications
        certifications = employe.get("certifications", [])
        
        return {
            "employe": employe,
            "demandes": demandes,
            "demandes_count": len(demandes),
            "formations_count": formations_count,
            "certifications": certifications,
            "certifications_count": len(certifications)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erreur get_employe_dashboard: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
@app.post("/api/v1/demo/populate")
async def populate_demo_data():
    """Populate formations and demandes with demo data for testing"""
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="Base de données non connectée")
        
        # Demo formations
        demo_formations = [
            {
                'title': 'Python Avancé',
                'code': 'PYA001',
                'description': 'Formation avancée en Python avec FastAPI et asyncio',
                'domain': 'Programmation',
                'level': 'Avancé',
                'duration': 40,
                'price': 1500,
                'active': True,
                'synced_from_sharepoint': False
            },
            {
                'title': 'Gestion de Projet Agile',
                'code': 'GPA002',
                'description': 'Certification Scrum Master - 2 jours',
                'domain': 'Management',
                'level': 'Intermédiaire',
                'duration': 16,
                'price': 800,
                'active': True,
                'synced_from_sharepoint': False
            },
            {
                'title': 'Machine Learning avec TensorFlow',
                'code': 'ML003',
                'description': 'Deep learning et réseaux de neurones',
                'domain': 'IA',
                'level': 'Avancé',
                'duration': 60,
                'price': 2500,
                'active': True,
                'synced_from_sharepoint': False
            }
        ]
        
        # Demo demandes for d.galai
        demo_demandes = [
            {
                'title': 'Demande Python Avancé',
                'formation': 'Python Avancé',
                'date_souhaitee': '2026-05-15',
                'justification': 'Amélioration des compétences en backend FastAPI',
                'status': 'Soumise',
                'manager_email': 'manager@yml6b.onmicrosoft.com',
                'manager_name': 'John Manager',
                'department': 'IT',
                'employee_email': 'd.galai@yml6b.onmicrosoft.com',
                'synced_from_sharepoint': False
            },
            {
                'title': 'Demande Machine Learning',
                'formation': 'Machine Learning avec TensorFlow',
                'date_souhaitee': '2026-06-01',
                'justification': 'Projet OCR nécessite ML advanced',
                'status': 'Approuvée',
                'manager_email': 'manager@yml6b.onmicrosoft.com',
                'manager_name': 'John Manager',
                'department': 'IT',
                'employee_email': 'd.galai@yml6b.onmicrosoft.com',
                'synced_from_sharepoint': False
            }
        ]
        
        # Insert formations
        await db.formations.delete_many({})
        formations_result = await db.formations.insert_many(demo_formations)
        logger.info(f"✅ Inserted {len(formations_result.inserted_ids)} demo formations")
        
        # Insert demandes
        await db.demandes_sensibles.delete_many({})
        demandes_result = await db.demandes_sensibles.insert_many(demo_demandes)
        logger.info(f"✅ Inserted {len(demandes_result.inserted_ids)} demo demandes")
        
        return {
            "status": "success",
            "formations_inserted": len(formations_result.inserted_ids),
            "demandes_inserted": len(demandes_result.inserted_ids),
            "message": "Demo data populated successfully"
        }
        
    except Exception as e:
        logger.error(f"❌ Error populating demo data: {e}")
        raise HTTPException(status_code=500, detail=str(e))
# =============================================================
# POINT D'ENTRÉE
# =============================================================
if __name__ == "__main__":
    import uvicorn
    print("🚀 Démarrage du serveur SkillFlow API sur http://localhost:8000")
    # SSL désactivé pour développement - frontend et backend communiquent en HTTP
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        # ssl_keyfile="./key.pem",  # Commenté - HTTP simple en dev
        # ssl_certfile="./cert.pem",  # Commenté - HTTP simple en dev
        log_level="info"
    )

# =============================================================
# SHAREPOINT SYNC ENDPOINT
# =============================================================

class SharePointCredentials(BaseModel):
    password: str

@app.post("/api/v1/sync-sharepoint")
async def sync_sharepoint(creds: SharePointCredentials):
    """Synchronize formations and demandes from SharePoint"""
    try:
        import requests
        from requests.auth import HTTPBasicAuth
        from datetime import datetime
        
        if db is None:
            raise HTTPException(status_code=500, detail="Base de données non connectée")
        
        sharepoint_url = "https://yml6b.sharepoint.com/sites/SkillFlow"
        username = "d.galai@yml6b.onmicrosoft.com"
        password = creds.password
        
        logger.info(f"🔄 Syncing SharePoint data...")
        
        # 1. Sync CatalogueFormations
        logger.info(f"📥 Fetching CatalogueFormations...")
        try:
            formations_url = f"{sharepoint_url}/_api/web/lists/getbytitle('CatalogueFormations')/items"
            resp = requests.get(
                formations_url,
                headers={'Accept': 'application/json'},
                auth=HTTPBasicAuth(username, password),
                verify=False,
                timeout=15
            )
            
            if resp.status_code == 200:
                data = resp.json()
                items = data.get('value', [])
                
                # Clear and insert
                await db.formations.delete_many({})
                if items:
                    formations_docs = []
                    for item in items:
                        doc = {
                            'title': item.get('Title', ''),
                            'code': item.get('Code', ''),
                            'description': item.get('Description', ''),
                            'domain': item.get('Domaine', ''),
                            'level': item.get('Niveau', ''),
                            'duration': item.get('DureJours', 0),
                            'price': item.get('Prix', 0),
                            'active': item.get('Actif', True),
                            'synced_from_sharepoint': True,
                            'sync_date': datetime.now()
                        }
                        formations_docs.append(doc)
                    
                    result = await db.formations.insert_many(formations_docs)
                    logger.info(f"✅ Synced {len(result.inserted_ids)} formations")
            else:
                logger.error(f"❌ SharePoint error {resp.status_code}: {resp.text[:200]}")
                
        except Exception as e:
            logger.error(f"❌ Error syncing formations: {e}")
        
        # 2. Sync DemandesFormation
        logger.info(f"📥 Fetching DemandesFormation...")
        try:
            demandes_url = f"{sharepoint_url}/_api/web/lists/getbytitle('DemandesFormation')/items"
            resp = requests.get(
                demandes_url,
                headers={'Accept': 'application/json'},
                auth=HTTPBasicAuth(username, password),
                verify=False,
                timeout=15
            )
            
            if resp.status_code == 200:
                data = resp.json()
                items = data.get('value', [])
                
                # Clear and insert
                await db.demandes_sensibles.delete_many({})
                if items:
                    demandes_docs = []
                    for item in items:
                        doc = {
                            'title': item.get('Title', ''),
                            'formation': item.get('Formation', ''),
                            'date_souhaitee': item.get('DateSouhaitee', ''),
                            'justification': item.get('Justification', ''),
                            'status': item.get('Statut', 'Soumise'),
                            'manager_email': item.get('ManagerEmail', ''),
                            'manager_name': item.get('ManagerNom', ''),
                            'department': item.get('Department', ''),
                            'synced_from_sharepoint': True,
                            'sync_date': datetime.now()
                        }
                        demandes_docs.append(doc)
                    
                    result = await db.demandes_sensibles.insert_many(demandes_docs)
                    logger.info(f"✅ Synced {len(result.inserted_ids)} demandes")
            else:
                logger.error(f"❌ SharePoint error {resp.status_code}: {resp.text[:200]}")
                
        except Exception as e:
            logger.error(f"❌ Error syncing demandes: {e}")
        
        # Check final counts
        formations_count = await db.formations.count_documents({})
        demandes_count = await db.demandes_sensibles.count_documents({})
        
        return {
            "status": "success",
            "formations_synced": formations_count,
            "demandes_synced": demandes_count,
            "message": f"Synced {formations_count} formations and {demandes_count} demandes"
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur sync_sharepoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================
# SYNC API ENDPOINTS - SYNCHRONISATION CENTRALISÉE
# =============================================================

@app.post("/api/v1/demandes/create")
async def create_demande_with_sync(demande: DemandeCreate):
    """
    Créer une demande et synchroniser automatiquement vers SharePoint
    Tout passe par le backend API
    """
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="Base de données non connectée")
        
        # 1. Créer en MongoDB
        demande_doc = {
            "title": demande.employee_name or "Sans titre",
            "employee_email": demande.employee_email,
            "employee_id": demande.employee_id,
            "formation": demande.formation_title or f"Formation {demande.formation_id}",
            "formation_id": demande.formation_id,
            "justification": demande.justification,
            "date_souhaitee": demande.intended_start_date or datetime.now().isoformat(),
            "status": "Soumise",
            "budget_requested": demande.budget_requested,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "synced_to_sharepoint": False
        }
        
        result = await db.demandes_sensibles.insert_one(demande_doc)
        demande_doc["_id"] = str(result.inserted_id)
        
        logger.info(f"✓ Demande créée en MongoDB: {result.inserted_id}")
        
        # 2. Synchroniser vers SharePoint (asynchrone, non-bloquant)
        try:
            from app.sharepoint_sync import sharepoint_client
            
            if sharepoint_client.access_token or sharepoint_client.authenticate_app():
                success = sharepoint_client.sync_demande_to_sharepoint(demande_doc)
                
                if success:
                    # Marquer comme synchronisée
                    await db.demandes_sensibles.update_one(
                        {"_id": result.inserted_id},
                        {"$set": {"synced_to_sharepoint": True, "synced_at": datetime.now()}}
                    )
                    logger.info(f"✓ Demande synchronisée vers SharePoint")
        except Exception as e:
            logger.warning(f"⚠ Erreur sync SharePoint: {e} - Demande gardée en MongoDB")
        
        # 3. Notifier les clients WebSocket
        try:
            from app.websocket_manager import manager
            await manager.notify_demande_created(demande_doc)
        except Exception as e:
            logger.warning(f"⚠ Erreur WebSocket: {e}")
        
        return {
            "status": "success",
            "demande_id": str(result.inserted_id),
            "message": "Demande créée et synchronisée",
            "data": demande_doc
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur create_demande: {e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/formations/create")
async def create_formation_with_sync(formation: FormationCreate):
    """
    Créer une formation et synchroniser automatiquement vers SharePoint
    """
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="Base de données non connectée")
        
        # 1. Créer en MongoDB
        formation_doc = {
            "title": formation.title,
            "description": formation.description,
            "domain": formation.domaine or "Général",
            "level": formation.level,
            "duration": formation.duration,
            "price": formation.cost or 0,
            "provider": formation.provider,
            "code": formation.code,
            "skills": formation.skills,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "synced_to_sharepoint": False
        }
        
        result = await db.formations.insert_one(formation_doc)
        formation_doc["_id"] = str(result.inserted_id)
        
        logger.info(f"✓ Formation créée en MongoDB: {result.inserted_id}")
        
        # 2. Synchroniser vers SharePoint (asynchrone)
        try:
            from app.sharepoint_sync import sharepoint_client
            
            if sharepoint_client.access_token or sharepoint_client.authenticate_app():
                success = sharepoint_client.sync_formation_to_sharepoint(formation_doc)
                
                if success:
                    await db.formations.update_one(
                        {"_id": result.inserted_id},
                        {"$set": {"synced_to_sharepoint": True, "synced_at": datetime.now()}}
                    )
                    logger.info(f"✓ Formation synchronisée vers SharePoint")
        except Exception as e:
            logger.warning(f"⚠ Erreur sync SharePoint: {e}")
        
        # 3. Notifier les clients WebSocket
        try:
            from app.websocket_manager import manager
            await manager.notify_formation_created(formation_doc)
        except Exception as e:
            logger.warning(f"⚠ Erreur WebSocket: {e}")
        
        return {
            "status": "success",
            "formation_id": str(result.inserted_id),
            "message": "Formation créée et synchronisée",
            "data": formation_doc
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur create_formation: {e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/demandes/{demande_id}/update")
async def update_demande_with_sync(demande_id: str, updates: dict):
    """
    Mettre à jour une demande et synchroniser vers SharePoint
    """
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="Base de données non connectée")
        
        # Convertir ID
        try:
            doc_id = ObjectId(demande_id)
        except:
            doc_id = demande_id
        
        # 1. Mettre à jour en MongoDB
        update_data = {**updates, "updated_at": datetime.now()}
        
        result = await db.demandes_sensibles.find_one_and_update(
            {"_id": doc_id},
            {"$set": update_data},
            return_document=True
        )
        
        if not result:
            raise HTTPException(status_code=404, detail="Demande non trouvée")
        
        logger.info(f"✓ Demande mise à jour en MongoDB: {demande_id}")
        
        # 2. Synchroniser vers SharePoint (asynchrone)
        try:
            from app.sharepoint_sync import sharepoint_client
            
            if sharepoint_client.access_token or sharepoint_client.authenticate_app():
                result["_id"] = str(result.get("_id"))
                success = sharepoint_client.sync_demande_to_sharepoint(result)
                
                if success:
                    logger.info(f"✓ Demande mise à jour et synchronisée vers SharePoint")
        except Exception as e:
            logger.warning(f"⚠ Erreur sync SharePoint: {e}")
        
        # 3. Notifier les clients WebSocket
        try:
            from app.websocket_manager import manager
            await manager.notify_demande_updated(demande_id, updates)
        except Exception as e:
            logger.warning(f"⚠ Erreur WebSocket: {e}")
        
        return {
            "status": "success",
            "message": "Demande mise à jour et synchronisée",
            "data": result
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur update_demande: {e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/sync/pull-sharepoint")
async def pull_sharepoint_data():
    """
    Récupérer les données depuis SharePoint et les fusionner avec MongoDB
    GET pour récupérer, sync bidirectionnelle
    """
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="Base de données non connectée")
        
        from app.sharepoint_sync import sharepoint_client
        from app.websocket_manager import manager
        
        # Notifier: début du sync
        await manager.notify_sync_status("in_progress", "Synchronisation SharePoint en cours...")
        
        try:
            # Authentifier
            if not sharepoint_client.access_token:
                authenticated = sharepoint_client.authenticate_app()
                if not authenticated:
                    logger.warning("⚠ SharePoint auth failed - utilisant donc données MongoDB locale")
                    await manager.notify_sync_status("warning", "Authentification SharePoint échouée", {
                        "solution": "Configurez AZURE_CLIENT_ID et AZURE_CLIENT_SECRET"
                    })
                    return {
                        "status": "warning",
                        "message": "Authentification SharePoint non disponible",
                        "formations": await db.formations.find({}).to_list(None),
                        "demandes": await db.demandes_sensibles.find({}).to_list(None)
                    }
            
            # Récupérer depuis SharePoint
            sp_formations = sharepoint_client.get_formations_from_sharepoint()
            sp_demandes = sharepoint_client.get_demandes_from_sharepoint()
            
            logger.info(f"📥 Récupéré {len(sp_formations)} formations et {len(sp_demandes)} demandes depuis SharePoint")
            
            # Fusionner avec MongoDB
            mongo_formations = await db.formations.find({}).to_list(None)
            mongo_demandes = await db.demandes_sensibles.find({}).to_list(None)
            
            # Ajouter les nouveaux de SharePoint s'ils n'existent pas en MongoDB
            for sp_f in sp_formations:
                exists = any(m.get("title") == sp_f.get("title") for m in mongo_formations)
                if not exists:
                    result = await db.formations.insert_one(sp_f)
                    logger.info(f"✓ Formation ajoutée depuis SharePoint: {sp_f['title']}")
            
            for sp_d in sp_demandes:
                exists = any(m.get("title") == sp_d.get("title") for m in mongo_demandes)
                if not exists:
                    result = await db.demandes_sensibles.insert_one(sp_d)
                    logger.info(f"✓ Demande ajoutée depuis SharePoint: {sp_d['title']}")
            
            # Retourner les données fusionnées
            all_formations = await db.formations.find({}).to_list(None)
            all_demandes = await db.demandes_sensibles.find({}).to_list(None)
            
            # Notifier: succès
            await manager.notify_sync_status("success", "Synchronisation SharePoint réussie", {
                "formations": len(all_formations),
                "demandes": len(all_demandes)
            })
            
            return {
                "status": "success",
                "message": "Données synchronisées",
                "formations": [
                    {**f, "_id": str(f.get("_id"))} for f in all_formations
                ],
                "demandes": [
                    {**d, "_id": str(d.get("_id"))} for d in all_demandes
                ]
            }
            
        except Exception as e:
            logger.error(f"❌ Erreur sync: {e}")
            await manager.notify_sync_status("error", f"Erreur synchronisation: {str(e)}")
            raise
        
    except Exception as e:
        logger.error(f"❌ Erreur pull_sharepoint: {e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/ws")
async def websocket_endpoint(websocket):
    """
    WebSocket endpoint pour synchronisation en temps réel
    Clients connect ici pour recevoir les mises à jour en direct
    """
    from app.websocket_manager import manager
    
    user_id = None
    try:
        # Récupérer user_id depuis query params si disponible
        user_id = websocket.query_params.get("user_id")
        
        await manager.connect(websocket, user_id)
        logger.info(f"✓ WebSocket connected: {user_id or 'anonymous'}")
        
        # Garder la connexion ouverte et écouter les messages
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Gérer les messages du client
            if message.get("type") == "subscribe":
                logger.info(f"✓ Client {user_id} subscribed to {message.get('channel')}")
            
            elif message.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
            
    except Exception as e:
        logger.warning(f"⚠ WebSocket error: {e}")
    finally:
        manager.disconnect(websocket, user_id)
        logger.info(f"✓ WebSocket disconnected: {user_id or 'anonymous'}")