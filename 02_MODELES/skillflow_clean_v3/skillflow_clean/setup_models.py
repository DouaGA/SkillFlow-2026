import os
import urllib.request
import zipfile
from pathlib import Path

def download_vosk():
    vosk_url = "https://alphacephei.com/vosk/models/vosk-model-small-fr-0.22.zip"
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    vosk_dir = models_dir / "vosk-model-small-fr-0.22"
    
    if vosk_dir.exists():
        print("Vosk model already exists.")
        return
        
    zip_path = models_dir / "vosk-model-small-fr-0.22.zip"
    print("Downloading Vosk model (French)...")
    urllib.request.urlretrieve(vosk_url, zip_path)
    print("Extracting Vosk model...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(models_dir)
    os.remove(zip_path)
    print("Vosk model ready.")

def download_llm():
    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        print("Please install huggingface_hub: pip install huggingface_hub")
        return
        
    models_dir = Path("models")
    llm_dir = models_dir / "checkpoint-5"
    if llm_dir.exists() and (llm_dir / "config.json").exists():
        print("LLM model already exists.")
        return
        
    print("Downloading TinyLlama to models/checkpoint-5...")
    # Télécharge TinyLlama
    snapshot_download(repo_id="TinyLlama/TinyLlama-1.1B-Chat-v1.0", local_dir=str(llm_dir), local_dir_use_symlinks=False)
    print("LLM model ready.")

if __name__ == "__main__":
    download_vosk()
    download_llm()
