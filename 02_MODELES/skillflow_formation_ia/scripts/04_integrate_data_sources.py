#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
INTÉGRATION DES SOURCES DE DONNÉES EXTERNES
Télécharge et structure les données pour SkillFlow AI
Version robuste sans dépendance à des API instables
"""

import json
import csv
import requests
from pathlib import Path
import sys

class DataSourceIntegrator:
    def __init__(self, data_dir="data/00_raw"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
    def download_wikidata_concepts(self):
        """Télécharge les concepts de base de Wikidata (domaines d'étude)"""
        print("\n📥 Téléchargement des concepts Wikidata...")
        
        query = """
        SELECT DISTINCT ?concept ?conceptLabel WHERE {
          ?concept wdt:P31 wd:Q35120.  # Instance of "field of study"
          SERVICE wikibase:label { bd:serviceParam wikibase:language "fr". }
        }
        LIMIT 500
        """
        
        url = "https://query.wikidata.org/sparql"
        try:
            response = requests.get(url, params={'query': query, 'format': 'json'}, timeout=30)
            if response.ok:
                data = response.json()
                concepts = []
                for item in data['results']['bindings']:
                    concepts.append({
                        "id": item['concept']['value'].split('/')[-1],
                        "label": item['conceptLabel']['value']
                    })
                
                output_file = self.data_dir / "wikidata_concepts.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(concepts, f, ensure_ascii=False, indent=2)
                print(f"  ✅ {len(concepts)} concepts importés dans {output_file}")
            else:
                print(f"  ⚠️ Erreur API: {response.status_code}")
        except Exception as e:
            print(f"  ⚠️ Erreur : {e}")
    
    def create_domaines_from_wikidata(self, wikidata_file):
        """Crée une liste de domaines à partir des concepts Wikidata"""
        wikidata_path = self.data_dir / wikidata_file
        if not wikidata_path.exists():
            print(f"  ⚠️ Fichier {wikidata_file} non trouvé")
            return []
        
        with open(wikidata_path, 'r', encoding='utf-8') as f:
            concepts = json.load(f)
        
        domaines = []
        for concept in concepts:
            label = concept['label'].lower()
            # Filtrer les concepts trop génériques
            if len(label) > 3 and not any(x in label for x in ['list', 'category', 'portal']):
                domaines.append({
                    "nom": concept['label'],
                    "source": "wikidata",
                    "id": concept['id']
                })
        
        output_file = self.data_dir / "domaines_list/domaines_wikidata.json"
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(domaines, f, ensure_ascii=False, indent=2)
        
        print(f"  ✅ {len(domaines)} domaines créés depuis Wikidata")
        return domaines
    
    def create_manual_domaines(self):
        """Crée une liste manuelle de domaines essentiels (fallback)"""
        
        domaines_essentiels = [
            {"nom": "Python", "categorie": "Informatique", "description": "Langage de programmation"},
            {"nom": "JavaScript", "categorie": "Informatique", "description": "Langage de programmation web"},
            {"nom": "Boulangerie", "categorie": "Artisanat", "description": "Fabrication du pain"},
            {"nom": "Pâtisserie", "categorie": "Artisanat", "description": "Création de desserts"},
            {"nom": "Marketing digital", "categorie": "Business", "description": "Marketing sur internet"},
            {"nom": "Gestion de projet", "categorie": "Management", "description": "Méthodes Agile et Scrum"},
            {"nom": "Coiffure", "categorie": "Artisanat", "description": "Techniques de coupe et coloration"},
            {"nom": "Anglais", "categorie": "Langues", "description": "Langue anglaise"},
            {"nom": "Cybersécurité", "categorie": "Informatique", "description": "Protection des systèmes"},
            {"nom": "Data Science", "categorie": "Informatique", "description": "Analyse de données"},
            {"nom": "UX Design", "categorie": "Design", "description": "Expérience utilisateur"},
            {"nom": "Comptabilité", "categorie": "Finance", "description": "Gestion financière"},
            {"nom": "Ressources humaines", "categorie": "Management", "description": "Gestion du personnel"},
            {"nom": "Machine Learning", "categorie": "Informatique", "description": "Intelligence artificielle"},
            {"nom": "DevOps", "categorie": "Informatique", "description": "Développement et ops"},
        ]
        
        output_file = self.data_dir / "domaines_list/domaines_manuel.json"
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(domaines_essentiels, f, ensure_ascii=False, indent=2)
        
        print(f"  ✅ {len(domaines_essentiels)} domaines manuels créés")
        return domaines_essentiels
    
    def merge_all_domaines(self):
        """Fusionne toutes les sources de domaines"""
        
        tous_domaines = {}
        
        # 1. Domaines Wikidata
        wikidata_file = self.data_dir / "wikidata_concepts.json"
        if wikidata_file.exists():
            with open(wikidata_file, 'r', encoding='utf-8') as f:
                concepts = json.load(f)
            for c in concepts:
                nom = c['label'].lower()
                if nom and nom not in tous_domaines:
                    tous_domaines[nom] = {
                        "nom": c['label'],
                        "source": "wikidata",
                        "categorie": "Général"
                    }
        
        # 2. Domaines manuels
        manuel_file = self.data_dir / "domaines_list/domaines_manuel.json"
        if manuel_file.exists():
            with open(manuel_file, 'r', encoding='utf-8') as f:
                manuels = json.load(f)
            for m in manuels:
                nom = m['nom'].lower()
                if nom not in tous_domaines:
                    tous_domaines[nom] = {
                        "nom": m['nom'],
                        "source": "manuel",
                        "categorie": m.get('categorie', 'Général'),
                        "description": m.get('description', '')
                    }
        
        # Sauvegarder la fusion
        output_file = self.data_dir / "domaines_list/domaines_complets.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(list(tous_domaines.values()), f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ Fusion terminée : {len(tous_domaines)} domaines uniques")
        return list(tous_domaines.values())
    
    def create_training_examples_from_domaines(self):
        """Crée des exemples d'entraînement à partir des domaines"""
        
        domaines_file = self.data_dir / "domaines_list/domaines_complets.json"
        if not domaines_file.exists():
            print("  ⚠️ Aucun domaine trouvé, création des domaines manuels d'abord")
            self.create_manual_domaines()
        
        with open(domaines_file, 'r', encoding='utf-8') as f:
            domaines = json.load(f)
        
        exemples = []
        for d in domaines[:50]:  # Limiter à 50 pour l'instant
            nom = d['nom']
            categorie = d.get('categorie', 'Général')
            
            exemples.append({
                "instruction": f"Génère une formation complète sur {nom}",
                "output": f"# Formation sur {nom}\n\n## Présentation\n{nom} est un domaine important dans la catégorie {categorie}.\n\n## Objectifs\n- Maîtriser les fondamentaux de {nom}\n- Appliquer les techniques essentielles\n\n## Programme\n1. Introduction\n2. Concepts clés\n3. Mise en pratique\n4. Projet final",
                "type": "formation",
                "domaine": nom
            })
        
        output_file = self.data_dir / "domaines_list/training_examples.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(exemples, f, ensure_ascii=False, indent=2)
        
        print(f"  ✅ {len(exemples)} exemples d'entraînement créés")
        return exemples


if __name__ == "__main__":
    print("=" * 60)
    print("INTÉGRATION DES SOURCES DE DONNÉES")
    print("=" * 60)
    
    integrator = DataSourceIntegrator()
    
    # 1. Télécharger les concepts Wikidata (optionnel, peut échouer)
    integrator.download_wikidata_concepts()
    
    # 2. Créer les domaines manuels (toujours disponible)
    integrator.create_manual_domaines()
    
    # 3. Fusionner toutes les sources
    domaines = integrator.merge_all_domaines()
    
    # 4. Créer des exemples d'entraînement
    integrator.create_training_examples_from_domaines()
    
    print("\n" + "=" * 60)
    print("✅ INTÉGRATION TERMINÉE")
    print("=" * 60)
    print(f"📁 Données sauvegardées dans : {integrator.data_dir / 'domaines_list'}")