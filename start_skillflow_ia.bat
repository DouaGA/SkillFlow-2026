@echo off
TITLE SkillFlow IA - Orchestrateur de Services
echo ==================================================
echo    SYSTEME SKILLFLOW IA - MODE PRODUCTION LOCALE
echo ==================================================

:: 1. Lancement d'Ollama (Minimise)
echo [1/4] Lancement de Ollama (IA)...
start /min "Ollama" cmd /c "set OLLAMA_ORIGINS=* && ollama serve"

:: 2. Lancement de l'API OCR (Minimise)
echo [2/4] Lancement de l'API OCR...
start /min "OCR_API" cmd /c "cd 02_MODELES\M3_ANALYSE && c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\venv\Scripts\python.exe api_ocr.py"

:: 3. Lancement de l'Orchestrateur (Minimise)
echo [3/4] Lancement de l'Orchestrateur...
start /min "Orchestrator" cmd /c "cd 02_MODELES && c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\venv\Scripts\python.exe skillflow_orchestrator.py"

:: 4. Lancement du tunnel ngrok avec URL FIXE (Minimise)
echo [4/4] Lancement du Tunnel ngrok FIXE...
start /min "ngrok" cmd /c "ngrok http --url=macaw-corroding-safeness.ngrok-free.dev 8000"

echo.
echo --------------------------------------------------
echo TOUS LES SERVICES SONT EN ROUTE (Reduits en barre des taches)
echo Votre URL Fixe : https://macaw-corroding-safeness.ngrok-free.dev/process
echo --------------------------------------------------
echo Appuyez sur une touche pour fermer cette fenetre de controle.
pause > nul
