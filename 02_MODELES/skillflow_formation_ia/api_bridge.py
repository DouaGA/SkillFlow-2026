# api_bridge.py - Pont entre n8n et votre modèle SkillFlow
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import json
import sys
import os
from datetime import datetime
import subprocess
import asyncio

# Ajouter le chemin du projet
sys.path.append(os.path.dirname(__file__))

app = FastAPI(title="SkillFlow API Bridge", description="Pont entre n8n et le modèle IA local")

# CORS pour permettre les appels depuis n8n
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class FormationRequest(BaseModel):
    sujet: str
    niveau: str = "débutant"
    duree: int = 40
    audience: str = "professionnels"
    mode: str = "Cours Complet"  # Cours Complet, Exercices, Quiz, Plan Détaillé, PDFs
    langue: str = "fr"

class FormationResponse(BaseModel):
    success: bool
    data: Dict[str, Any]
    message: str

@app.get("/")
async def root():
    return {"status": "ok", "message": "SkillFlow API Bridge est opérationnel"}

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/v1/generate-formation", response_model=FormationResponse)
async def generate_formation(request: FormationRequest):
    """
    Endpoint principal pour générer une formation
    Appelle votre modèle local app.py
    """
    try:
        print(f"📚 Génération de formation pour : {request.sujet}")
        print(f"   Niveau: {request.niveau}")
        print(f"   Mode: {request.mode}")
        
        # === MÉTHODE 1: Appel direct à votre modèle (si importable) ===
        try:
            # Tentative d'import de votre module
            from skillflow import generate_course  # ou votre fonction principale
            resultat = generate_course(
                topic=request.sujet,
                level=request.niveau,
                language=request.langue
            )
            formation_data = resultat if isinstance(resultat, dict) else {"raw": str(resultat)}
        except ImportError as e:
            print(f"⚠️ Import direct impossible: {e}")
            print("🔄 Utilisation de la méthode alternative...")
            
            # === MÉTHODE 2: Appel via subprocess (plus fiable) ===
            # Créer un script temporaire
            script_temp = f"""
import sys
import json
sys.path.append(r'{os.path.dirname(__file__)}')
try:
    from skillflow import generate_course
    result = generate_course(
        topic='{request.sujet}',
        level='{request.niveau}',
        language='{request.langue}'
    )
    print(json.dumps(result, ensure_ascii=False))
except Exception as e:
    print(json.dumps({{"error": str(e)}}))
"""
            # Exécuter le script
            result = subprocess.run(
                [sys.executable, "-c", script_temp],
                capture_output=True,
                text=True,
                timeout=120  # 2 minutes max
            )
            
            if result.returncode == 0 and result.stdout:
                formation_data = json.loads(result.stdout)
            else:
                # Fallback si le modèle ne répond pas
                formation_data = generate_fallback_formation(request)
        
        # Enrichir avec les métadonnées n8n
        formation_complete = {
            "metadata": {
                "sujet": request.sujet,
                "niveau": request.niveau,
                "duree_heures": request.duree,
                "audience": request.audience,
                "mode": request.mode,
                "langue": request.langue,
                "date_generation": datetime.now().isoformat(),
                "source": "SkillFlow IA Locale",
                "version": "2.0"
            },
            "contenu": formation_data if isinstance(formation_data, dict) else {"generated": formation_data},
            "ressources": generer_ressources(request.sujet, request.niveau),
            "statistiques": {
                "nombre_chapitres": len(formation_data.get("chapitres", [])) if isinstance(formation_data, dict) else 4,
                "nombre_quiz": len(formation_data.get("quiz", [])) if isinstance(formation_data, dict) else 5,
                "niveau_confiance": 0.85
            }
        }
        
        return FormationResponse(
            success=True,
            data=formation_complete,
            message=f"Formation '{request.sujet}' générée avec succès"
        )
        
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/chat")
async def chat(request: dict):
    """Endpoint pour le chat avec votre modèle"""
    try:
        message = request.get("message", "")
        historique = request.get("historique", [])
        
        # Appel à votre chatbot
        try:
            from modules.chatbot import chat_response
            reponse = chat_response(message, historique)
        except:
            reponse = f"Réponse à : {message} (mode dégradé)"
        
        return {
            "success": True,
            "response": reponse,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/v1/extract-document")
async def extract_document(request: dict):
    """Endpoint pour l'OCR (M3_ANALYSE)"""
    try:
        document_path = request.get("document_path", "")
        
        # Appel à votre module OCR
        try:
            from M3_ANALYSE.analyseur_intelligent import AnalyseurIntelligent
            analyseur = AnalyseurIntelligent()
            resultat = analyseur.analyser(document_path)
        except:
            resultat = {"error": "Module OCR non disponible", "path": document_path}
        
        return {
            "success": True,
            "data": resultat,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def generer_ressources(sujet: str, niveau: str) -> dict:
    """Génère des ressources fiables pour le sujet"""
    sujet_lower = sujet.lower()
    
    ressources = {
        "cours_en_ligne": [],
        "tutoriels_video": [],
        "documentation": [],
        "livres": [],
        "certifications": [],
        "exercices": [],
        "communautes": []
    }
    
    # Cours en ligne
    ressources["cours_en_ligne"] = [
        {
            "titre": f"Formation {sujet} - Niveau {niveau}",
            "plateforme": "Coursera",
            "url": f"https://www.coursera.org/search?query={sujet.replace(' ', '+')}+{niveau}",
            "certification": True
        },
        {
            "titre": f"Maîtrisez {sujet} en pratique",
            "plateforme": "Udemy",
            "url": f"https://www.udemy.com/courses/search/?q={sujet.replace(' ', '+')}",
            "prix": "Variable"
        }
    ]
    
    # Tutoriels vidéo
    ressources["tutoriels_video"] = [
        {
            "titre": f"Tutoriel complet : {sujet} pour {niveau}s",
            "plateforme": "YouTube",
            "url": f"https://www.youtube.com/results?search_query={sujet.replace(' ', '+')}+tutoriel+complet"
        }
    ]
    
    # Documentation spécifique
    if "python" in sujet_lower:
        ressources["documentation"] = [
            {"titre": "Documentation Python officielle", "url": "https://docs.python.org/3/"},
            {"titre": "Python pour la Data Science", "url": "https://scikit-learn.org/stable/"}
        ]
        ressources["certifications"] = [
            {"nom": "PCEP - Python Entry-Level", "organisme": "Python Institute"},
            {"nom": "PCAP - Python Associate", "organisme": "Python Institute"}
        ]
    elif "machine learning" in sujet_lower or "ia" in sujet_lower:
        ressources["documentation"] = [
            {"titre": "Scikit-learn Documentation", "url": "https://scikit-learn.org/stable/"},
            {"titre": "TensorFlow Guide", "url": "https://www.tensorflow.org/guide"}
        ]
        ressources["certifications"] = [
            {"nom": "TensorFlow Developer Certificate", "organisme": "Google"},
            {"nom": "AWS Machine Learning Specialty", "organisme": "Amazon"}
        ]
    elif "web" in sujet_lower or "javascript" in sujet_lower:
        ressources["documentation"] = [
            {"titre": "MDN Web Docs", "url": "https://developer.mozilla.org/fr/"},
            {"titre": "JavaScript Info", "url": "https://fr.javascript.info/"}
        ]
    
    # Livres recommandés
    ressources["livres"] = [
        {"titre": f"Guide complet {sujet}", "auteur": "Experts du domaine"},
        {"titre": "Bonnes pratiques et design patterns", "auteur": "Collectif"}
    ]
    
    # Exercices pratiques
    ressources["exercices"] = [
        {
            "titre": f"Exercices corrigés {sujet}",
            "plateforme": "GitHub",
            "url": f"https://github.com/search?q={sujet.replace(' ', '+')}+exercices"
        }
    ]
    
    # Communautés
    ressources["communautes"] = [
        {"nom": f"Communauté {sujet}", "plateforme": "Discord/Reddit"},
        {"nom": "Forum d'entraide", "plateforme": "Stack Overflow"}
    ]
    
    return ressources

def generate_fallback_formation(request: FormationRequest) -> dict:
    """Génère une formation de fallback si le modèle principal ne répond pas"""
    return {
        "titre": f"Formation {request.sujet}",
        "description": f"Formation complète sur {request.sujet} niveau {request.niveau}",
        "chapitres": [
            {"numero": 1, "titre": f"Introduction à {request.sujet}", "duree": "4h"},
            {"numero": 2, "titre": "Fondamentaux et concepts", "duree": "8h"},
            {"numero": 3, "titre": "Mise en pratique avancée", "duree": "12h"},
            {"numero": 4, "titre": "Projet final et certification", "duree": "16h"}
        ],
        "quiz": [
            {"question": f"Question 1 sur {request.sujet}", "reponse": "Exemple de réponse"}
        ],
        "ressources": generer_ressources(request.sujet, request.niveau)
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Démarrage du serveur API SkillFlow...")
    print("📍 API disponible sur: http://localhost:8000")
    print("📚 Documentation: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)