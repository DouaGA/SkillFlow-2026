from pathlib import Path
import json

print("🔍 VÉRIFICATION DES DONNÉES")
print("="*50)

# 1. Vérifier les données brutes
raw_dir = Path("data/00_raw")
print(f"\n📁 Fichiers bruts dans {raw_dir}:")
if raw_dir.exists():
    for f in raw_dir.glob("*"):
        if f.is_file():
            size = f.stat().st_size / 1024
            print(f"  ✅ {f.name} ({size:.1f} KB)")

# 2. Vérifier les données traitées
processed_dir = Path("data/01_processed")
print(f"\n📁 Fichiers traités dans {processed_dir}:")
if processed_dir.exists():
    for f in processed_dir.glob("*.json*"):
        if f.is_file():
            size = f.stat().st_size / 1024
            print(f"  ✅ {f.name} ({size:.1f} KB)")
            
            # Afficher un extrait
            if f.name == "training_stats.json":
                with open(f) as jf:
                    stats = json.load(jf)
                print(f"     → {stats.get('total_exemples', 0)} exemples")

# 3. Vérifier les données tokenisées
tokenized_dir = Path("data/02_tokenized")
print(f"\n📁 Données tokenisées dans {tokenized_dir}:")
if tokenized_dir.exists():
    for f in tokenized_dir.glob("*.pt"):
        size = f.stat().st_size / 1024 / 1024
        print(f"  ✅ {f.name} ({size:.1f} MB)")