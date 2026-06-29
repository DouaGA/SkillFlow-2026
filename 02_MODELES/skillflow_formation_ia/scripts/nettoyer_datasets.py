#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NETTOYAGE DES DATASETS - Garde uniquement les fichiers essentiels
"""

import os
import shutil
from pathlib import Path
from datetime import datetime

def nettoyer_datasets():
    """Nettoie le dossier data/01_processed/"""
    
    data_dir = Path("data/01_processed")
    if not data_dir.exists():
        print("❌ Dossier data/01_processed/ non trouvé")
        return
    
    # Fichiers à GARDER (essentiels)
    a_garder = {
        # Datasets principaux
        "training_data_qualite.jsonl",      # 74k exemples - meilleur dataset
        "validation_data_qualite.jsonl",    # 8k exemples - validation
        "training_data_final.jsonl",        # 4.5k exemples - backup
        "formations_reelles.json",          # Formations réelles
        "training_data_complet.jsonl",      # 97 formations IA complètes
        
        # Scripts utilitaires
        "2_merge_datasets.py",
        
        # Stats (optionnel)
        "dataset_stats.json",
    }
    
    # Dossiers à GARDER
    dossiers_a_garder = {
        "datasets",          # Dossier des datasets (si existant)
    }
    
    print("="*60)
    print("🧹 NETTOYAGE DE data/01_processed/")
    print("="*60)
    print(f"\n📁 Dossier: {data_dir}")
    
    # Compter avant
    fichiers_avant = list(data_dir.glob("*"))
    print(f"\n📊 Avant nettoyage: {len(fichiers_avant)} fichiers/dossiers")
    
    # Liste des fichiers à supprimer
    a_supprimer = []
    for item in data_dir.iterdir():
        nom = item.name
        
        # Garder les dossiers spécifiés
        if item.is_dir():
            if nom in dossiers_a_garder:
                print(f"   ✅ Gardé: {nom}/")
            else:
                a_supprimer.append(item)
                print(f"   ❌ Supprimé: {nom}/")
        
        # Garder les fichiers spécifiés
        elif item.is_file():
            if nom in a_garder:
                print(f"   ✅ Gardé: {nom}")
            else:
                a_supprimer.append(item)
                print(f"   ❌ Supprimé: {nom}")
    
    # Demander confirmation
    if a_supprimer:
        print(f"\n⚠️ {len(a_supprimer)} fichiers/dossiers vont être supprimés.")
        reponse = input("Continuer? (oui/non): ").strip().lower()
        
        if reponse in ['oui', 'o', 'yes', 'y']:
            # Créer un dossier de backup
            backup_dir = data_dir / f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            print(f"\n📦 Création du backup dans: {backup_dir}")
            backup_dir.mkdir(exist_ok=True)
            
            # Déplacer les fichiers vers backup (au lieu de supprimer)
            for item in a_supprimer:
                shutil.move(str(item), str(backup_dir / item.name))
                print(f"   📦 Déplacé: {item.name}")
            
            print(f"\n✅ Nettoyage terminé!")
            print(f"   💾 Backup sauvegardé dans: {backup_dir}")
            
            # Afficher ce qui reste
            fichiers_apres = list(data_dir.glob("*"))
            print(f"\n📊 Après nettoyage: {len(fichiers_apres)} fichiers/dossiers")
            print("\n📁 Fichiers restants:")
            for item in sorted(fichiers_apres):
                if item.is_file():
                    taille = item.stat().st_size / (1024*1024)
                    print(f"   ✅ {item.name} ({taille:.2f} Mo)")
                else:
                    print(f"   📁 {item.name}/")
        else:
            print("❌ Nettoyage annulé.")
    else:
        print("\n✅ Aucun fichier à nettoyer.")

def lister_tous_les_fichiers():
    """Liste tous les fichiers avec leur taille pour information"""
    
    data_dir = Path("data/01_processed")
    if not data_dir.exists():
        print("❌ Dossier non trouvé")
        return
    
    print("\n" + "="*60)
    print("📋 LISTE COMPLÈTE DES FICHIERS")
    print("="*60)
    
    fichiers = []
    for item in data_dir.iterdir():
        if item.is_file():
            taille = item.stat().st_size / (1024*1024)
            fichiers.append((taille, item.name))
    
    fichiers.sort(reverse=True)
    
    print(f"\n{'Taille (Mo)':<12} {'Nom du fichier'}")
    print("-"*50)
    for taille, nom in fichiers:
        print(f"{taille:<12.2f} {nom}")
    
    print(f"\nTotal: {len(fichiers)} fichiers")

if __name__ == "__main__":
    print("="*60)
    print("SKILLFLOW - NETTOYAGE DES DATASETS")
    print("="*60)
    
    # D'abord lister tous les fichiers
    lister_tous_les_fichiers()
    
    print("\n")
    reponse = input("Voulez-vous nettoyer? (oui/non): ").strip().lower()
    
    if reponse in ['oui', 'o', 'yes', 'y']:
        nettoyer_datasets()
    else:
        print("Nettoyage annulé.")