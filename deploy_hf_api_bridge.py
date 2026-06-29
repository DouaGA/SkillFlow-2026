#!/usr/bin/env python3
"""
Injecte le bridge FastAPI dans le Space Hugging Face DGalai/Skillflow
"""
import sys
import re
from huggingface_hub import HfApi, hf_hub_download

REPO_ID = "DGalai/Skillflow"
REPO_TYPE = "space"
TARGET_FILE = "app.py"

API_BRIDGE = '''
# ── API Bridge Sentinel (pour le Chatbot SharePoint) ──────────────────────
import threading as _t
import uvicorn as _uvicorn
from fastapi import FastAPI as _FastAPI
from pydantic import BaseModel as _BM

_api_app = _FastAPI()

class _ChatReq(_BM):
    prompt: str
    context: str = ""
    user_email: str = ""
    user_role: str = ""

@_api_app.post("/api/chat")
async def _api_chat(r: _ChatReq):
    try:
        engine = get_engine_v3()
        reply = engine.generate(r.prompt, context=r.context)
        return {"success": True, "ai_response": reply}
    except Exception as ex:
        return {"success": False, "error": str(ex)}

@_api_app.get("/api/health")
async def _api_health():
    return {"status": "up", "service": "SkillFlow Formation IA"}

def _run_api():
    _uvicorn.run(_api_app, host="0.0.0.0", port=7860, log_level="error")

if not any(t.name == "_sentinel_bridge" for t in _t.enumerate()):
    _t.Thread(target=_run_api, name="_sentinel_bridge", daemon=True).start()
# ──────────────────────────────────────────────────────────────────────────
'''

def main():
    api = HfApi()
    
    # Check auth
    try:
        user = api.whoami()
        print(f"✅ Connecté en tant que: {user['name']}")
    except Exception as e:
        print(f"❌ Non authentifié: {e}")
        print("\n👉 Lancez d'abord: huggingface-cli login")
        print("   Puis entrez votre token HF avec droits Write")
        sys.exit(1)
    
    # Download current app.py
    print(f"📥 Téléchargement de {TARGET_FILE} depuis {REPO_ID}...")
    try:
        local_path = hf_hub_download(
            repo_id=REPO_ID,
            filename=TARGET_FILE,
            repo_type=REPO_TYPE,
        )
        with open(local_path, "r", encoding="utf-8") as f:
            content = f.read()
        print(f"✅ Fichier téléchargé ({len(content)} chars)")
    except Exception as e:
        print(f"❌ Erreur téléchargement: {e}")
        sys.exit(1)
    
    # Check if already patched
    if "_sentinel_bridge" in content:
        print("ℹ️  Le bridge API est déjà présent dans app.py")
        return
    
    # Find insertion point: after last import block
    # Insert after "from core.sharepoint_service import SHAREPOINT" if it exists
    # Otherwise after the last "from core." or "from data." import
    insert_after = None
    patterns = [
        r"from core\.sharepoint_service import SHAREPOINT",
        r"from data\.courses import \(",
        r"from core\.\w+ import \w+",
    ]
    
    for pattern in patterns:
        matches = list(re.finditer(pattern, content))
        if matches:
            last_match = matches[-1]
            # Find end of that line
            end_of_line = content.find("\n", last_match.end())
            if end_of_line != -1:
                insert_after = end_of_line + 1
            break
    
    if insert_after is None:
        # Fallback: insert after all imports
        lines = content.split("\n")
        for i, line in enumerate(lines):
            if line.startswith("import ") or line.startswith("from "):
                insert_after_line = i
        insert_after = sum(len(l) + 1 for l in lines[:insert_after_line + 1])
    
    # Inject
    new_content = content[:insert_after] + API_BRIDGE + content[insert_after:]
    
    # Save to temp file
    temp_path = "app_patched.py"
    with open(temp_path, "w", encoding="utf-8") as f:
        f.write(new_content)
    print(f"✅ Fichier modifié sauvegardé ({len(new_content)} chars)")
    
    # Upload to HF
    print(f"🚀 Upload vers {REPO_ID}/{TARGET_FILE}...")
    try:
        api.upload_file(
            path_or_fileobj=temp_path,
            path_in_repo=TARGET_FILE,
            repo_id=REPO_ID,
            repo_type=REPO_TYPE,
            commit_message="Add FastAPI bridge for Sentinel/SharePoint chatbot integration",
        )
        print("✅ Bridge API injecté avec succès dans le Space Hugging Face!")
        print(f"🌍 Vérifiez: https://huggingface.co/spaces/{REPO_ID}")
    except Exception as e:
        print(f"❌ Erreur upload: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
