import os
from pathlib import Path

print("🔍 RECHERCHE DE TON MODÈLE checkpoint_1000.pt")
print("="*60)

# Parcourir tous les dossiers à partir du dossier courant
found_files = []

for root, dirs, files in os.walk(Path.cwd()):
    for file in files:
        if file == "checkpoint_1000.pt":
            full_path = Path(root) / file
            size_mb = full_path.stat().st_size / (1024 * 1024)
            found_files.append((full_path, size_mb))
            print(f"✅ Trouvé: {full_path}")
            print(f"   Taille: {size_mb:.2f} MB")

if not found_files:
    print("❌ Aucun fichier checkpoint_1000.pt trouvé!")
    
    # Cherche d'autres fichiers de modèle
    print("\n🔍 Recherche d'autres fichiers de modèle...")
    model_extensions = ['.pt', '.bin', '.safetensors', '.pth']
    
    for root, dirs, files in os.walk(Path.cwd()):
        for file in files:
            if any(file.endswith(ext) for ext in model_extensions):
                full_path = Path(root) / file
                size_mb = full_path.stat().st_size / (1024 * 1024)
                print(f"📦 Autre modèle: {full_path} ({size_mb:.2f} MB)")
else:
    print("\n" + "="*60)
    print("📋 INSTRUCTIONS:")
    print("="*60)
    for path, size in found_files:
        print(f"\n1. Crée le dossier modèle:")
        print(f"   mkdir -p models/tinyllama-formation-final")
        print(f"\n2. Copie ton modèle:")
        print(f"   cp \"{path}\" models/tinyllama-formation-final/")
        print(f"\n3. Vérifie que le fichier est bien copié:")
        print(f"   ls -la models/tinyllama-formation-final/")