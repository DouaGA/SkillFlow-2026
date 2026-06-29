# check_model.py
import torch
from pathlib import Path

# Chemin vers ton modèle
model_path = Path("models/tinyllama-formation-final/checkpoint_1000.pt")

if model_path.exists():
    size_mb = model_path.stat().st_size / (1024 * 1024)
    print(f"✅ Modèle trouvé: {model_path}")
    print(f"📊 Taille: {size_mb:.2f} MB")
    
    # Essaie de charger légèrement
    try:
        checkpoint = torch.load(model_path, map_location='cpu')
        print("✅ Fichier modèle valide")
        print(f"📦 Clés dans le checkpoint: {list(checkpoint.keys())}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
else:
    print(f"❌ Modèle non trouvé dans {model_path}")