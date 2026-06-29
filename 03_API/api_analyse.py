"""
FICHIER: api_analyse.py
ROLE: API FastAPI pour l'analyse de certificats
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import shutil
import tempfile
import os
from pathlib import Path
import sys

# Ajouter le chemin vers vos modèles
sys.path.append(str(Path(__file__).parent.parent / "02_MODELES" / "M3_ANALYSE"))

# Importer votre analyseur (le fichier s'appelle analyseur.py)
from analyseur import AnalyseurUniversel

# Créer l'application FastAPI
app = FastAPI(title="API Analyse de Certificats")

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Créer une instance de l'analyseur
analyseur = AnalyseurUniversel()
print("✅ Analyseur chargé dans l'API")

@app.post("/api/analyser-certificat")
async def analyser_certificat(fichier: UploadFile = File(...)):
    """
    Endpoint pour analyser un certificat uploadé
    """
    try:
        # Vérifier le type de fichier
        extension = Path(fichier.filename).suffix.lower()
        if extension not in ['.pdf', '.jpg', '.jpeg', '.png']:
            raise HTTPException(
                status_code=400,
                detail=f"Format non supporté: {extension}"
            )
        
        # Sauvegarder temporairement
        with tempfile.NamedTemporaryFile(delete=False, suffix=extension) as tmp:
            shutil.copyfileobj(fichier.file, tmp)
            chemin_temp = tmp.name
        
        # Analyser
        resultat = analyseur.analyser(chemin_temp)
        
        # Ajouter le nom original
        resultat['nom_fichier_original'] = fichier.filename
        
        # Nettoyer
        os.unlink(chemin_temp)
        
        return resultat
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    return {"status": "OK", "service": "Analyse de certificats"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)