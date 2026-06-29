@echo off
title SkillFlow - Lancement complet
echo ============================================
echo   🚀 SkillFlow AI 2026 - Demarrage complet
echo ============================================
echo.

:: 1. Lancer l'API OCR Python en arriere-plan
echo [1/2] Lancement de l'API OCR (port 5000)...
start "API OCR - SkillFlow" cmd /k "cd /d c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\M3_ANALYSE && c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\venv\Scripts\python.exe api_ocr.py"

:: Attendre 3 secondes que l'API demarre
timeout /t 3 /nobreak >nul

:: 2. Lancer le serveur SPFx
echo [2/2] Lancement de SPFx (gulp serve)...
start "SPFx - SkillFlow" cmd /k "cd /d c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx && gulp serve"

echo.
echo ✅ Tout est lance ! Vous pouvez fermer cette fenetre.
echo    - API OCR : http://localhost:5000
echo    - SPFx    : https://yml6b.sharepoint.com/sites/SkillFlow/_layouts/15/workbench.aspx
timeout /t 5
