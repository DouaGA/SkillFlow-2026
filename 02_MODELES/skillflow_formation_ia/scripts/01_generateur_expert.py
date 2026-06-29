#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GÉNÉRATEUR DE FORMATIONS EXPERT
Utilise la classification des domaines pour générer des formations adaptées
"""

import torch
import json
import re
from pathlib import Path
from datetime import datetime
from transformers import AutoModelForCausalLM, AutoTokenizer
import sys

# Ajouter le chemin parent pour importer configs
sys.path.append(str(Path(__file__).parent.parent))

from configs.classification_domaines import detecter_domaine, get_style_formation

class GenerateurExpert:
    def __init__(self, model_path="models/checkpoint-5"):
        self.model_path = Path(model_path)
        self.tokenizer = None
        self.model = None
        self.stats = {"total_genere": 0, "par_domaine": {}}
    
    def charger_modele(self):
        """Charge le modèle"""
        print(f"📚 Chargement du modèle expert...")
        
        self.tokenizer = AutoTokenizer.from_pretrained(str(self.model_path))
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        self.model = AutoModelForCausalLM.from_pretrained(str(self.model_path))
        self.model.eval()
        
        print(f"✅ Modèle chargé")
        return self
    
    def creer_prompt_expert(self, domaine, style, niveau, duree):
        """
        Crée un prompt d'expert pour la génération de formation
        """
        style_data = get_style_formation(style)
        
        # Structure spécifique selon le style
        structure = "\n".join([f"- {s}" for s in style_data["structure"]])
        
        prompt = f"""Tu es un EXPERT MONDIALEMENT RECONNU en {domaine}. Tu as plus de 20 ans d'expérience dans ce domaine et tu as formé des milliers de professionnels.

Génère une formation d'EXPERT de très haute qualité sur **{domaine}**.

### Paramètres :
- Niveau : {niveau}
- Durée : {duree} jours
- Public : Professionnels et étudiants motivés

### Structure obligatoire de la formation (style {style}) :

{structure}

### Instructions d'expert :
1. Utilise un TON PROFESSIONNEL et EXPERT
2. Donne des EXEMPLES CONCRETS et APPLICABLES
3. Inclus des ASTUCES DE PRO (que seuls les experts connaissent)
4. Anticipe les ERREURS COURANTES et donne des solutions
5. Propose des RESSOURCES de qualité (livres, sites, formations)
6. Termine par un PROJET FINAL qui synthétise toutes les compétences

### Formation EXPERT à générer :

"""
        return prompt
    
    def generer_formation(self, requete, niveau="débutant", duree=5):
        """
        Génère une formation à partir d'une requête utilisateur
        """
        # 1. Détecter le domaine
        domaine, style = detecter_domaine(requete)
        print(f"\n🎯 Domaine détecté : {domaine} (style: {style})")
        
        # 2. Créer le prompt expert
        prompt = self.creer_prompt_expert(domaine, style, niveau, duree)
        
        print(f"  Génération en cours...")
        
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024)
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=2000,
                    temperature=0.7,
                    do_sample=True,
                    top_p=0.95,
                    repetition_penalty=1.1,
                    pad_token_id=self.tokenizer.pad_token_id,
                )
            
            full = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            contenu = full[len(prompt):].strip()
            
            if len(contenu) < 500:
                return None, domaine, style
            
            # 3. Post-traitement : améliorer la présentation
            contenu = self.ameliorer_presentation(contenu)
            
            return contenu, domaine, style
            
        except Exception as e:
            print(f"  ❌ Erreur : {e}")
            return None, domaine, style
    
    def ameliorer_presentation(self, contenu):
        """Améliore la présentation du contenu généré"""
        
        # Ajouter des emojis pour les sections si absent
        if "## " in contenu:
            sections = {
                "PRÉSENTATION": "📖 PRÉSENTATION",
                "OBJECTIFS": "🎯 OBJECTIFS",
                "PROGRAMME": "📅 PROGRAMME",
                "EXERCICES": "✍️ EXERCICES",
                "QUIZ": "❓ QUIZ",
                "ERREURS": "⚠️ ERREURS COURANTES",
                "RESSOURCES": "📚 RESSOURCES",
                "PROJET": "🚀 PROJET FINAL"
            }
            
            for ancien, nouveau in sections.items():
                contenu = re.sub(f"## {ancien}", f"## {nouveau}", contenu, flags=re.IGNORECASE)
        
        return contenu
    
    def sauvegarder_formation(self, requete, contenu, domaine, niveau, duree):
        """Sauvegarde la formation générée"""
        
        output_dir = Path(f"data/formations_generees/{domaine}")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nom_fichier = f"{domaine}_{niveau}_{duree}j_{timestamp}.json"
        filepath = output_dir / nom_fichier
        
        data = {
            "requete_originale": requete,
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
        
        # Sauvegarder aussi en Markdown
        md_path = output_dir / nom_fichier.replace('.json', '.md')
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(f"# Formation : {domaine.upper()}\n\n")
            f.write(f"**Requête :** {requete}\n\n")
            f.write(f"**Niveau :** {niveau} | **Durée :** {duree} jours\n\n")
            f.write(f"---\n\n")
            f.write(contenu)
        
        # Mettre à jour les stats
        self.stats["total_genere"] += 1
        self.stats["par_domaine"][domaine] = self.stats["par_domaine"].get(domaine, 0) + 1
        
        print(f"  ✅ Sauvegardé : {filepath}")
        
        return filepath
    
    def generer_depuis_requete(self, requete, niveau="débutant", duree=5):
        """
        Interface principale : génère une formation à partir d'une requête
        """
        print("\n" + "=" * 60)
        print(f"📝 REQUÊTE : {requete}")
        print("=" * 60)
        
        contenu, domaine, style = self.generer_formation(requete, niveau, duree)
        
        if contenu:
            filepath = self.sauvegarder_formation(requete, contenu, domaine, niveau, duree)
            print(f"\n✅ Formation générée avec succès !")
            return filepath
        else:
            print(f"\n❌ Échec de la génération")
            return None


# =============================================================================
# INTERFACE EN LIGNE DE COMMANDE
# =============================================================================

def mode_interactif(generateur):
    """Mode interactif pour générer des formations à la volée"""
    
    print("\n" + "=" * 60)
    print("🎓 MODE INTERACTIF - Générateur de formations expert")
    print("=" * 60)
    print("Tapez 'quit' pour quitter")
    
    while True:
        print("\n" + "-" * 40)
        requete = input("📝 Votre demande de formation : ").strip()
        
        if requete.lower() in ['quit', 'exit', 'q']:
            print("👋 Au revoir !")
            break
        
        if not requete:
            continue
        
        print("\n🎯 Niveau souhaité :")
        print("   1. Débutant")
        print("   2. Intermédiaire")
        print("   3. Avancé")
        choix_niveau = input("Votre choix (1-3, défaut=1) : ").strip()
        
        niveaux = {"1": "débutant", "2": "intermédiaire", "3": "avancé"}
        niveau = niveaux.get(choix_niveau, "débutant")
        
        print("\n📅 Durée (jours) :")
        choix_duree = input("Durée (3, 5, 7, 10, défaut=5) : ").strip()
        durees = {"3": 3, "5": 5, "7": 7, "10": 10}
        duree = durees.get(choix_duree, 5)
        
        generateur.generer_depuis_requete(requete, niveau, duree)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Générateur de formations expert")
    parser.add_argument("--requete", type=str, help="Requête de formation")
    parser.add_argument("--niveau", type=str, default="débutant", help="Niveau: débutant, intermédiaire, avancé")
    parser.add_argument("--duree", type=int, default=5, help="Durée en jours")
    parser.add_argument("--fichier", type=str, help="Fichier contenant les requêtes")
    parser.add_argument("--interactif", action="store_true", help="Mode interactif")
    
    args = parser.parse_args()
    
    # Initialiser le générateur
    generateur = GenerateurExpert()
    generateur.charger_modele()
    
    if args.interactif:
        mode_interactif(generateur)
    elif args.fichier:
        generateur.traiter_fichier_requetes(args.fichier)
    elif args.requete:
        generateur.generer_depuis_requete(args.requete, args.niveau, args.duree)
    else:
        print("""
        Utilisation:
        
        python scripts/01_generateur_expert.py --requete "Apprendre la boulangerie"
        python scripts/01_generateur_expert.py --requete "Formation Python" --niveau débutant --duree 7
        python scripts/01_generateur_expert.py --interactif
        """)