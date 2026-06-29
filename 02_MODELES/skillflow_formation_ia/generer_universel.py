#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKILLFLOW - GÉNÉRATEUR UNIVERSEL DE FORMATIONS
===============================================
Génère automatiquement des formations pour n'importe quel domaine,
en utilisant l'IA pour créer le contenu à la volée.
"""

import json
import torch
from pathlib import Path
from datetime import datetime
from transformers import AutoModelForCausalLM, AutoTokenizer
import time
import random

# =============================================================================
# LISTE ÉTENDUE DES DOMAINES (basée sur les grandes familles ONISEP)
# =============================================================================

DOMAINES_ETENDUS = {
    # Sciences et technologies
    "informatique": ["Développement web", "Intelligence artificielle", "Cybersécurité", "Data Science", "DevOps", "Cloud computing", "Blockchain", "IoT", "Programmation Python", "Développement mobile", "Bases de données", "Réseaux"],
    "sciences": ["Mathématiques", "Physique", "Chimie", "Biologie", "Sciences de la Terre", "Astronomie", "Sciences cognitives", "Biotechnologies"],
    "ingenierie": ["Génie civil", "Génie mécanique", "Génie électrique", "Génie industriel", "Robotique", "Aéronautique", "Automobile", "Matériaux"],
    
    # Commerce et gestion
    "commerce": ["Marketing digital", "Vente et négociation", "E-commerce", "Commerce international", "Luxe", "Distribution", "Relation client"],
    "gestion": ["Comptabilité", "Finance d'entreprise", "Contrôle de gestion", "Audit", "Ressources humaines", "Gestion de projet", "Management"],
    "entrepreneuriat": ["Création d'entreprise", "Business development", "Innovation", "Stratégie d'entreprise"],
    
    # Santé et social
    "sante": ["Médecine", "Soins infirmiers", "Pharmacie", "Biologie médicale", "Santé publique", "Nutrition", "Psychologie", "Kinésithérapie"],
    "social": ["Travail social", "Éducation spécialisée", "Animation sociale", "Aide à la personne", "Médiation familiale"],
    
    # Arts et culture
    "arts": ["Arts plastiques", "Design graphique", "Photographie", "Cinéma", "Théâtre", "Musique", "Danse", "Architecture d'intérieur"],
    "culture": ["Médiation culturelle", "Gestion du patrimoine", "Muséologie", "Industries culturelles", "Édition"],
    
    # Langues et lettres
    "langues": ["Anglais professionnel", "Français langue étrangère", "Traduction", "Interprétariat", "Langues étrangères appliquées"],
    "lettres": ["Lettres modernes", "Littérature", "Écriture créative", "Journalisme", "Communication", "Métiers du livre"],
    
    # Droit et administration
    "droit": ["Droit des affaires", "Droit social", "Droit fiscal", "Droit pénal", "Droit international", "Droit immobilier"],
    "administration": ["Administration publique", "Collectivités territoriales", "Gestion publique", "Politiques publiques"],
    
    # Tourisme et hôtellerie
    "tourisme": ["Tourisme durable", "Management hôtelier", "Restauration", "Événementiel", "Guide touristique", "Cuisine"],
    
    # Sport et animation
    "sport": ["Coaching sportif", "Management du sport", "Sport santé", "Éducation physique", "Sports de nature"],
    
    # Agriculture et environnement
    "agriculture": ["Agronomie", "Agroalimentaire", "Viticulture", "Élevage", "Agriculture biologique"],
    "environnement": ["Écologie", "Gestion des déchets", "Énergies renouvelables", "Développement durable", "Biodiversité"],
    
    # Formation et éducation
    "education": ["Pédagogie", "Enseignement", "Formation pour adultes", "Éducation numérique", "Ingénierie pédagogique"],
    
    # Métiers spécifiques
    "metiers": ["Boulangerie", "Pâtisserie", "Esthétique", "Coiffure", "Sécurité", "Transport", "Logistique", "Immobilier", "Assurance", "Banque"]
}

# =============================================================================
# TEMPLATE DE PROMPT DYNAMIQUE
# =============================================================================

def creer_prompt(domaine_specifique, niveau, duree):
    """Crée un prompt structuré pour n'importe quel domaine"""
    
    return f"""Tu es un expert en conception de formations pédagogiques.
Génère une formation complète et professionnelle sur le thème suivant :

**DOMAINE :** {domaine_specifique}
**NIVEAU :** {niveau}
**DURÉE :** {duree} jours

La formation doit suivre cette structure précise :

## 1. PRÉSENTATION DU DOMAINE
- Pourquoi ce domaine est important aujourd'hui
- Applications concrètes dans le monde professionnel
- Évolution et perspectives

## 2. PUBLIC CIBLE ET PRÉREQUIS
- Profil des apprenants idéaux
- Connaissances nécessaires avant la formation

## 3. OBJECTIFS PÉDAGOGIQUES
- 5 à 8 objectifs précis (ce que l'apprenant saura faire à la fin)

## 4. PROGRAMME DÉTAILLÉ (Jour par jour)

### Jour 1 : Fondamentaux
- Concepts clés à maîtriser
- Exemples concrets
- Exercice pratique avec solution

### Jour 2 : Approfondissement
- Techniques avancées
- Cas d'usage
- Exercice pratique avec solution

### Jour 3 : Mise en pratique
- Projet concret
- Méthodologie
- Correction commentée

### (Ajouter des jours supplémentaires selon la durée)

## 5. EXERCICES PRATIQUES
- 3 exercices progressifs
- Indices pour chaque exercice
- Solutions détaillées

## 6. QUIZ D'ÉVALUATION
- 10 questions avec réponses
- Niveau de difficulté varié

## 7. ERREURS COURANTES À ÉVITER
- Liste des pièges fréquents
- Comment les reconnaître et les corriger

## 8. RESSOURCES RECOMMANDÉES
- Livres de référence
- Sites web et blogs
- Chaînes YouTube
- Formations complémentaires
- Certifications possibles

## 9. PROJET FINAL
- Description d'un projet complet à réaliser
- Critères d'évaluation
- Exemple de réalisation

## 10. PERSPECTIVES D'ÉVOLUTION
- Poursuites d'études possibles
- Débouchés professionnels
- Évolutions de carrière

Le contenu doit être :
- Professionnel et pédagogique
- Adapté au niveau {niveau} (débutant = explications simples, avancé = concepts techniques)
- Riche en exemples concrets
- Longueur : environ 1500-2500 mots

Formation à générer :
"""

# =============================================================================
# GÉNÉRATEUR
# =============================================================================

class GenerateurFormations:
    def __init__(self, model_path="models/checkpoint-5"):
        self.model_path = Path(model_path)
        self.tokenizer = None
        self.model = None
        
    def charger_modele(self):
        """Charge le modèle"""
        print(f"📚 Chargement du modèle depuis {self.model_path}...")
        from transformers import AutoModelForCausalLM, AutoTokenizer
        
        self.tokenizer = AutoTokenizer.from_pretrained(str(self.model_path))
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
            
        self.model = AutoModelForCausalLM.from_pretrained(str(self.model_path))
        self.model.eval()
        
        print(f"✅ Modèle chargé")
        return self
    
    def generer_formation(self, domaine, niveau="débutant", duree=5):
        """Génère une formation pour un domaine donné"""
        
        prompt = creer_prompt(domaine, niveau, duree)
        
        print(f"  Génération : {domaine} ({niveau}, {duree}j)")
        
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024)
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=2500,
                    temperature=0.8,
                    do_sample=True,
                    top_p=0.95,
                    repetition_penalty=1.15,
                    pad_token_id=self.tokenizer.pad_token_id,
                )
            
            full = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            contenu = full[len(prompt):].strip()
            
            return contenu if len(contenu) > 500 else None
            
        except Exception as e:
            print(f"    ❌ Erreur : {e}")
            return None
    
    def sauvegarder(self, domaine, niveau, duree, contenu, output_dir="data/00_raw/formations_ia"):
        """Sauvegarde la formation"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{domaine}_{niveau}_{duree}j.json"
        filepath = output_path / filename
        
        data = {
            "domaine": domaine,
            "niveau": niveau,
            "duree_jours": duree,
            "date_generation": datetime.now().isoformat(),
            "contenu": contenu,
            "longueur_caracteres": len(contenu),
            "mots": len(contenu.split())
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return filepath
    
    def generer_tous_les_domaines(self, niveaux=None, durees=None, limit_per_domaine=2):
        """Génère des formations pour tous les domaines"""
        
        if niveaux is None:
            niveaux = ["débutant", "intermédiaire"]
        if durees is None:
            durees = [3, 5]
        
        total = 0
        for categorie, sous_domaines in DOMAINES_ETENDUS.items():
            print(f"\n{'='*50}")
            print(f"Catégorie : {categorie.upper()}")
            print(f"{'='*50}")
            
            for domaine in sous_domaines[:limit_per_domaine]:
                for niveau in niveaux:
                    for duree in durees:
                        print(f"\n[{total+1}] {domaine} - {niveau} - {duree}j")
                        
                        contenu = self.generer_formation(domaine, niveau, duree)
                        
                        if contenu:
                            filepath = self.sauvegarder(domaine, niveau, duree, contenu)
                            print(f"  ✅ Sauvegardé : {filepath.name}")
                            total += 1
                        else:
                            print(f"  ❌ Échec")
                        
                        time.sleep(2)  # Pause
        
        print(f"\n{'='*50}")
        print(f"✅ Génération terminée : {total} formations")
        return total

# =============================================================================
# FONCTION POUR GÉNÉRER LE DATASET DE FINE-TUNING
# =============================================================================

def generer_dataset_finetuning(input_dir="data/00_raw/formations_ia", output_dir="data/01_processed"):
    """Convertit les formations en dataset pour fine-tuning"""
    
    import re
    
    all_examples = []
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    for json_file in input_path.glob("*.json"):
        with open(json_file, 'r', encoding='utf-8') as f:
            formation = json.load(f)
        
        domaine = formation['domaine']
        niveau = formation['niveau']
        contenu = formation['contenu']
        
        # 1. Formation complète
        all_examples.append({
            "instruction": f"Génère une formation complète sur {domaine} pour niveau {niveau}.",
            "output": contenu,
            "text": f"### Instruction:\nGénère une formation complète sur {domaine} pour niveau {niveau}.\n\n### Response:\n{contenu}",
            "type": "formation_complete",
            "domaine": domaine
        })
        
        # 2. Extraire les sections (ex: "### Jour 1 : ...")
        jours = re.findall(r'### Jour \d+[^#]*?(?=### Jour|$)', contenu, re.DOTALL)
        for jour in jours[:3]:
            titre = jour.split('\n')[0].strip()
            all_examples.append({
                "instruction": f"Explique {titre} dans une formation {domaine}.",
                "output": jour[:1500],
                "text": f"### Instruction:\nExplique {titre} dans une formation {domaine}.\n\n### Response:\n{jour[:1500]}",
                "type": "chapitre"
            })
        
        # 3. Extraire les exercices
        exercices = re.findall(r'### Exercice[^#]*?(?=###|$)', contenu, re.DOTALL)
        for ex in exercices[:2]:
            all_examples.append({
                "instruction": f"Donne-moi un exercice sur {domaine}.",
                "output": ex[:1000],
                "text": f"### Instruction:\nDonne-moi un exercice sur {domaine}.\n\n### Response:\n{ex[:1000]}",
                "type": "exercice"
            })
        
        # 4. Extraire le quiz
        quiz = re.findall(r'### QUIZ[^#]*?(?=###|$)', contenu, re.DOTALL)
        if quiz:
            all_examples.append({
                "instruction": f"Propose un quiz sur {domaine}.",
                "output": quiz[0][:1500],
                "text": f"### Instruction:\nPropose un quiz sur {domaine}.\n\n### Response:\n{quiz[0][:1500]}",
                "type": "quiz"
            })
    
    # Sauvegarde
    output_file = output_path / "training_data_complet.jsonl"
    with open(output_file, 'w', encoding='utf-8') as f:
        for ex in all_examples:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')
    
    print(f"\n✅ Dataset généré : {output_file}")
    print(f"   {len(all_examples)} exemples")
    
    return output_file

# =============================================================================
# EXÉCUTION
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("SKILLFLOW - GÉNÉRATEUR UNIVERSEL DE FORMATIONS")
    print("=" * 60)
    
    # 1. Charger le modèle
    generateur = GenerateurFormations("models/checkpoint-5")
    generateur.charger_modele()
    
    # 2. Générer les formations
    print("\n📚 Génération des formations...")
    print("   (Cela peut prendre plusieurs heures selon le nombre de domaines)")
    
    total = generateur.generer_tous_les_domaines(
        niveaux=["débutant", "intermédiaire"],
        durees=[3, 5],
        limit_per_domaine=2  # 2 formations par sous-domaine
    )
    
    # 3. Générer le dataset pour fine-tuning
    print("\n📊 Génération du dataset pour fine-tuning...")
    dataset_path = generer_dataset_finetuning()
    
    print("\n" + "=" * 60)
    print("✅ PROCESSUS TERMINÉ")
    print("=" * 60)
    print(f"""
    Formations générées : {total}
    Dataset : {dataset_path}
    
    Prochaines étapes :
    1. python 3_finetune_lora.py --train_data {dataset_path}
    2. python test_model.py "Génère une formation sur le marketing digital"
    """)