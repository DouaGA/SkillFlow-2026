#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CONFIGURATION AUTOMATIQUE DU MODÈLE
"""

import os
import shutil
from pathlib import Path

def setup_model():
    """Configure automatiquement le modèle"""
    
    print("="*60)
    print("🔧 CONFIGURATION DU MODÈLE LOCAL")
    print("="*60)
    
    # 1. Cherche le fichier checkpoint_1000.pt
    print("\n🔍 Recherche de checkpoint_1000.pt...")
    
    found_checkpoints = []
    for root, dirs, files in os.walk(Path.cwd()):
        for file in files:
            if file == "checkpoint_1000.pt":
                found_checkpoints.append(Path(root) / file)
    
    if not found_checkpoints:
        print("❌ Aucun checkpoint_1000.pt trouvé!")
        return False
    
    # Affiche les fichiers trouvés
    print(f"\n✅ {len(found_checkpoints)} fichier(s) trouvé(s):")
    for i, path in enumerate(found_checkpoints, 1):
        size = path.stat().st_size / (1024 * 1024)
        print(f"   {i}. {path} ({size:.2f} MB)")
    
    # Demande lequel utiliser
    if len(found_checkpoints) > 1:
        choice = input("\n📌 Quel fichier utiliser? (entrez le numéro): ")
        try:
            idx = int(choice) - 1
            source_path = found_checkpoints[idx]
        except:
            print("Choix invalide, utilisation du premier")
            source_path = found_checkpoints[0]
    else:
        source_path = found_checkpoints[0]
    
    # 2. Crée le dossier cible
    target_dir = Path.cwd() / "models" / "tinyllama-formation-final"
    target_dir.mkdir(parents=True, exist_ok=True)
    print(f"\n📁 Dossier cible: {target_dir}")
    
    # 3. Copie le modèle
    target_file = target_dir / "checkpoint_1000.pt"
    print(f"\n📋 Copie de {source_path} vers {target_file}...")
    shutil.copy2(source_path, target_file)
    print("✅ Modèle copié!")
    
    # 4. Cherche le tokenizer.json
    print("\n🔍 Recherche de tokenizer.json...")
    tokenizer_found = False
    for root, dirs, files in os.walk(Path.cwd()):
        if "tokenizer.json" in files:
            tokenizer_src = Path(root) / "tokenizer.json"
            tokenizer_dst = target_dir / "tokenizer.json"
            shutil.copy2(tokenizer_src, tokenizer_dst)
            print(f"✅ Tokenizer trouvé et copié depuis {tokenizer_src}")
            tokenizer_found = True
            break
    
    if not tokenizer_found:
        print("⚠️ tokenizer.json non trouvé!")
    
    # 5. Crée config.json si nécessaire
    config_file = target_dir / "config.json"
    if not config_file.exists():
        print("\n📝 Création de config.json...")
        config = {
            "architectures": ["LlamaForCausalLM"],
            "model_type": "llama",
            "vocab_size": 32000,
            "hidden_size": 2048,
            "intermediate_size": 5504,
            "num_hidden_layers": 22,
            "num_attention_heads": 32,
            "max_position_embeddings": 2048,
            "torch_dtype": "float32"
        }
        import json
        with open(config_file, "w") as f:
            json.dump(config, f, indent=2)
        print("✅ config.json créé")
    
    # 6. Vérification finale
    print("\n" + "="*60)
    print("🔍 VÉRIFICATION FINALE")
    print("="*60)
    
    required_files = ["checkpoint_1000.pt", "tokenizer.json", "config.json"]
    all_ok = True
    
    for file in required_files:
        if (target_dir / file).exists():
            size = (target_dir / file).stat().st_size / (1024 * 1024)
            print(f"✅ {file} présent ({size:.2f} MB)")
        else:
            print(f"❌ {file} manquant")
            all_ok = False
    
    if all_ok:
        print("\n🎉 TOUT EST PRÊT!")
        print(f"\n📁 Ton modèle est dans: {target_dir}")
        print("\n🚀 Pour lancer l'application:")
        print("   streamlit run app.py")
    else:
        print("\n⚠️ Configuration incomplète!")
    
    return all_ok

if __name__ == "__main__":
    setup_model()