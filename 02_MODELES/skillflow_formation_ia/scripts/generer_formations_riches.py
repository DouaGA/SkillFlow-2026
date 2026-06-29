#!/usr/bin/env python3
"""
Génère des formations riches (30 pages) avec le modèle local
Utilise des prompts structurés pour obtenir un contenu détaillé
"""

import json
import torch
from pathlib import Path
from datetime import datetime
from transformers import AutoModelForCausalLM, AutoTokenizer
import time

class GenerateurFormationsRiches:
    def __init__(self, model_path="models/checkpoint-5"):
        self.model_path = Path(model_path)
        self.tokenizer = None
        self.model = None
        
    def charger_modele(self):
        """Charge le modèle local"""
        print("📚 Chargement du modèle...")
        self.tokenizer = AutoTokenizer.from_pretrained(str(self.model_path))
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        self.model = AutoModelForCausalLM.from_pretrained(str(self.model_path))
        self.model.eval()
        print("✅ Modèle chargé")
        return self
    
    def generer_formation_riche(self, domaine, niveau, duree=7):
        """Génère une formation détaillée de 30 pages"""
        
        # Prompt structuré pour générer du contenu riche
        prompt = f"""Génère une formation COMPLÈTE et DÉTAILLÉE sur {domaine} pour niveau {niveau} d'une durée de {duree} jours.

La formation doit être TRÈS DÉTAILLÉE (environ 5000-8000 mots) et contenir :

## 1. PRÉSENTATION ET CONTEXTE (500 mots)
- Définition et importance du domaine
- Histoire et évolution
- Applications concrètes dans le monde professionnel
- Perspectives de carrière

## 2. OBJECTIFS PÉDAGOGIQUES (200 mots)
- 10 objectifs précis et mesurables
- Compétences acquises à l'issue de la formation

## 3. PRÉREQUIS (150 mots)
- Connaissances nécessaires
- Matériel et logiciels requis

## 4. PROGRAMME DÉTAILLÉ (3000 mots)
Développez chaque jour en profondeur :

### Jour 1 : Fondamentaux et concepts de base
- Théorie approfondie (300 mots)
- Concepts clés avec exemples (300 mots)
- Exercice pratique détaillé avec solution (200 mots)
- Quiz d'auto-évaluation (5 questions)

### Jour 2 : Approfondissement
- [Contenu détaillé...]
- Exercice pratique
- Quiz

### Jour 3 : Techniques avancées
- [Contenu détaillé...]
- Étude de cas
- Projet intermédiaire

### Jour 4 : Applications pratiques
- [Contenu détaillé...]
- Atelier pratique
- Mise en situation réelle

### Jour 5 : Optimisation et bonnes pratiques
- [Contenu détaillé...]
- Astuces d'experts
- Éviter les erreurs courantes

### Jour 6 : Projet avancé
- Cahier des charges détaillé
- Architecture du projet
- Implémentation guidée
- Tests et validation

### Jour 7 : Finalisation et perspectives
- Synthèse du projet
- Présentation des résultats
- Perspectives d'évolution
- Ressources pour continuer

## 5. EXERCICES PRATIQUES (1000 mots)
- 10 exercices progressifs avec solutions détaillées
- Difficulté croissante
- Indices et explications

## 6. QUIZ D'ÉVALUATION (500 mots)
- 20 questions avec réponses détaillées
- Niveaux de difficulté variés

## 7. ERREURS COURANTES (300 mots)
- 15 erreurs fréquentes
- Comment les identifier
- Solutions et bonnes pratiques

## 8. RESSOURCES RECOMMANDÉES (300 mots)
- Livres de référence (5-10 titres)
- Sites web et blogs
- Chaînes YouTube
- Podcasts
- Formations complémentaires
- Certifications

## 9. GLOSSAIRE (200 mots)
- 30 termes clés avec définitions

## 10. PROJET FINAL (500 mots)
- Description détaillée du projet
- Étapes de réalisation
- Critères d'évaluation
- Exemple de réalisation

## 11. ANNEXES (200 mots)
- Templates et modèles
- Checklists
- Références bibliographiques

IMPORTANT : Sois TRÈS DÉTAILLÉ. Donne des exemples concrets, du code si pertinent, des cas d'usage réels. Le contenu doit être de qualité professionnelle et couvrir tous les aspects du sujet.

Formation à générer :
"""
        
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024)
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=4000,  # Augmenté pour plus de contenu
                    temperature=0.8,
                    do_sample=True,
                    top_p=0.95,
                    repetition_penalty=1.15,
                    pad_token_id=self.tokenizer.pad_token_id,
                )
            
            full = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            contenu = full[len(prompt):].strip()
            
            # Sauvegarder
            return contenu
            
        except Exception as e:
            print(f"❌ Erreur: {e}")
            return None
    
    def sauvegarder(self, domaine, niveau, duree, contenu):
        """Sauvegarde la formation"""
        
        output_dir = Path(f"data/formations_riches/{domaine}")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{domaine}_{niveau}_{duree}j_{timestamp}.json"
        filepath = output_dir / filename
        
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
        
        print(f"✅ Sauvegardé: {filepath} ({data['mots']} mots)")
        return filepath


if __name__ == "__main__":
    print("="*60)
    print("GÉNÉRATEUR DE FORMATIONS RICHES (30 PAGES)")
    print("="*60)
    
    generateur = GenerateurFormationsRiches()
    generateur.charger_modele()
    
    # Liste des domaines à générer
    domaines = [
        "Physique", "Chimie", "Biologie", "Mathématiques",
        "Boulangerie", "Pâtisserie", "Coiffure", "Cuisine",
        "Python", "JavaScript", "Machine Learning", "Data Science"
    ]
    
    for domaine in domaines[:3]:  # Commencer par 3 pour tester
        print(f"\n📚 Génération: {domaine}")
        contenu = generateur.generer_formation_riche(domaine, "débutant", 7)
        
        if contenu and len(contenu) > 2000:
            generateur.sauvegarder(domaine, "débutant", 7, contenu)
        else:
            print(f"❌ Échec pour {domaine}")
        
        time.sleep(3)