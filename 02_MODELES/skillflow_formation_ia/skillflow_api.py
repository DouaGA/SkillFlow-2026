#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
API FastAPI pour SkillFlow - Architecture d'Agents pour n8n
Expose les modules spécialisés comme agents indépendants.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, List
import json
import os
import logging
from pathlib import Path

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("SkillFlowAPI")

# Importation des modules SkillFlow refactorisés
from modules.ai import AIEngine
from modules.data import SUJETS_DATA, DOMAINES_ETENDUS
from modules.utils import trouver_domaine_proche, similarity
from modules.voice import AssistantVocal
from modules.educational import SystemeFlashcards, TuteurSocratique

app = FastAPI(
    title="SkillFlow Agent API",
    description="API d'orchestration d'agents pour SkillFlow & n8n",
    version="2.0.0"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Moteurs (chargés au besoin pour ne pas bloquer le démarrage)
_ai_engine = None
_vocal_assistant = None

def get_ai():
    global _ai_engine
    if _ai_engine is None:
        _ai_engine = AIEngine()
    return _ai_engine

def get_vocal():
    global _vocal_assistant
    if _vocal_assistant is None:
        _vocal_assistant = AssistantVocal()
    return _vocal_assistant

# ============================================================================
# MODÈLES DE REQUÊTE
# ============================================================================

class AgentRequest(BaseModel):
    sujet: str
    niveau: str = "Débutant"
    contexte: Optional[str] = None
    temperature: float = 0.7

class VocalRequest(BaseModel):
    texte: str
    action: str = "parler" # "parler" ou "ecouter"

# ============================================================================
# AGENT DE FORMATION (CONTENU)
# ============================================================================

@app.post("/api/v1/agent/formation")
async def agent_formation(req: AgentRequest):
    """Agent spécialisé dans la génération de contenu de cours théorique"""
    try:
        # 1. Identifier le domaine pour les métadonnées
        domaine, score = trouver_domaine_proche(req.sujet)
        
        # 2. Générer le contenu avec le moteur IA (utilisant Checkpoint-5 si nécessaire)
        ai = get_ai()
        logger.info(f"[API] Requête de formation reçue : '{req.sujet}' (Niveau: {req.niveau})")
        
        # gen_formation gère lui-même la priorité Catalogue JSON vs Génération LLM
        contenu = ai.gen_formation(req.sujet, niveau=req.niveau, temperature=req.temperature)
        
        return {
            "agent": "FormationAgent",
            "status": "success",
            "sujet": req.sujet,
            "domaine": domaine,
            "contenu": contenu,
            "metadata": {
                "score_confiance": round(score, 2),
                "niveau": req.niveau,
                "source": contenu.get("metadata", {}).get("generateur", "Catalogue JSON") if isinstance(contenu, dict) else "Génération LLM Directe"
            }
        }
    except Exception as e:
        logger.error(f"[API] Erreur agent_formation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# AGENT D'EXERCICES & QUIZ
# ============================================================================

@app.post("/api/v1/agent/quiz")
async def agent_quiz(req: AgentRequest):
    """Agent spécialisé dans la création d'exercices et de quiz"""
    try:
        ai = get_ai()
        prompt = f"Génère 3 exercices pratiques et un quiz de 5 questions sur le sujet: {req.sujet}."
        quiz_data = ai.repondre(prompt, temperature=req.temperature)
        
        return {
            "agent": "QuizAgent",
            "status": "success",
            "sujet": req.sujet,
            "quiz_contenu": quiz_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# AGENT DE CHAT GÉNÉRAL
# ============================================================================

class ChatRequest(BaseModel):
    message: str
    contexte: Optional[str] = ""

@app.post("/api/v1/chat")
async def chat_general(req: ChatRequest):
    """Point d'entrée pour un chatbot SPFx existant"""
    try:
        ai = get_ai()
        reponse = ai.repondre(req.message, contexte=req.contexte)
        return {
            "reponse": reponse,
            "status": "success"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# AGENT VOCAL
# ============================================================================

@app.post("/api/v1/agent/vocal")
async def agent_vocal(req: VocalRequest):
    """Agent gérant l'interaction vocale (Text-to-Speech / Speech-to-Text)"""
    if req.action == "parler":
        # En production, cela pourrait générer un fichier audio et retourner l'URL
        # Ici, on simule l'action
        return {
            "agent": "VocalAgent",
            "status": "success",
            "message": "Texte envoyé à la synthèse vocale",
            "texte": req.texte
        }
    return {"status": "error", "message": "Action non supportée"}

# ============================================================================
# UTILITAIRES & SANTÉ
# ============================================================================

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "ai_model_loaded": _ai_engine is not None and _ai_engine.modele is not None,
        "vocal_model_loaded": _vocal_assistant is not None and _vocal_assistant.vosk_model is not None,
        "modules": ["ai", "data", "utils", "voice", "educational"]
    }

if __name__ == "__main__":
    import uvicorn
    # Indicateur pour éviter les deadlocks dans AIEngine.repondre
    os.environ["SKILLFLOW_API_RUNNING"] = "1"
    # Désactivation du reloader pour éviter les crashs de RAM (Vosk/TinyLlama chargés plusieurs fois)
    uvicorn.run("skillflow_api:app", host="0.0.0.0", port=8001, reload=False)
