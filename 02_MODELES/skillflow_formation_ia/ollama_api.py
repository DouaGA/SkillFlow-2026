#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
API Simple pour générer des formations avec Ollama
Remplace le workflow n8n complexe par un appel direct et rapide
"""

import requests
import json
import logging
from typing import Optional

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
OLLAMA_BASE_URL = "http://127.0.0.1:11434"
OLLAMA_MODEL = "mistral:latest"  # Modèle rapide - changez si nécessaire
GENERATION_TIMEOUT = 180  # 3 minutes timeout pour Ollama

def get_available_models():
    """Récupère la liste des modèles disponibles dans Ollama"""
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if r.status_code == 200:
            models = r.json().get("models", [])
            return [m["name"] for m in models]
    except Exception as e:
        logger.warning(f"Impossible de récupérer les modèles Ollama: {str(e)}")
    return []

def get_best_model():
    """Détecte et retourne le meilleur modèle disponible"""
    models = get_available_models()
    logger.info(f"Modèles disponibles: {models}")
    
    # Préférence: mistral > neural-chat > llama2 > autre
    preferences = ["mistral:latest", "mistral", "neural-chat", "llama2:latest", "llama2"]
    
    for pref in preferences:
        if pref in models:
            logger.info(f"✓ Utilisation du modèle: {pref}")
            return pref
    
    # Fallback au premier modèle disponible
    if models:
        model = models[0]["name"]
        logger.warning(f"⚠️ Modèle préféré non trouvé, utilisation de: {model}")
        return model
    
    logger.error("❌ Aucun modèle Ollama trouvé!")
    return None

def generate_formation(sujet: str, niveau: str) -> Optional[str]:
    """
    Génère une formation complète avec Ollama en une seule étape
    
    Args:
        sujet: Sujet de formation (ex: "Python", "Machine Learning")
        niveau: Niveau (Débutant, Intermédiaire, Avancé, Expert)
    
    Returns:
        Formation formatée en Markdown ou None si erreur
    """
    
    # Sélectionner le meilleur modèle disponible
    model_to_use = get_best_model()
    if not model_to_use:
        logger.error("Aucun modèle disponible")
        return None
    
    # Prompt simplifié et court
    prompt = f"""Génère une formation courte en Markdown sur {sujet} (niveau {niveau}).

# {sujet}

## Concepts
1. Définition
2. Utilisation
3. Exemples

## Quiz
Q: Qu'est-ce que {sujet}?
R: [réponse]

Sois concis et clair."""

    try:
        logger.info(f"Appel Ollama - Sujet: {sujet}, Niveau: {niveau}, Modèle: {model_to_use}")
        logger.debug(f"Prompt: {prompt}")
        
        # Appel à Ollama
        payload = {
            "model": model_to_use,
            "prompt": prompt,
            "stream": False,
            "temperature": 0.7
        }
        
        logger.info(f"Requête Ollama envoyée...")
        r = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json=payload,
            timeout=GENERATION_TIMEOUT
        )
        
        logger.info(f"Réponse reçue - Status: {r.status_code}")
        
        if r.status_code == 200:
            result = r.json()
            logger.debug(f"Réponse JSON: {result}")
            
            formation = result.get("response", "").strip()
            
            if formation:
                logger.info(f"✓ Formation générée: {len(formation)} caractères")
                return formation
            else:
                logger.error(f"Ollama a retourné une réponse vide. Réponse complète: {result}")
                return None
        else:
            logger.error(f"Ollama erreur HTTP {r.status_code}")
            logger.error(f"Response: {r.text}")
            return None
            
    except requests.exceptions.Timeout as e:
        logger.error(f"Ollama timeout après {GENERATION_TIMEOUT}s: {str(e)}")
        return None
    except requests.exceptions.ConnectionError as e:
        logger.error(f"Impossible de se connecter à Ollama ({OLLAMA_BASE_URL}): {str(e)}")
        return None
    except Exception as e:
        logger.exception(f"Erreur Ollama: {str(e)}")
        return None

def chat_ollama(question: str, contexte: str = "") -> str:
    """Envoie une question simple à Ollama pour le chat ou le vocal"""
    model_to_use = get_best_model()
    if not model_to_use:
        return "❌ Ollama n'est pas disponible."
        
    prompt = f"{contexte}\n\nQuestion: {question}\nRéponse:" if contexte else f"Question: {question}\nRéponse courte et claire:"
    
    try:
        payload = {"model": model_to_use, "prompt": prompt, "stream": False, "temperature": 0.7}
        r = requests.post(f"{OLLAMA_BASE_URL}/api/generate", json=payload, timeout=60)
        if r.status_code == 200:
            return r.json().get("response", "").strip()
        return "❌ Erreur de réponse Ollama."
    except Exception as e:
        return f"❌ Erreur de connexion à Ollama: {str(e)}"

def test_ollama_connection():
    """Teste la connexion à Ollama"""
    try:
        logger.info("Test de connexion Ollama...")
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if r.status_code == 200:
            logger.info("✓ Ollama est accessible")
            models = get_available_models()
            if models:
                logger.info(f"Modèles disponibles: {[m['name'] for m in models]}")
                return True
            else:
                logger.error("❌ Aucun modèle trouvé dans Ollama")
                return False
    except Exception as e:
        logger.error(f"❌ Ollama inaccessible: {str(e)}")
        return False
    
    return False

if __name__ == "__main__":
    # Test
    if test_ollama_connection():
        formation = generate_formation("Python", "Débutant")
        if formation:
            print("\n=== FORMATION GÉNÉRÉE ===")
            print(formation)
        else:
            print("Erreur: impossible de générer la formation")
    else:
        print("Erreur: Ollama n'est pas accessible")

