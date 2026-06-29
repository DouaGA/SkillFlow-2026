@echo off
REM Script de démarrage du backend SkillFlow API

echo ========================================
echo SkillFlow API - Backend Startup Script
echo ========================================
echo.

REM Vérifier si Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python n'est pas installé ou n'est pas dans le PATH
    pause
    exit /b 1
)

REM Créer l'environnement virtuel s'il n'existe pas
if not exist "venv" (
    echo [INFO] Création de l'environnement virtuel...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Échec de création du venv
        pause
        exit /b 1
    )
)

REM Activer l'environnement virtuel
echo [INFO] Activation de l'environnement virtuel...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Échec d'activation du venv
    pause
    exit /b 1
)

REM Installer les dépendances
if not exist "venv\Lib\site-packages\fastapi" (
    echo [INFO] Installation des dépendances...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Échec de l'installation des dépendances
        pause
        exit /b 1
    )
)

REM Vérifier que mongoDB est lancé
REM (Vous pouvez ajouter une vérification ici)

REM Lancer l'API
echo.
echo [INFO] Lancement de l'API SkillFlow...
echo [INFO] Disponible à : http://localhost:8000
echo [INFO] Swagger UI : http://localhost:8000/docs
echo [INFO] Appuyez sur Ctrl+C pour arrêter
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause
