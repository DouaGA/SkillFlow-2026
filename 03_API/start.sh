#!/bin/bash

# Script de démarrage du backend SkillFlow API pour Linux/Mac

echo "========================================"
echo "SkillFlow API - Backend Startup Script"
echo "========================================"
echo ""

# Vérifier si Python est installé
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python n'est pas installé"
    exit 1
fi

# Créer l'environnement virtuel s'il n'existe pas
if [ ! -d "venv" ]; then
    echo "[INFO] Création de l'environnement virtuel..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[ERROR] Échec de création du venv"
        exit 1
    fi
fi

# Activer l'environnement virtuel
echo "[INFO] Activation de l'environnement virtuel..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "[ERROR] Échec d'activation du venv"
    exit 1
fi

# Installer les dépendances
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "[INFO] Installation des dépendances..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[ERROR] Échec de l'installation des dépendances"
        exit 1
    fi
fi

# Lancer l'API
echo ""
echo "[INFO] Lancement de l'API SkillFlow..."
echo "[INFO] Disponible à : http://localhost:8000"
echo "[INFO] Swagger UI : http://localhost:8000/docs"
echo "[INFO] Appuyez sur Ctrl+C pour arrêter"
echo ""

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
