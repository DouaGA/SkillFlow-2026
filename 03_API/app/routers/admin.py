from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
import subprocess
import os
import logging
from typing import List

router = APIRouter()
logger = logging.getLogger(__name__)

class ScrapeRequest(BaseModel):
    subjects: str

class EnrichRequest(BaseModel):
    # No params needed as it processes all raw files
    pass

# Update these paths to match your environment
MODELS_DIR = r"c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia"

def run_script(script_name: str, args: List[str] = None):
    try:
        script_path = os.path.join(MODELS_DIR, script_name)
        if not os.path.exists(script_path):
            raise FileNotFoundError(f"Script not found: {script_path}")
        
        cmd = ["python", script_name]
        if args:
            cmd.extend(args)
            
        logger.info(f"Running script: {' '.join(cmd)} in {MODELS_DIR}")
        
        # Execute in Background so it doesn't block FastAPI
        process = subprocess.Popen(
            cmd,
            cwd=MODELS_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return process
    except Exception as e:
        logger.error(f"Error running script {script_name}: {e}")
        return None

@router.post("/scrape")
async def run_scraper(request: ScrapeRequest, background_tasks: BackgroundTasks):
    """Lancement du scraper multi-sources"""
    try:
        background_tasks.add_task(run_script, "mega_scraper_skillflow.py", [request.subjects])
        return {"status": "success", "message": f"Scraping démarré pour : {request.subjects}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/enrich")
async def run_enricher(background_tasks: BackgroundTasks):
    """Lancement de l'enrichisseur IA"""
    try:
        background_tasks.add_task(run_script, "enrichir_formations.py")
        return {"status": "success", "message": "Enrichissement IA démarré"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
