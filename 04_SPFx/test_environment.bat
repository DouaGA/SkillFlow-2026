@echo off
REM Script de test rapide - Vérification de l'environnement
REM Avant de lancer le pipeline complet

color 0A
title SkillFlow Resources - Test Environment

echo.
echo ============================================================
echo  TEST ENVIRONMENT - SKILLFLOW RESOURCES
echo ============================================================
echo.

REM Vérifier Python
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo   ERROR: Python not found!
    goto error
) else (
    python --version
    echo   OK
)

REM Vérifier python-pptx
echo.
echo [2/5] Checking python-pptx package...
python -c "import pptx; print(f'   OK - Version: {pptx.__version__}')" 2>nul
if %ERRORLEVEL% neq 0 (
    echo   WARNING: python-pptx not installed
    echo   Installing...
    pip install python-pptx
) else (
    echo   OK
)

REM Vérifier le dossier models
echo.
echo [3/5] Checking models directory...
if exist "C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models" (
    echo   OK - Models directory found
    dir "C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models"
) else (
    echo   ERROR: Models directory not found!
    goto error
)

REM Vérifier les scripts
echo.
echo [4/5] Checking generated scripts...
if exist "generate_pptx_with_resources.py" (
    echo   OK - generate_pptx_with_resources.py found
) else (
    echo   ERROR: generate_pptx_with_resources.py not found!
    goto error
)

if exist "orchestrate_resources.py" (
    echo   OK - orchestrate_resources.py found
) else (
    echo   ERROR: orchestrate_resources.py not found!
    goto error
)

REM Vérifier PowerShell
echo.
echo [5/5] Checking PowerShell version...
powershell -Command "Write-Host '   OK - PowerShell ' $PSVersionTable.PSVersion"

echo.
echo ============================================================
echo  TEST RESULTS: ALL OK - Ready to run!
echo ============================================================
echo.
echo Next steps:
echo   1. Run: python orchestrate_resources.py
echo   2. Check output in 04_SPFx folder
echo   3. Review resources_catalog.json
echo.
pause
goto end

:error
echo.
echo ============================================================
echo  TEST FAILED - Fix errors above
echo ============================================================
echo.
pause
exit /b 1

:end
