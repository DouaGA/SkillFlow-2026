# app/main_debug.py - Version de débogage
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import logging

# =============================================================
# CORRECTION POUR L'INCOMPATIBILITÉ motor/pymongo
# =============================================================
import pymongo.cursor
if not hasattr(pymongo.cursor, '_QUERY_OPTIONS'):
    pymongo.cursor._QUERY_OPTIONS = None

from motor.motor_asyncio import AsyncIOMotorClient

# Configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Modèles Pydantic
class FormationCreate(BaseModel):
    title: str
    description: str
    duration: int
    level: str
    provider: str
    cost: Optional[float] = None
    skills: List[str] = []

class Formation(FormationCreate):
    id: str

class EmployeCreate(BaseModel):
    name: str
    email: str
    department: Optional[str] = None
    competences: List[str] = []

class Employe(EmployeCreate):
    id: str

# Créer l'application
app = FastAPI(title="SkillFlow API Debug", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration MongoDB
MONGODB_URL = "mongodb://localhost:27017"
MONGODB_DB = "skillflow_db"

client = None
db = None

@app.on_event("startup")
async def startup_db_client():
    global client, db
    try:
        client = AsyncIOMotorClient(MONGODB_URL)
        db = client[MONGODB_DB]
        await client.admin.command('ping')
        logger.info(f"✅ MongoDB connecté à {MONGODB_DB}")
    except Exception as e:
        logger.error(f"❌ Erreur MongoDB: {e}")

@app.on_event("shutdown")
async def shutdown_db_client():
    global client
    if client:
        client.close()
        logger.info("✅ MongoDB déconnecté")

# =============================================================
# ENDPOINTS DE TEST
# =============================================================

@app.get("/")
async def root():
    return {"message": "SkillFlow API Debug", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy", "mongodb": db is not None}

# Formations
@app.get("/api/v1/formations")
async def get_formations():
    """Lister toutes les formations"""
    try:
        if db is None:
            return {"error": "MongoDB not connected", "data": []}
        
        cursor = db.formations.find().limit(100)
        formations = []
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            formations.append(doc)
        
        logger.info(f"✅ {len(formations)} formations récupérées")
        return formations
    except Exception as e:
        logger.error(f"❌ Erreur get_formations: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/formations", response_model=Formation)
async def create_formation(formation: FormationCreate):
    """Créer une nouvelle formation"""
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="MongoDB not connected")
        
        formation_dict = formation.dict()
        result = await db.formations.insert_one(formation_dict)
        formation_dict["id"] = str(result.inserted_id)
        
        logger.info(f"✅ Formation créée: {formation_dict['title']}")
        return formation_dict
    except Exception as e:
        logger.error(f"❌ Erreur create_formation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Employés
@app.get("/api/v1/employes")
async def get_employes():
    """Lister tous les employés"""
    try:
        if db is None:
            return {"error": "MongoDB not connected", "data": []}
        
        cursor = db.employes.find().limit(100)
        employes = []
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            employes.append(doc)
        
        logger.info(f"✅ {len(employes)} employés récupérés")
        return employes
    except Exception as e:
        logger.error(f"❌ Erreur get_employes: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/employes", response_model=Employe)
async def create_employe(employe: EmployeCreate):
    """Créer un nouvel employé"""
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="MongoDB not connected")
        
        employe_dict = employe.dict()
        result = await db.employes.insert_one(employe_dict)
        employe_dict["id"] = str(result.inserted_id)
        
        logger.info(f"✅ Employé créé: {employe_dict['name']}")
        return employe_dict
    except Exception as e:
        logger.error(f"❌ Erreur create_employe: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Demandes
@app.get("/api/v1/demandes")
async def get_demandes():
    """Lister toutes les demandes"""
    try:
        if db is None:
            return {"error": "MongoDB not connected", "data": []}
        
        cursor = db.demandes.find().limit(100)
        demandes = []
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            demandes.append(doc)
        
        logger.info(f"✅ {len(demandes)} demandes récupérées")
        return demandes
    except Exception as e:
        logger.error(f"❌ Erreur get_demandes: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/dashboard/stats")
async def get_stats():
    """Statistiques globales"""
    try:
        if db is None:
            return {"error": "MongoDB not connected"}
        
        formations_count = await db.formations.count_documents({})
        employes_count = await db.employes.count_documents({})
        demandes_count = await db.demandes.count_documents({})
        
        return {
            "total_formations": formations_count,
            "total_employes": employes_count,
            "total_demandes": demandes_count
        }
    except Exception as e:
        logger.error(f"❌ Erreur get_stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)