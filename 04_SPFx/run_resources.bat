@echo off
REM ============================================================
REM Lanceur - Ressources SkillFlow PPTX + SharePoint
REM ============================================================

setlocal enabledelayedexpansion

cd /d "c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx"

REM Vérifier Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Python n'est pas installé ou non accessible
    pause
    exit /b 1
)

REM Vérifier que le script existe
if not exist "quick_start.py" (
    echo ❌ Fichier quick_start.py non trouvé
    pause
    exit /b 1
)

REM Lancer le script avec les arguments passés
if "%~1"=="" (
    REM Mode interactif
    python quick_start.py
) else (
    REM Mode avec arguments
    python quick_start.py %*
)

pause
