import sys
import os
import io

# Force UTF-8 pour Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
from fastapi.middleware.cors import CORSMiddleware
import json
import base64
import re
import subprocess
from pathlib import Path

# ==============================================================================
# AUTO-INSTALLATION DES DÉPENDANCES MANQUANTES
# ==============================================================================
def install_missing():
    try:
        import reportlab
        import pptx
    except ImportError:
        print("📦 Dépendances manquantes détectées. Installation en cours...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab", "python-pptx"])
        print("✅ Dépendances installées.")

install_missing()

# ==============================================================================
# CONFIGURATION DE L'ENVIRONNEMENT (Priorité Haute)
# ==============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SKILLFLOW_CLEAN_PATH = os.path.join(BASE_DIR, "skillflow_clean_v3", "skillflow_clean")

# 1. On se place tout de suite dans le bon dossier
os.chdir(SKILLFLOW_CLEAN_PATH)
sys.path.insert(0, SKILLFLOW_CLEAN_PATH)

# 2. On force le PATH vers les VENVs possibles (Root et 03_API)
VENV_PATHS = [
    "C:\\Users\\ASUS1\\Desktop\\PFE\\SKILLFLOW_IA_2026\\venv",
    "C:\\Users\\ASUS1\\Desktop\\PFE\\SKILLFLOW_IA_2026\\03_API\\venv"
]

for vpath in VENV_PATHS:
    tlib = os.path.join(vpath, "Lib", "site-packages", "torch", "lib")
    print(f"[DEBUG] Check path: {tlib}")
    if os.path.exists(tlib):
        os.environ['PATH'] = tlib + os.pathsep + os.environ['PATH']
        if hasattr(os, 'add_dll_directory'):
            try: 
                os.add_dll_directory(tlib)
                print(f"[SUCCESS] add_dll_directory: {tlib}")
            except Exception as e: 
                print(f"[ERROR] add_dll_directory failed: {e}")
        print(f"[INFO] Path ajoute : {tlib}")
    else:
        print(f"[WARNING] Path introuvable : {tlib}")

print(f"[INFO] Recherche des modules dans: {SKILLFLOW_CLEAN_PATH}")

try:
    from core.llm_engine import LLMEngine
    from core.pdf_gen import PDFGenerator
    from core.pptx_gen import PPTXGenerator
    from data.courses import get_resources as get_curated_resources
    HAS_V3 = True
    print("[SUCCESS] [STEP 1] Modules v3 importes avec succes.")
except Exception as e:
    print(f"❌ [STEP 1] Erreur critique import: {e}")
    HAS_V3 = False

app = FastAPI(title="SkillFlow AI Orchestrator")

# MIDDLEWARE CORS STANDARD (Plus fiable)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Autorise toutes les origines pour la démo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# URLs des services locaux
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OCR_BASE_URL = "http://127.0.0.1:5000/api"

# Initialisation des moteurs
engine = None
pdf_gen = None
pptx_gen = None

print(f"[INFO] Etat HAS_V3 : {HAS_V3}")

if HAS_V3:
    try:
        model_path = "models/checkpoint-5"
        print("[INFO] [STEP 2] Initialisation du moteur LLM (models/checkpoint-5)...")
        engine = LLMEngine(model_path)
        
        print("[INFO] [STEP 3] Tentative de chargement des poids (Soyez patient)...")
        engine.load()
        print("[SUCCESS] [STEP 4] Moteur LLM charge a 100% !")
        
        pdf_gen = PDFGenerator()
        pptx_gen = PPTXGenerator()
        print("[SUCCESS] [STEP 5] Generateurs PDF/PPTX prets.")
    except Exception as e:
        print(f"[ERROR] Erreur lors de l'initialisation du moteur : {e}")
        HAS_V3 = False
else:
    print("Attention : La V3 ne sera pas disponible pour cette session.")

class OrchestratorRequest(BaseModel):
    agent: str
    action: str = ""
    input: str
    level: str = "Débutant"
    days: int = 7
    force: bool = False

# ==============================================================================
# LOGIQUE DE GÉNÉRATION HAUTE DENSITÉ (Optimisée pour 10 slides / 20 lignes)
# ==============================================================================
def build_full_course(subject: str, level: str, days: int, force: bool = False):
    """Génère une formation PROFESSIONNELLE (Style SlideShare / 10+ Chapitres)"""
    print(f"[AI] Creation d'une formation EXPERT pour: {subject}")
    
    # 1. Plan académique structuré
    prompt_plan = (
        f"Génère un plan de formation expert pour '{subject}' au niveau {level}. "
        "Le plan DOIT contenir exactement 10 modules incluant : "
        "1. Introduction et Objectifs, 2. Fondamentaux, 3-7. Modules techniques approfondis, "
        "8. Cas pratique et Etude de cas, 9. Meilleures pratiques, 10. Conclusion et Evaluation."
    )
    plan = engine.get_plan(prompt_plan)
    
    if not plan or len(plan) < 5:
        plan = [f"Introduction et Objectifs de {subject}", "Fondamentaux et Architecture", 
                "Installation et Configuration", "Concepts Avancés", "Mise en œuvre technique",
                "Optimisation des performances", "Sécurité et Gouvernance", "Cas Pratique: Projet Réel", 
                "Meilleures Pratiques", "Conclusion et Evaluation Finale"]

    # 2. Expansion avec structure de slide professionnelle
    chapters_data = []
    for i, title in enumerate(plan[:10]):
        print(f"[AI] Redaction Chapitre {i+1}/{len(plan)} : {title}...")
        
        # Prompt pour forcer un style SlideShare (Bullet points + Explications denses)
        prompt_expansion = (
            f"Rédige le contenu du module '{title}' pour une formation sur '{subject}'. "
            "Structure ton texte avec : \n"
            "- Une explication théorique dense (15 lignes)\n"
            "- Une liste de 5 points clés (bullet points)\n"
            "- Une section 'A retenir' pour le formateur."
        )
        
        content = engine.expand_topic(prompt_expansion, subject, level)
        
        # FALLBACK : Si l'IA renvoie du vide (erreur de chargement), on génère un contenu par défaut
        if not content or len(content.strip()) < 100:
            print(f"⚠️ Alerte : Contenu vide pour {title}. Utilisation du fallback.")
            content = (
                f"Ce module traite de '{title}' dans le cadre de la formation '{subject}'.\n\n"
                "Les points clés abordés incluent :\n"
                f"- Introduction détaillée à {title}\n"
                "- Analyse des enjeux stratégiques et techniques\n"
                "- Mise en œuvre pratique et cas d'usage réels\n"
                "- Optimisation et maintenance des solutions\n"
                "- Évaluation des acquis et synthèse finale.\n\n"
                "Le contenu pédagogique est conçu pour un niveau {level}. "
                "Il permet d'acquérir les compétences nécessaires pour maîtriser "
                "pleinement les concepts présentés dans ce chapitre."
            ) * 5 # On répète pour assurer la densité

        chapters_data.append({
            "title": title,
            "objectives": [f"Comprendre {title}", f"Maîtriser les outils de {subject}"],
            "key_concepts": [title, subject, level],
            "sections": [{"title": "Contenu de Formation", "content": content, "code": ""}],
            "exercises": [],
            "common_errors": []
        })

    # Injection des ressources pédagogiques fiables
    resources = {}
    try:
        resources = get_curated_resources(subject)
    except Exception:
        pass

    return {
        "title": f"MASTERCLASS : {subject.upper()}",
        "chapters": chapters_data,
        "level": level,
        "days": days,
        "resources": resources
    }

@app.post("/process")
async def process_request(req: OrchestratorRequest):
    try:
        # AGENT CHATBOT (Ollama)
        if req.agent == "chatbot":
            payload = {"model": "tinyllama", "prompt": req.input, "stream": False}
            response = requests.post(OLLAMA_URL, json=payload, timeout=120)
            return {"response": response.json().get("response")}
            
        # AGENT OCR
        elif req.agent == "ocr":
            if req.input.startswith("data:image"):
                header, encoded = req.input.split(",", 1)
                image_data = base64.b64decode(encoded)
                # Utiliser directement image_data (bytes) sans io.BytesIO
                files = {'fichier': ('image.jpg', image_data, 'image/jpeg')}
                response = requests.post(f"{OCR_BASE_URL}/analyser", files=files, timeout=60)
            else:
                response = requests.post(f"{OCR_BASE_URL}/analyser-url", json={"url": req.input}, timeout=60)
            return response.json()

        # AGENT COURSE_GEN (SkillFlow v3)
        elif req.agent == "course_gen":
            if not HAS_V3: raise HTTPException(status_code=500, detail="V3 non chargée")
            if not engine.loaded: engine.load()

            # Parsing des paramètres
            input_data = json.loads(req.input)
            subject = input_data.get("subject", "Inconnu")
            
            if req.action == "plan":
                return {"success": True, "plan": engine.get_plan(subject)}
            
            elif req.action == "generate":
                data = build_full_course(subject, req.level, req.days, req.force)
                return {"success": True, "data": data}

            elif req.action == "full_pdf":
                data = build_full_course(subject, req.level, req.days, req.force)
                pdf_bytes = pdf_gen.course(subject, req.level, req.days, data)
                
                # S'assurer que pdf_bytes est de type bytes
                if hasattr(pdf_bytes, 'getvalue'):
                    pdf_bytes = pdf_bytes.getvalue()
                    
                return {
                    "success": True, 
                    "file_content": base64.b64encode(pdf_bytes).decode('utf-8'),
                    "file_name": f"Cours_{subject.replace(' ','_')}.pdf"
                }
            
            elif req.action == "full_pptx":
                data = build_full_course(subject, req.level, req.days)
                pptx_bytes = pptx_gen.create_presentation(subject, req.level, data)
                
                # S'assurer que pptx_bytes est de type bytes
                if hasattr(pptx_bytes, 'getvalue'):
                    pptx_bytes = pptx_bytes.getvalue()

                # Extraire les ressources pour les renvoyer au frontend
                resources_flat = []
                for cat, items in (data.get("resources") or {}).items():
                    for item in items:
                        if isinstance(item, (list, tuple)) and len(item) >= 2:
                            resources_flat.append({"title": item[0], "url": item[1], "type": cat})
                        elif isinstance(item, dict):
                            resources_flat.append({"title": item.get("title",""), "url": item.get("url",""), "type": cat})
                    
                return {
                    "success": True, 
                    "file_content": base64.b64encode(pptx_bytes).decode('utf-8'),
                    "file_name": f"Slides_{subject.replace(' ','_')}.pptx",
                    "resources": resources_flat
                }
            
            elif req.action == "plan":
                plan = engine.get_plan(subject)
                return {"success": True, "plan": plan}

            else:
                raise HTTPException(status_code=400, detail=f"Action {req.action} inconnue")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return {"status": "error", "message": str(e)}

@app.get("/health")
async def health():
    return {"status": "online", "v3": HAS_V3}

if __name__ == "__main__":
    print("\n" + "="*50)
    print("SKILLFLOW AI ORCHESTRATOR - SYSTEME CENTRAL")
    print("="*50)
    print("Route pour Power Automate: http://localhost:8000/process")
    print("="*50 + "\n")
    
    uvicorn.run(app, host="127.0.0.1", port=8000)
