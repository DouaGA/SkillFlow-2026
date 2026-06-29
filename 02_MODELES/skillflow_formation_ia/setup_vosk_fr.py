#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script pour télécharger et configurer les modèles Vosk français
Résout les problèmes de reconnaissance vocale en français
"""

import os
import sys
import json
import requests
import zipfile
from pathlib import Path
from urllib.parse import urljoin

def download_file(url, dest_path, chunk_size=8192):
    """Télécharge un fichier avec barre de progression"""
    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        total_size = int(response.headers.get('content-length', 0))
        
        with open(dest_path, 'wb') as f:
            downloaded = 0
            for chunk in response.iter_content(chunk_size=chunk_size):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size:
                        percent = (downloaded / total_size) * 100
                        print(f"   Progression: {percent:.1f}% ({downloaded/1024/1024:.1f}MB/{total_size/1024/1024:.1f}MB)")
        
        print(f"✅ Téléchargement réussi: {dest_path}")
        return True
    except Exception as e:
        print(f"❌ Erreur téléchargement: {e}")
        return False

def extract_zip(zip_path, extract_to):
    """Extrait une archive ZIP"""
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print(f"✅ Extraction réussie: {zip_path}")
        return True
    except Exception as e:
        print(f"❌ Erreur extraction: {e}")
        return False

def setup_vosk_fr():
    """Configure les modèles Vosk français"""
    print("=" * 60)
    print("🎤 VOSK FRANÇAIS - Configuration")
    print("=" * 60)
    
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    
    # Vérifie les modèles existants
    fr_models = list(models_dir.glob("vosk-model-*-fr-*"))
    if fr_models:
        print(f"\n✅ Modèle(s) français détecté(s):")
        for model in fr_models:
            print(f"   • {model.name}")
        return True
    
    print("\n📥 Aucun modèle français trouvé. Téléchargement en cours...\n")
    
    # URLs des modèles français (priorité: petit puis complet)
    urls_modeles = [
        {
            "name": "vosk-model-small-fr-0.22",
            "url": "https://alphacephei.com/vosk/models/vosk-model-small-fr-0.22.zip",
            "description": "Petit modèle (38MB) - Plus rapide"
        },
        {
            "name": "vosk-model-fr-0.22",
            "url": "https://alphacephei.com/vosk/models/vosk-model-fr-0.22.zip",
            "description": "Modèle complet (140MB) - Plus précis"
        },
    ]
    
    for i, model_info in enumerate(urls_modeles, 1):
        print(f"\n[{i}/{len(urls_modeles)}] {model_info['name']}")
        print(f"Description: {model_info['description']}")
        print(f"URL: {model_info['url']}")
        
        zip_path = models_dir / f"{model_info['name']}.zip"
        
        # Télécharger
        print(f"⏳ Téléchargement {model_info['name']}...")
        if download_file(model_info['url'], zip_path):
            # Extraire
            print(f"⏳ Extraction {model_info['name']}...")
            if extract_zip(zip_path, models_dir):
                # Nettoyer
                try:
                    zip_path.unlink()
                    print(f"🧹 Archive temporaire supprimée")
                except:
                    pass
                
                print(f"\n✅ {model_info['name']} configuré avec succès!")
                return True
        
        # Continuer avec le modèle suivant si celui-ci échoue
        if i < len(urls_modeles):
            print(f"⚠️  Modèle {model_info['name']} échoué. Essai suivant...\n")
    
    print("\n❌ Aucun modèle français n'a pu être téléchargé")
    print("💡 Vérifiez votre connexion internet ou téléchargez manuellement de:")
    print("   https://alphacephei.com/vosk/models/")
    return False

def test_vosk():
    """Teste la configuration Vosk"""
    print("\n" + "=" * 60)
    print("🧪 Test de Vosk")
    print("=" * 60)
    
    try:
        import vosk
        print("✅ Vosk importé avec succès")
        
        # Chercher un modèle
        models_dir = Path("models")
        fr_models = list(models_dir.glob("vosk-model-*-fr-*"))
        
        if fr_models:
            model_path = str(fr_models[0])
            print(f"✅ Modèle trouvé: {Path(model_path).name}")
            
            # Essayer charger
            vosk.SetLogLevel(-1)
            model = vosk.Model(model_path)
            print(f"✅ Modèle chargé avec succès")
            
            recognizer = vosk.KaldiRecognizer(model, 16000)
            print(f"✅ Recognizer initialisé")
            
            print(f"\n✅ Vosk est configuré et fonctionnel!")
            return True
        else:
            print(f"❌ Aucun modèle français trouvé dans {models_dir}")
            return False
    
    except ImportError:
        print("❌ Vosk n'est pas installé.")
        print("   Installez avec: pip install vosk")
        return False
    except Exception as e:
        print(f"❌ Erreur test: {e}")
        return False

if __name__ == "__main__":
    try:
        # Configurer Vosk
        if setup_vosk_fr():
            # Tester
            test_vosk()
            print("\n" + "=" * 60)
            print("✅ Configuration complète!")
            print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("❌ Configuration échouée")
            print("=" * 60)
            sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\n❌ Interruption utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        sys.exit(1)
