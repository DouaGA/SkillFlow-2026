#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analyse tous les fichiers de données dans data/01_processed/
Pour déterminer quel dataset est le meilleur pour le fine-tuning
"""

import json
from pathlib import Path
import os

def analyser_fichier(chemin):
    """Analyse un fichier de données"""
    try:
        if chemin.suffix == '.jsonl':
            with open(chemin, 'r', encoding='utf-8') as f:
                lignes = f.readlines()
                exemples = [json.loads(ligne) for ligne in lignes]
        elif chemin.suffix == '.json':
            with open(chemin, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    exemples = data
                elif isinstance(data, dict) and 'train' in data:
                    exemples = data['train']
                else:
                    exemples = [data]
        else:
            return None
        
        # Statistiques
        stats = {
            "fichier": chemin.name,
            "taille_mo": chemin.stat().st_size / (1024 * 1024),
            "nb_exemples": len(exemples),
            "types": {},
            "domaines": {},
            "longueur_moyenne": 0,
            "longueur_min": float('inf'),
            "longueur_max": 0
        }
        
        total_longueur = 0
        for ex in exemples:
            # Récupérer le texte
            texte = ex.get("text", ex.get("output", ex.get("content", "")))
            if not texte:
                texte = str(ex)
            
            longueur = len(texte)
            total_longueur += longueur
            if longueur < stats["longueur_min"]:
                stats["longueur_min"] = longueur
            if longueur > stats["longueur_max"]:
                stats["longueur_max"] = longueur
            
            # Type
            type_ex = ex.get("type", "inconnu")
            stats["types"][type_ex] = stats["types"].get(type_ex, 0) + 1
            
            # Domaine
            domaine = ex.get("domaine", ex.get("source", "inconnu"))
            if domaine and domaine != "inconnu":
                stats["domaines"][domaine] = stats["domaines"].get(domaine, 0) + 1
        
        if exemples:
            stats["longueur_moyenne"] = total_longueur / len(exemples)
        
        return stats
        
    except Exception as e:
        return {"fichier": chemin.name, "erreur": str(e)}


def analyser_tous_les_datasets():
    """Analyse tous les fichiers dans data/01_processed/"""
    
    data_dir = Path("data/01_processed")
    if not data_dir.exists():
        print("❌ Dossier data/01_processed/ non trouvé")
        return
    
    fichiers = []
    
    # Tous les fichiers JSON et JSONL
    for ext in ['*.json', '*.jsonl']:
        fichiers.extend(data_dir.glob(ext))
    
    # Trier par taille décroissante
    fichiers.sort(key=lambda f: f.stat().st_size, reverse=True)
    
    print("="*80)
    print("ANALYSE DES DATASETS DANS data/01_processed/")
    print("="*80)
    
    results = []
    for f in fichiers:
        print(f"\n📄 {f.name}")
        print("-"*50)
        stats = analyser_fichier(f)
        
        if stats and "erreur" not in stats:
            print(f"   📦 Taille: {stats['taille_mo']:.2f} Mo")
            print(f"   📝 Exemples: {stats['nb_exemples']}")
            print(f"   📏 Longueur moyenne: {stats['longueur_moyenne']:.0f} caractères")
            print(f"   📏 Longueur min: {stats['longueur_min']}")
            print(f"   📏 Longueur max: {stats['longueur_max']}")
            print(f"   🏷️ Types: {dict(list(stats['types'].items())[:5])}")
            print(f"   🌍 Domaines: {dict(list(stats['domaines'].items())[:5])}")
            results.append(stats)
        elif stats and "erreur" in stats:
            print(f"   ❌ Erreur: {stats['erreur']}")
    
    # Classement
    print("\n" + "="*80)
    print("CLASSEMENT DES DATASETS")
    print("="*80)
    
    # Trier par nombre d'exemples
    results.sort(key=lambda x: x.get("nb_exemples", 0), reverse=True)
    
    print("\n🏆 MEILLEURS DATASETS PAR NOMBRE D'EXEMPLES:")
    for i, r in enumerate(results[:5], 1):
        print(f"   {i}. {r['fichier']}: {r['nb_exemples']} exemples ({r['taille_mo']:.2f} Mo)")
    
    # Trier par taille
    results.sort(key=lambda x: x.get("taille_mo", 0), reverse=True)
    
    print("\n🏆 MEILLEURS DATASETS PAR TAILLE:")
    for i, r in enumerate(results[:5], 1):
        print(f"   {i}. {r['fichier']}: {r['taille_mo']:.2f} Mo")
    
    # Recommandation
    print("\n" + "="*80)
    print("🎯 RECOMMANDATION")
    print("="*80)
    
    meilleur = results[0] if results else None
    if meilleur:
        print(f"\n✅ Recommandé pour le fine-tuning: {meilleur['fichier']}")
        print(f"   📝 {meilleur['nb_exemples']} exemples")
        print(f"   📦 {meilleur['taille_mo']:.2f} Mo")
        print(f"   📏 Longueur moyenne: {meilleur['longueur_moyenne']:.0f} caractères")
        
        if meilleur['taille_mo'] > 100:
            print("\n   ⚠️ Fichier volumineux! Pour CPU, prendre plutôt un fichier plus petit.")
            # Chercher un fichier plus petit mais avec assez d'exemples
            for r in results:
                if 10 < r['taille_mo'] < 100 and r['nb_exemples'] > 1000:
                    print(f"\n   💡 Alternative recommandée pour CPU: {r['fichier']}")
                    print(f"      {r['nb_exemples']} exemples, {r['taille_mo']:.2f} Mo")
                    break
    else:
        print("❌ Aucun dataset valide trouvé")
    
    return results


def extraire_meilleur_dataset(nom_fichier, output_path="data/01_processed/best_training_data.jsonl"):
    """Extrait et sauvegarde le meilleur dataset"""
    
    chemin = Path(f"data/01_processed/{nom_fichier}")
    if not chemin.exists():
        print(f"❌ Fichier {nom_fichier} non trouvé")
        return
    
    print(f"\n📥 Extraction de {nom_fichier}...")
    
    try:
        if chemin.suffix == '.jsonl':
            with open(chemin, 'r', encoding='utf-8') as f:
                exemples = [json.loads(ligne) for ligne in f]
        elif chemin.suffix == '.json':
            with open(chemin, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    exemples = data
                elif isinstance(data, dict) and 'train' in data:
                    exemples = data['train']
                else:
                    exemples = [data]
        
        # Sauvegarder dans un fichier standardisé
        output = Path(output_path)
        with open(output, 'w', encoding='utf-8') as f:
            for ex in exemples:
                # S'assurer du format text
                if "text" not in ex:
                    ex["text"] = ex.get("instruction", "") + "\n" + ex.get("output", "")
                f.write(json.dumps(ex, ensure_ascii=False) + '\n')
        
        print(f"✅ Sauvegardé: {output}")
        print(f"   {len(exemples)} exemples")
        
        return output
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return None


if __name__ == "__main__":
    print("="*80)
    print("SKILLFLOW - ANALYSE DES DATASETS")
    print("="*80)
    
    # Analyser tous les datasets
    results = analyser_tous_les_datasets()
    
    if results:
        # Demander quel dataset utiliser
        print("\n" + "="*80)
        print("🔧 ACTION")
        print("="*80)
        
        choix = input("\n📌 Quel dataset voulez-vous utiliser pour le fine-tuning? (entrez le nom du fichier ou 'best' pour le meilleur): ").strip()
        
        if choix.lower() == 'best':
            meilleur = results[0]
            nom = meilleur['fichier']
        else:
            nom = choix
        
        # Vérifier si le fichier existe
        chemin = Path(f"data/01_processed/{nom}")
        if chemin.exists():
            output = extraire_meilleur_dataset(nom, "data/01_processed/training_data_final.jsonl")
            
            if output:
                print(f"\n✅ Dataset prêt: {output}")
                print("\n🚀 Prochaine étape:")
                print(f"   python scripts/finetune_light.py --data {output}")
        else:
            print(f"❌ Fichier {nom} non trouvé")