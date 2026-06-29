@echo off
setlocal enabledelayedexpansion

echo =======================================================
echo     SkillFlow - Deploiement vers Hugging Face
echo =======================================================

:: 1. Vérifier Git LFS
git lfs version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERREUR] Git LFS n'est pas installe sur votre systeme.
    echo Veuillez le telecharger ici : https://git-lfs.github.com/
    pause
    exit /b
)

:: 2. Demander Username
if "%HF_USER%"=="" set /p HF_USER="Entrez votre nom d'utilisateur Hugging Face : "

:: 3. Git LFS Install
git lfs install

:: 4. Cloner le Space
set SPACE_URL=https://huggingface.co/spaces/%HF_USER%/skillflow
echo Clonage du Space : %SPACE_URL%
if exist hf_deploy rd /s /q hf_deploy
git clone %SPACE_URL% hf_deploy

if %errorlevel% neq 0 (
    echo [ERREUR] Impossible de cloner le Space. 
    echo Assurez-vous d'avoir cree le Space '%HF_USER%/skillflow' sur HF avant.
    pause
    exit /b
)

:: 5. Copier les fichiers
echo Copie des fichiers vers hf_deploy...

copy app.py hf_deploy\
copy requirements_hf.txt hf_deploy\requirements.txt
copy README.md hf_deploy\
copy .gitattributes hf_deploy\
copy Dockerfile hf_deploy\
xcopy .streamlit hf_deploy\.streamlit /E /I /Y

:: Core complet
xcopy core hf_deploy\core /E /I /Y

:: Data filtré
mkdir hf_deploy\data
copy data\__init__.py hf_deploy\data\
copy data\courses.py hf_deploy\data\
copy data\library_index.json hf_deploy\data\
xcopy data\formations_json hf_deploy\data\formations_json /E /I /Y

:: 6. Git Push
cd hf_deploy
git add .
git commit -m "deploy skillflow IA"
git push origin main

:: 7. Afficher URL
echo.
echo =======================================================
echo Deploiement termine !
echo URL : https://huggingface.co/spaces/%HF_USER%/skillflow
echo =======================================================
cd ..
