#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SCRIPT POUR ORGANISER LE MODÈLE TINYLLAMA
Place et vérifie le modèle au bon endroit
"""

import os
import shutil
from pathlib import Path
import sys

# Couleurs pour l'affichage
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_color(text, color=Colors.BLUE, bold=False):
    """Affiche du texte en couleur"""
    if bold:
        print(f"{Colors.BOLD}{color}{text}{Colors.END}")
    else:
        print(f"{color}{text}{Colors.END}")

def find_model_files():
    """Recherche tous les fichiers de modèle potentiels"""
    print_color("\n🔍 Recherche des fichiers du modèle...", Colors.BLUE, True)
    
    # Extensions de fichiers de modèle
    model_extensions = ['.safetensors', '.bin', '.pt', '.pth']
    
    # Dossiers à explorer
    search_dirs = [
        Path.cwd(),
        Path.cwd() / "models",
        Path.cwd() / "tinyllama-formation-final",
        Path.cwd() / "downloads",
        Path.cwd() / "output",
        Path.home() / "Downloads",
    ]
    
    found_files = {
        'config': [],
        'tokenizer': [],
        'model': [],
        'other': []
    }
    
    for directory in search_dirs:
        if directory.exists():
            print_color(f"  📁 Vérification de {directory}...", Colors.YELLOW)
            
            for file in directory.rglob("*"):
                if file.is_file():
                    name = file.name.lower()
                    
                    # Fichiers de configuration
                    if 'config.json' in name:
                        found_files['config'].append(file)
                    elif 'tokenizer' in name and file.suffix in ['.json', '.model']:
                        found_files['tokenizer'].append(file)
                    # Fichiers de modèle
                    elif any(file.suffix == ext for ext in model_extensions):
                        found_files['model'].append(file)
                    # Autres fichiers importants
                    elif name in ['special_tokens_map.json', 'generation_config.json']:
                        found_files['other'].append(file)
    
    return found_files

def create_model_structure():
    """Crée la structure de dossiers pour le modèle"""
    print_color("\n📁 Création de la structure de dossiers...", Colors.BLUE, True)
    
    # Dossier cible
    target_dir = Path.cwd() / "models" / "tinyllama-formation-final"
    target_dir.mkdir(parents=True, exist_ok=True)
    
    print_color(f"  ✅ Dossier créé: {target_dir}", Colors.GREEN)
    return target_dir

def copy_model_files(found_files, target_dir):
    """Copie les fichiers trouvés vers le bon dossier"""
    print_color("\n📋 Copie des fichiers...", Colors.BLUE, True)
    
    copied = []
    missing = []
    
    # Configuration
    if found_files['config']:
        src = found_files['config'][0]
        dst = target_dir / "config.json"
        shutil.copy2(src, dst)
        copied.append("config.json")
        print_color(f"  ✅ config.json copié depuis {src}", Colors.GREEN)
    else:
        missing.append("config.json")
        print_color("  ❌ config.json non trouvé", Colors.RED)
    
    # Tokenizer
    tokenizer_files = ['tokenizer.json', 'tokenizer_config.json', 'special_tokens_map.json']
    for tokenizer_file in tokenizer_files:
        found = False
        for f in found_files['tokenizer'] + found_files['other']:
            if f.name.lower() == tokenizer_file.lower():
                dst = target_dir / f.name
                shutil.copy2(f, dst)
                copied.append(f.name)
                print_color(f"  ✅ {f.name} copié depuis {f}", Colors.GREEN)
                found = True
                break
        if not found and tokenizer_file != 'special_tokens_map.json':
            print_color(f"  ⚠️ {tokenizer_file} non trouvé", Colors.YELLOW)
    
    # Modèle
    if found_files['model']:
        model_file = found_files['model'][0]
        # Garder l'extension originale
        dst = target_dir / model_file.name
        shutil.copy2(model_file, dst)
        copied.append(model_file.name)
        print_color(f"  ✅ {model_file.name} copié depuis {model_file}", Colors.GREEN)
    else:
        missing.append("fichier modèle (.safetensors/.bin)")
        print_color("  ❌ Fichier modèle non trouvé", Colors.RED)
    
    return copied, missing

def verify_model(target_dir):
    """Vérifie que tous les fichiers nécessaires sont présents"""
    print_color("\n🔍 Vérification du modèle...", Colors.BLUE, True)
    
    required_files = [
        "config.json",
        "tokenizer.json",
        "tokenizer_config.json"
    ]
    
    # Un des fichiers de modèle doit être présent
    model_files = list(target_dir.glob("*.safetensors")) + \
                  list(target_dir.glob("*.bin")) + \
                  list(target_dir.glob("*.pt")) + \
                  list(target_dir.glob("*.pth"))
    
    all_good = True
    
    for req_file in required_files:
        if (target_dir / req_file).exists():
            print_color(f"  ✅ {req_file} présent", Colors.GREEN)
        else:
            print_color(f"  ❌ {req_file} manquant", Colors.RED)
            all_good = False
    
    if model_files:
        print_color(f"  ✅ Fichier modèle présent: {model_files[0].name}", Colors.GREEN)
    else:
        print_color("  ❌ Aucun fichier modèle trouvé", Colors.RED)
        all_good = False
    
    return all_good

def create_dummy_config(target_dir):
    """Crée des fichiers de configuration minimaux si nécessaire"""
    print_color("\n📝 Création de fichiers de configuration...", Colors.BLUE, True)
    
    # Créer config.json minimal
    if not (target_dir / "config.json").exists():
        config = {
            "architectures": ["LlamaForCausalLM"],
            "model_type": "llama",
            "vocab_size": 32000,
            "hidden_size": 2048,
            "intermediate_size": 5504,
            "num_hidden_layers": 22,
            "num_attention_heads": 32,
            "max_position_embeddings": 2048
        }
        import json
        with open(target_dir / "config.json", "w") as f:
            json.dump(config, f, indent=2)
        print_color("  ✅ config.json créé", Colors.GREEN)
    
    # Créer tokenizer_config.json minimal
    if not (target_dir / "tokenizer_config.json").exists():
        tokenizer_config = {
            "tokenizer_class": "LlamaTokenizer",
            "padding_side": "right",
            "truncation_side": "right",
            "model_max_length": 2048
        }
        import json
        with open(target_dir / "tokenizer_config.json", "w") as f:
            json.dump(tokenizer_config, f, indent=2)
        print_color("  ✅ tokenizer_config.json créé", Colors.GREEN)

def main():
    """Fonction principale"""
    print_color("="*60, Colors.HEADER, True)
    print_color("🔧 CONFIGURATION DU MODÈLE TINYLLAMA", Colors.HEADER, True)
    print_color("="*60, Colors.HEADER, True)
    
    # 1. Rechercher les fichiers
    found_files = find_model_files()
    
    # Afficher ce qui a été trouvé
    print_color("\n📊 Résultats de la recherche:", Colors.BLUE, True)
    for category, files in found_files.items():
        if files:
            print_color(f"  {category}: {len(files)} fichier(s)", Colors.GREEN)
        else:
            print_color(f"  {category}: 0 fichier", Colors.YELLOW)
    
    # 2. Créer la structure
    target_dir = create_model_structure()
    
    # 3. Copier les fichiers
    if any(found_files.values()):
        copied, missing = copy_model_files(found_files, target_dir)
        
        if missing:
            print_color(f"\n⚠️ Fichiers manquants: {', '.join(missing)}", Colors.YELLOW)
            
            # Proposer de créer des fichiers de configuration
            response = input("\nVoulez-vous créer des fichiers de configuration minimaux? (o/n): ")
            if response.lower() == 'o':
                create_dummy_config(target_dir)
    else:
        print_color("\n❌ Aucun fichier de modèle trouvé!", Colors.RED)
        print_color("\nVeuillez télécharger le modèle TinyLlama depuis HuggingFace:", Colors.YELLOW)
        print("  huggingface-cli download TinyLlama/TinyLlama-1.1B-Chat-v1.0 --local-dir ./models/tinyllama-formation-final")
        
        # Créer des fichiers vides pour la structure
        response = input("\nVoulez-vous créer une structure vide pour le modèle? (o/n): ")
        if response.lower() == 'o':
            target_dir.mkdir(parents=True, exist_ok=True)
            create_dummy_config(target_dir)
    
    # 4. Vérification finale
    print_color("\n" + "="*60, Colors.HEADER, True)
    print_color("🔍 VÉRIFICATION FINALE", Colors.HEADER, True)
    print_color("="*60, Colors.HEADER, True)
    
    if verify_model(target_dir):
        print_color("\n✅ Modèle prêt à l'emploi!", Colors.GREEN, True)
        print_color(f"📁 Emplacement: {target_dir}", Colors.BLUE)
        print_color("\nPour lancer l'application:", Colors.BOLD)
        print("  streamlit run app.py")
    else:
        print_color("\n❌ Configuration incomplète!", Colors.RED, True)
        print_color("\nActions recommandées:", Colors.YELLOW)
        print("1. Téléchargez le modèle depuis HuggingFace:")
        print("   huggingface-cli download TinyLlama/TinyLlama-1.1B-Chat-v1.0 --local-dir ./models/tinyllama-formation-final")
        print("\n2. Ou placez manuellement vos fichiers dans:")
        print(f"   {target_dir}")
        print("\n3. Exécutez à nouveau ce script:")
        print("   python setup_model.py")

if __name__ == "__main__":
    main()