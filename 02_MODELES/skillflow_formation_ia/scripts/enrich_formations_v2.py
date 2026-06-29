#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FORMATION ENRICHMENT ENGINE v2
Transforme les formations génériques en contenu riche et complet
Utilise TinyLlama pour génération intelligente
"""

import json
import os
import re
from pathlib import Path
from typing import Dict, List
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.ai import AIEngine
from modules.config import DOSSIER_DONNEES

# ═══════════════════════════════════════════════════════════════════════════════
# STRUCTURE POUR CONTENU RICHE
# ═══════════════════════════════════════════════════════════════════════════════

TEMPLATE_SECTION_RICHE = {
    "titre": "",
    "description_courte": "",
    "objectifs": [],  # 3-5 objectifs clairs
    "contenu": {
        "concepts_clés": [],  # 5-10 concepts fondamentaux
        "explication_detaillee": "",  # 2-3 paragraphes riches
        "exemples_pratiques": [],  # 3-5 exemples concrets
        "cas_d_usage": [],  # Cas d'usage professionnels
        "pieges_courants": [],  # Erreurs à éviter
        "bonnes_pratiques": [],  # Best practices
    },
    "exercises": [
        {"nom": "", "description": "", "niveau": "Débutant"},
        {"nom": "", "description": "", "niveau": "Intermédiaire"},
        {"nom": "", "description": "", "niveau": "Avancé"},
    ],
    "ressources": [],
    "points_clés": [],  # 5-7 points à retenir
}

PROMPTS = {
    "section_concepts": """Donne-moi 8-10 concepts clés pour la section "{section}" 
    dans la formation "{titre}". Sois précis, pédagogique, et orienté pratique.
    Format: liste à puces avec concept : brève explication""",
    
    "section_explication": """Explique en détail (3-4 paragraphes riches et pédagogiques) 
    la section "{section}" de la formation "{titre}". 
    Inclus des détails pratiques, théoriques et contextuels.
    Vise un niveau {niveau}.""",
    
    "section_exemples": """Donne-moi 4-5 exemples pratiques concrets et réalistes 
    pour la section "{section}" de "{titre}". 
    Chaque exemple doit être applicable dans un contexte professionnel.
    Format: 
    Exemple 1: [titre]
    Description: [description pratique]
    """,
    
    "section_cas_usage": """Donne-moi 3-4 cas d'usage professionnels réalistes 
    pour la section "{section}" de "{titre}". 
    Format:
    Cas 1: [secteur/contexte]
    [description du cas et comment s'applique le concept]
    """,
    
    "section_pieges": """Quels sont les 4-5 pièges courants à éviter 
    pour la section "{section}" de "{titre}" ?
    Format:
    Piège 1: [nom du piège]
    Explication: [pourquoi c'est un piège et comment l'éviter]
    """,
    
    "section_exercises": """Génère 3 exercices (Débutant, Intermédiaire, Avancé) 
    pour la section "{section}" de "{titre}".
    Format:
    DÉBUTANT: [exercice simple et guidé]
    INTERMÉDIAIRE: [exercice avec moins de guidance]
    AVANCÉ: [exercice complexe, ouvert]
    """,
    
    "section_points_clés": """Résume en 6-7 points clés à retenir 
    pour la section "{section}" de "{titre}".
    Sois concis, direct, mémorisable.
    Format: liste numérotée"""
}

# ═══════════════════════════════════════════════════════════════════════════════
# ENRICHISSEUR
# ═══════════════════════════════════════════════════════════════════════════════

class FormationEnricher:
    def __init__(self):
        self.ai = AIEngine()
        self.donnees_path = DOSSIER_DONNEES / "dataset_skillflow" / "formations_json"
        self.output_path = DOSSIER_DONNEES / "dataset_skillflow" / "formations_enriched"
        self.output_path.mkdir(parents=True, exist_ok=True)
        self.stats = {"total": 0, "enrichies": 0, "erreurs": 0}
    
    def extraire_prompt(self, template_key: str, section: str, titre: str, niveau: str = "Intermédiaire") -> str:
        """Formate un prompt en fonction du template"""
        template = PROMPTS.get(template_key, "")
        return template.format(section=section, titre=titre, niveau=niveau)
    
    def generer_contenu_riche(self, section_titre: str, chapitre_titre: str, titre_formation: str, niveau: str) -> Dict:
        """Génère le contenu riche pour UNE section"""
        print(f"  → Enrichissement : {section_titre}...", end=" ")
        
        try:
            contenu = {}
            
            # 1. Concepts clés
            prompt = self.extraire_prompt("section_concepts", section_titre, titre_formation)
            concepts = self.ai.repondre(prompt, temperature=0.8)
            contenu["concepts_clés"] = self._parser_liste(concepts)
            
            # 2. Explication détaillée
            prompt = self.extraire_prompt("section_explication", section_titre, titre_formation, niveau)
            contenu["explication_detaillee"] = self.ai.repondre(prompt, temperature=0.7).strip()
            
            # 3. Exemples pratiques
            prompt = self.extraire_prompt("section_exemples", section_titre, titre_formation)
            exemples = self.ai.repondre(prompt, temperature=0.8)
            contenu["exemples_pratiques"] = self._parser_exemples(exemples)
            
            # 4. Cas d'usage
            prompt = self.extraire_prompt("section_cas_usage", section_titre, titre_formation)
            cas = self.ai.repondre(prompt, temperature=0.8)
            contenu["cas_d_usage"] = self._parser_cas(cas)
            
            # 5. Pièges courants
            prompt = self.extraire_prompt("section_pieges", section_titre, titre_formation)
            pieges = self.ai.repondre(prompt, temperature=0.7)
            contenu["pieges_courants"] = self._parser_liste(pieges)
            
            # 6. Bonnes pratiques
            contenu["bonnes_pratiques"] = [
                "Pratiquer régulièrement les concepts",
                "Consulter la documentation officielle",
                "Appliquer dans des projets réels",
                "Partager les apprentissages avec d'autres"
            ]
            
            print("✅")
            return contenu
            
        except Exception as e:
            print(f"❌ Erreur: {str(e)[:50]}")
            return None
    
    def _parser_liste(self, texte: str) -> List[str]:
        """Parse une liste à puces"""
        lignes = texte.split("\n")
        items = [l.strip("- •* ").strip() for l in lignes if l.strip() and not l.strip().startswith("#")]
        return [i for i in items if len(i) > 5][:10]
    
    def _parser_exemples(self, texte: str) -> List[Dict]:
        """Parse la section exemples"""
        exemples = []
        current = None
        for line in texte.split("\n"):
            if "Exemple" in line and ":" in line:
                if current:
                    exemples.append(current)
                current = {"titre": line.split(":", 1)[1].strip(), "description": ""}
            elif current and line.strip():
                current["description"] += " " + line.strip()
        if current:
            exemples.append(current)
        return exemples[:5]
    
    def _parser_cas(self, texte: str) -> List[Dict]:
        """Parse la section cas d'usage"""
        cas_list = []
        current = None
        for line in texte.split("\n"):
            if "Cas" in line and ":" in line:
                if current:
                    cas_list.append(current)
                current = {"contexte": line.split(":", 1)[1].strip(), "description": ""}
            elif current and line.strip():
                current["description"] += " " + line.strip()
        if current:
            cas_list.append(current)
        return cas_list[:4]
    
    def enrichir_section(self, section: Dict, chapitre_titre: str, titre_formation: str, niveau: str) -> Dict:
        """Enrichit UNE section avec contenu riche"""
        enrichie = section.copy()
        
        contenu_riche = self.generer_contenu_riche(
            section["titre"],
            chapitre_titre,
            titre_formation,
            niveau
        )
        
        if contenu_riche:
            # Remplace le contenu générique par le contenu riche
            enrichie["contenu"] = contenu_riche["explication_detaillee"]
            enrichie["concepts_clés"] = contenu_riche["concepts_clés"]
            enrichie["exemples"] = contenu_riche["exemples_pratiques"]
            enrichie["cas_d_usage"] = contenu_riche["cas_d_usage"]
            enrichie["pieges_courants"] = contenu_riche["pieges_courants"]
            enrichie["bonnes_pratiques"] = contenu_riche["bonnes_pratiques"]
            enrichie["points_clés"] = self._parser_liste(
                self.ai.repondre(
                    f"Résume en 6-7 points clés {section['titre']} pour {titre_formation}",
                    temperature=0.7
                )
            )
        
        return enrichie
    
    def enrichir_formation(self, chemin_formation: Path) -> Dict | None:
        """Enrichit UNE formation complète"""
        try:
            with open(chemin_formation, 'r', encoding='utf-8') as f:
                formation = json.load(f)
            
            print(f"\n📘 Enrichissement : {formation['titre']}")
            print(f"   Niveau: {formation.get('niveau', 'N/A')}")
            
            # Enrichir chaque chapitre
            for chapitre in formation.get("chapitres", []):
                print(f"  📖 Chapitre: {chapitre['titre']}")
                
                for i, section in enumerate(chapitre.get("sections", [])):
                    section_enrichie = self.enrichir_section(
                        section,
                        chapitre["titre"],
                        formation["titre"],
                        formation.get("niveau", "Intermédiaire")
                    )
                    chapitre["sections"][i] = section_enrichie
            
            # Ajouter métadonnées d'enrichissement
            formation["enrichie"] = True
            formation["version_enrichie"] = "v2"
            
            self.stats["enrichies"] += 1
            return formation
            
        except Exception as e:
            print(f"❌ Erreur lors du traitement : {str(e)}")
            self.stats["erreurs"] += 1
            return None
    
    def sauvegarder_formation_enrichie(self, formation: Dict, nom_fichier: str):
        """Sauvegarde la formation enrichie"""
        output_file = self.output_path / nom_fichier
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(formation, f, ensure_ascii=False, indent=2)
        print(f"   ✅ Sauvegardée: {output_file.name}")
    
    def enrichir_tous(self, domaine: str | None = None, limite: int | None = None):
        """Enrichit TOUTES les formations (ou un domaine spécifique)"""
        print("\n" + "="*70)
        print("🚀 LANCEMENT ENRICHISSEUR DE FORMATIONS v2")
        print("="*70)
        
        # Parcourir les domaines
        domaines = [domaine] if domaine else [d.name for d in self.donnees_path.iterdir() if d.is_dir()]
        
        for dom in domaines:
            chemin_domaine = self.donnees_path / dom
            if not chemin_domaine.exists():
                continue
            
            formations_json = list(chemin_domaine.glob("*.json"))
            formations_json = formations_json[:limite] if limite else formations_json
            
            print(f"\n📁 Domaine: {dom.upper()} ({len(formations_json)} formations)")
            
            for chemin_form in formations_json:
                self.stats["total"] += 1
                
                formation_enrichie = self.enrichir_formation(chemin_form)
                if formation_enrichie:
                    self.sauvegarder_formation_enrichie(
                        formation_enrichie,
                        f"{dom}/{chemin_form.stem}_enriched.json"
                    )
        
        # Résumé
        print("\n" + "="*70)
        print("📊 RÉSUMÉ FINAL")
        print("="*70)
        print(f"Total traité:  {self.stats['total']}")
        print(f"Enrichies:     {self.stats['enrichies']} ✅")
        print(f"Erreurs:       {self.stats['erreurs']} ❌")
        print(f"Taux réussite: {self.stats['enrichies']/max(1,self.stats['total'])*100:.1f}%")
        print(f"\nDossier output: {self.output_path}")
        print("="*70)

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Enrichir les formations avec contenu riche")
    parser.add_argument("--domaine", "-d", help="Domaine spécifique (design, tech, etc.)")
    parser.add_argument("--limite", "-l", type=int, help="Limiter le nombre de formations")
    parser.add_argument("--test", "-t", action="store_true", help="Mode test (1 formation seulement)")
    
    args = parser.parse_args()
    
    enricher = FormationEnricher()
    limite = 1 if args.test else args.limite
    enricher.enrichir_tous(domaine=args.domaine, limite=limite)
