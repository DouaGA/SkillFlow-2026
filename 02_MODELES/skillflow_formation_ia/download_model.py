#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SCRIPT POUR TÉLÉCHARGER AUTOMATIQUEMENT LE MODÈLE
"""

import os
from pathlib import Path
import subprocess
import sys

def download_model():
    """Télécharge le modèle TinyLlama depuis HuggingFace"""
    
    print("="*60)
    print("📥 TÉLÉCHARGEMENT DU MODÈLE TINYLLAMA")
    print("="*60)
    
    # Dossier cible
    target_dir = Path.cwd() / "models" / "tinyllama-formation-final"
    target_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n📁 Dossier cible: {target_dir}")
    
    # Vérifier si huggingface-cli est installé
    try:
        subprocess.run(["huggingface-cli", "--help"], capture_output=True)
    except FileNotFoundError:
        print("\n❌ huggingface-cli non trouvé!")
        print("Installation...")
        subprocess.run([sys.executable, "-m", "pip", "install", "huggingface_hub"])
    
    print("\n🔄 Téléchargement en cours...")
    print("   Modèle: TinyLlama/TinyLlama-1.1B-Chat-v1.0")
    
    # Commande de téléchargement
    cmd = [
        "huggingface-cli", "download",
        "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
        "--local-dir", str(target_dir),
        "--local-dir-use-symlinks", "False"
    ]
    
    try:
        result = subprocess.run(cmd)
        if result.returncode == 0:
            print("\n✅ Téléchargement terminé!")
            return True
        else:
            print("\n❌ Erreur lors du téléchargement")
            return False
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        return False

if __name__ == "__main__":
    download_model()