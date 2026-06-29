@echo off
echo ========================================
echo INSTALLATION DE SKILLFLOW IA
echo ========================================
echo.

echo 1. Creation de l'environnement virtuel...
python -m venv venv
if %errorlevel% neq 0 (
    echo ❌ Python n'est pas installe ou pas dans le PATH
    echo    Allez sur https://www.python.org/downloads/
    echo    Installez Python 3.10 et RECOMMENCEZ
    pause
    exit /b
)

echo 2. Activation de l'environnement...
call venv\Scripts\activate.bat

echo 3. Mise a jour de pip...
python -m pip install --upgrade pip

echo 4. Installation des librairies (peut prendre 5-10 minutes)...
pip install -r requirements.txt

echo.
echo ========================================
echo ✅ INSTALLATION TERMINEE !
echo ========================================
echo.
echo Pour commencer a travailler :
echo 1. cd C:\Users\VotreNom\Documents\SKILLFLOW_IA_2026
echo 2. venv\Scripts\activate
echo 3. Commencez a coder !
pause