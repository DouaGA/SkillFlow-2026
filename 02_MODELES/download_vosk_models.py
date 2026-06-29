#!/usr/bin/env python3
"""
Download Vosk speech models for French and English.
These are REQUIRED for speech recognition to work.
"""

import urllib.request
import zipfile
import os
from pathlib import Path

# Create models directory
models_dir = Path("skillflow_formation_ia/models")
models_dir.mkdir(exist_ok=True)

print("\n" + "="*80)
print("DOWNLOADING VOSK MODELS")
print("="*80 + "\n")

models_to_download = [
    {
        "name": "French (Small)",
        "file": "vosk-model-small-fr-0.22.zip",
        "url": "https://alphacephei.com/vosk/models/vosk-model-small-fr-0.22.zip",
        "extract_dir": "vosk-model-small-fr-0.22"
    },
    {
        "name": "English (Small)",
        "file": "vosk-model-small-en-us-0.15.zip",
        "url": "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip",
        "extract_dir": "vosk-model-small-en-us-0.15"
    }
]

for model in models_to_download:
    zipfile_path = models_dir / model["file"]
    model_path = models_dir / model["extract_dir"]
    
    # Skip if already exists
    if model_path.exists():
        print(f"✅ {model['name']:25} - ALREADY EXISTS at {model_path}")
        continue
    
    print(f"📥 {model['name']:25} - Downloading from {model['url'][:50]}...")
    
    try:
        # Download
        urllib.request.urlretrieve(model['url'], zipfile_path)
        print(f"   ✅ Downloaded ({zipfile_path.stat().st_size / 1024 / 1024:.1f} MB)")
        
        # Extract
        print(f"   📦 Extracting to {model_path}...")
        with zipfile.ZipFile(zipfile_path, 'r') as zip_ref:
            zip_ref.extractall(models_dir)
        print(f"   ✅ Extracted\n")
        
        # Cleanup zip
        zipfile_path.unlink()
        
    except Exception as e:
        print(f"   ❌ Error: {e}\n")
        continue

print("="*80)
print("VERIFICATION")
print("="*80 + "\n")

print(f"Models directory: {models_dir}\n")
for model_dir in models_dir.glob("vosk-model-*"):
    if model_dir.is_dir():
        files = list(model_dir.glob("*"))
        print(f"✅ {model_dir.name} ({len(files)} items)")

print("\n" + "="*80 + "\n")
