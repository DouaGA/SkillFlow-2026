#!/usr/bin/env python3
"""
Génère des formations pour TOUS les domaines en utilisant le modèle local.
100% local - aucune API externe.
"""

import json
import torch
import time
from pathlib import Path
from datetime import datetime
from transformers import AutoModelForCausalLM, AutoTokenizer

class GenerateurFormationsIA:
    def __init__(self, model_path="models/checkpoint-5"):
        self.model_path = Path(model_path)
        self.tokenizer = None
        self.model = None
        self.domaine_list = []
        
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
    
    def charger_domaines(self, domaine_file="data/00_raw/domaines_list/domaines_plats.json"):
        """Charge la liste des domaines"""
        with open(domaine_file, 'r', encoding='utf-8') as f:
            self.domaine_list = json.load(f)
        print(f"✅ {len(self.domaine_list)} domaines chargés")
        return self
    
    def generer_prompt(self, domaine, niveau, duree, famille):
        """Génère un prompt adapté au domaine et à sa famille"""
        
        # Templates par famille
        templates = {
            "techniques": """
Génère une formation technique complète sur {domaine} pour niveau {niveau} ({duree} jours).

Structure obligatoire :
1. Présentation technique : concepts clés, applications
2. Prérequis techniques nécessaires
3. Objectifs pédagogiques (5-8 objectifs mesurables)
4. Programme jour par jour avec exercices pratiques
5. Projets concrets à réaliser
6. Quiz d'évaluation technique
7. Erreurs courantes et bonnes pratiques
8. Ressources (docs, livres, communautés)

Style : précis, structuré, avec exemples de code ou de mise en œuvre.
""",
            "gestion": """
Génère une formation professionnelle en gestion sur {domaine} pour niveau {niveau} ({duree} jours).

Structure obligatoire :
1. Contexte et enjeux du domaine
2. Public cible et prérequis
3. Objectifs stratégiques et opérationnels
4. Programme détaillé (modules)
5. Cas pratiques et mises en situation
6. Quiz d'évaluation
7. Bonnes pratiques professionnelles
8. Ressources et certifications

Style : professionnel, orienté résultats, avec études de cas.
""",
            "creatif": """
Génère une formation créative sur {domaine} pour niveau {niveau} ({duree} jours).

Structure obligatoire :
1. Présentation artistique du domaine
2. Inspirations et références
3. Objectifs créatifs
4. Ateliers pratiques jour par jour
5. Exercices créatifs
6. Évaluation et feedback
7. Ressources artistiques
8. Projet final (portfolio)

Style : inspirant, pratique, axé sur la création.
""",
            "sante": """
Génère une formation médicale/paramédicale sur {domaine} pour niveau {niveau} ({duree} jours).

Structure obligatoire :
1. Contexte médical et réglementaire
2. Prérequis et compétences nécessaires
3. Objectifs cliniques
4. Programme structuré
5. Cas cliniques pratiques
6. Quiz d'évaluation médicale
7. Bonnes pratiques et sécurité
8. Ressources professionnelles

Style : rigoureux, basé sur les recommandations officielles.
""",
            "langues": """
Génère une formation linguistique sur {domaine} pour niveau {niveau} ({duree} jours).

Structure obligatoire :
1. Importance du {domaine} dans le contexte professionnel
2. Niveaux et objectifs CECRL
3. Objectifs linguistiques
4. Programme progressif jour par jour
5. Exercices pratiques (oral, écrit)
6. Quiz de vérification
7. Erreurs fréquentes à éviter
8. Ressources (podcasts, livres, applications)

Style : pédagogique, progressif, avec exercices interactifs.
""",
            "metiers_manuels": """
Génère une formation pratique sur {domaine} pour niveau {niveau} ({duree} jours).

Structure obligatoire :
1. Présentation du métier et des débouchés
2. Matériel et équipement nécessaire
3. Objectifs techniques
4. Programme pratique jour par jour
5. Exercices pratiques
6. Évaluation des compétences
7. Sécurité et bonnes pratiques
8. Ressources professionnelles

Style : concret, pratique, avec démonstrations.
""",
            "tourisme": """
Génère une formation en tourisme/hôtellerie sur {domaine} pour niveau {niveau} ({duree} jours).

Structure obligatoire :
1. Contexte du secteur touristique
2. Public et prérequis
3. Objectifs professionnels
4. Programme détaillé
5. Mises en situation clients
6. Quiz d'évaluation
7. Qualité de service et bonnes pratiques
8. Ressources sectorielles

Style : professionnel, orienté service client.
""",
            "droit": """
Génère une formation juridique sur {domaine} pour niveau {niveau} ({duree} jours).

Structure obligatoire :
1. Cadre juridique et réglementaire
2. Prérequis juridiques
3. Objectifs de la formation
4. Programme structuré
5. Cas pratiques et jurisprudence
6. Quiz d'évaluation
7. Veille juridique et actualités
8. Ressources (codes, revues)

Style : rigoureux, précis, basé sur les textes officiels.
""",
            "environnement": """
Génère une formation en environnement/développement durable sur {domaine} pour niveau {niveau} ({duree} jours).

Structure obligatoire :
1. Enjeux environnementaux
2. Public et prérequis
3. Objectifs de la formation
4. Programme détaillé
5. Études de cas concrets
6. Quiz d'évaluation
7. Bonnes pratiques écologiques
8. Ressources (guides, réglementations)

Style : concret, orienté action.
"""
        }
        
        # Récupérer le template adapté
        template = templates.get(famille, templates["techniques"])
        
        return template.format(domaine=domaine, niveau=niveau, duree=duree)
    
    def generer_formation(self, domaine, niveau, duree, famille):
        """Génère une formation pour un domaine"""
        
        prompt = self.generer_prompt(domaine, niveau, duree, famille)
        
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024)
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=3000,
                    temperature=0.8,
                    do_sample=True,
                    top_p=0.95,
                    repetition_penalty=1.15,
                    pad_token_id=self.tokenizer.pad_token_id,
                )
            
            full = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            contenu = full[len(prompt):].strip()
            
            if len(contenu) < 500:
                return None
                
            return contenu
            
        except Exception as e:
            print(f"    ❌ Erreur: {e}")
            return None
    
    def sauvegarder(self, domaine, niveau, duree, famille, contenu):
        """Sauvegarde la formation"""
        
        output_dir = Path(f"data/01_generation_ia/{famille}")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        nom_fichier = f"{domaine.lower().replace(' ', '_')}_{niveau}_{duree}j.json"
        filepath = output_dir / nom_fichier
        
        data = {
            "domaine": domaine,
            "famille": famille,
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
    
    def generer_toutes_formations(self, niveaux=None, durees=None, max_par_domaine=2):
        """Génère des formations pour tous les domaines"""
        
        if niveaux is None:
            niveaux = ["debutant", "intermediaire"]
        if durees is None:
            durees = [3, 5]
        
        total = 0
        stats = {"par_famille": {}, "par_niveau": {}}
        
        for item in self.domaine_list:
            domaine = item["nom"]
            famille = item["famille"]
            
            for niveau in niveaux:
                for duree in durees:
                    total += 1
                    print(f"\n[{total}] {domaine} - {niveau} - {duree}j")
                    
                    contenu = self.generer_formation(domaine, niveau, duree, famille)
                    
                    if contenu:
                        filepath = self.sauvegarder(domaine, niveau, duree, famille, contenu)
                        print(f"  ✅ Sauvegardé : {filepath}")
                        
                        stats["par_famille"][famille] = stats["par_famille"].get(famille, 0) + 1
                        stats["par_niveau"][niveau] = stats["par_niveau"].get(niveau, 0) + 1
                    else:
                        print(f"  ❌ Échec génération")
                    
                    time.sleep(2)  # Pause
        
        # Sauvegarder stats
        with open("data/stats/generation_stats.json", 'w') as f:
            json.dump(stats, f, indent=2)
        
        print(f"\n✅ Génération terminée : {total} formations")
        return total

# =============================================================================
# EXÉCUTION
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("GÉNÉRATEUR DE FORMATIONS IA - 100% LOCAL")
    print("=" * 60)
    
    # 1. Charger le modèle
    generateur = GenerateurFormationsIA("models/checkpoint-5")
    generateur.charger_modele()
    
    # 2. Charger les domaines
    generateur.charger_domaines()
    
    # 3. Générer
    generateur.generer_toutes_formations(
        niveaux=["debutant", "intermediaire"],
        durees=[3, 5],
        max_par_domaine=1  # 1 formation par domaine pour commencer
    )