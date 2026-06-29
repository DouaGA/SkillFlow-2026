#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
VALIDATEUR DE FORMATIONS
Vérifie la qualité et la complétude des formations
"""

import json
from pathlib import Path
from typing import Dict, List, Tuple

class FormationValidator:
    """Valide la structure et la qualité des formations"""
    
    # Critères de qualité
    CRITERES = {
        "structure": {
            "titre": {"min_chars": 5, "required": True},
            "description": {"min_chars": 20, "required": True},
            "domaine": {"required": True},
            "niveau": {"required": True, "values": ["Débutant", "Intermédiaire", "Avancé", "Expert"]},
            "chapitres": {"required": True, "min_count": 2},
        },
        "chapitre": {
            "titre": {"min_chars": 5, "required": True},
            "description": {"min_chars": 10, "required": True},
            "sections": {"required": True, "min_count": 1},
        },
        "section": {
            "titre": {"min_chars": 5, "required": True},
            "contenu": {"min_chars": 50, "required": True},
        },
        "contenu_riche": {
            "concepts_clés": {"required": False, "min_count": 3},
            "exemples": {"required": False, "min_count": 1},
            "cas_d_usage": {"required": False, "min_count": 1},
            "points_clés": {"required": False, "min_count": 5},
        }
    }
    
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.scores = {}
    
    def valider_fichier(self, chemin_fichier: Path) -> Tuple[bool, Dict]:
        """Valide un fichier de formation"""
        self.errors = []
        self.warnings = []
        
        try:
            with open(chemin_fichier, 'r', encoding='utf-8') as f:
                formation = json.load(f)
            
            # Validation
            self._valider_structure(formation)
            
            # Score
            score = self._calculer_score(formation)
            
            return len(self.errors) == 0, {
                "fichier": chemin_fichier.name,
                "valide": len(self.errors) == 0,
                "score": score,
                "errors": self.errors,
                "warnings": self.warnings,
                "stats": self._extraire_stats(formation)
            }
            
        except json.JSONDecodeError as e:
            return False, {"erreur": f"JSON invalide: {str(e)}"}
        except Exception as e:
            return False, {"erreur": str(e)}
    
    def _valider_structure(self, formation: Dict):
        """Valide la structure complète"""
        # Formation
        for cle, spec in self.CRITERES["structure"].items():
            if spec.get("required") and cle not in formation:
                self.errors.append(f"Formation: manquant '{cle}'")
            elif cle in formation:
                val = formation[cle]
                if isinstance(val, str) and "min_chars" in spec:
                    if len(val) < spec["min_chars"]:
                        self.errors.append(f"Formation.{cle}: trop court ({len(val)} < {spec['min_chars']})")
                if "values" in spec and val not in spec["values"]:
                    self.errors.append(f"Formation.{cle}: valeur invalide '{val}'")
        
        # Chapitres
        chapitres = formation.get("chapitres", [])
        if len(chapitres) < self.CRITERES["structure"]["chapitres"]["min_count"]:
            self.errors.append(f"Formation: minimum {self.CRITERES['structure']['chapitres']['min_count']} chapitres requis")
        
        for i, chapitre in enumerate(chapitres):
            for cle, spec in self.CRITERES["chapitre"].items():
                if spec.get("required") and cle not in chapitre:
                    self.errors.append(f"Chapitre {i}: manquant '{cle}'")
            
            # Sections
            sections = chapitre.get("sections", [])
            for j, section in enumerate(sections):
                for cle, spec in self.CRITERES["section"].items():
                    if spec.get("required") and cle not in section:
                        self.warnings.append(f"Chapitre {i}, Section {j}: manquant '{cle}'")
                
                # Contenu riche optionnel
                for cle, spec in self.CRITERES["contenu_riche"].items():
                    if cle in section and isinstance(section[cle], list):
                        if len(section[cle]) < spec.get("min_count", 0):
                            self.warnings.append(
                                f"Ch{i}/Sec{j}/{cle}: seulement {len(section[cle])}, " + 
                                f"recommandé {spec.get('min_count', 0)}"
                            )
    
    def _calculer_score(self, formation: Dict) -> int:
        """Calcule un score de qualité 0-100"""
        score = 50  # Base
        
        # Structure
        if "chapitres" in formation:
            score += min(20, len(formation["chapitres"]) * 2)
        
        # Contenu riche
        total_sections = sum(len(c.get("sections", [])) for c in formation.get("chapitres", []))
        sections_enrichies = 0
        
        for chapitre in formation.get("chapitres", []):
            for section in chapitre.get("sections", []):
                richesses = sum(1 for k in self.CRITERES["contenu_riche"].keys() if k in section)
                if richesses >= 2:
                    sections_enrichies += 1
        
        if total_sections > 0:
            ratio = sections_enrichies / total_sections
            score += int(30 * ratio)
        
        return min(100, max(0, score))
    
    def _extraire_stats(self, formation: Dict) -> Dict:
        """Extrait des stats sur la formation"""
        total_sections = sum(len(c.get("sections", [])) for c in formation.get("chapitres", []))
        total_chars = 0
        for chapitre in formation.get("chapitres", []):
            for section in chapitre.get("sections", []):
                total_chars += len(str(section.get("contenu", "")))
        
        return {
            "chapitres": len(formation.get("chapitres", [])),
            "sections": total_sections,
            "caractères": total_chars,
            "enrichie": formation.get("enrichie", False),
            "version": formation.get("version_enrichie", "v1")
        }
    
    def valider_dossier(self, chemin_dossier: Path) -> Dict:
        """Valide tous les fichiers JSON d'un dossier"""
        results = {
            "total": 0,
            "valides": 0,
            "invalides": 0,
            "score_moyen": 0,
            "fichiers": []
        }
        
        fichiers = list(chemin_dossier.rglob("*.json"))
        scores = []
        
        for fichier in fichiers:
            results["total"] += 1
            valide, data = self.valider_fichier(fichier)
            
            if valide:
                results["valides"] += 1
            else:
                results["invalides"] += 1
            
            if "score" in data:
                scores.append(data["score"])
            
            results["fichiers"].append(data)
        
        if scores:
            results["score_moyen"] = sum(scores) / len(scores)
        
        return results
    
    def generer_rapport(self, results: Dict) -> str:
        """Génère un rapport lisible"""
        lines = [
            "\n" + "="*70,
            "📊 RAPPORT DE VALIDATION DES FORMATIONS",
            "="*70,
            f"\n📈 RÉSUMÉ",
            f"  Total:        {results['total']}",
            f"  ✅ Valides:    {results['valides']}",
            f"  ❌ Invalides:  {results['invalides']}",
            f"  Score moyen:  {results.get('score_moyen', 0):.1f}/100",
        ]
        
        # Top formations
        fichiers_tries = sorted(results['fichiers'], 
                               key=lambda x: x.get('score', 0), 
                               reverse=True)
        
        if fichiers_tries:
            lines.append(f"\n🏆 TOP 5 MEILLEURES")
            for i, f in enumerate(fichiers_tries[:5], 1):
                lines.append(f"  {i}. {f['fichier']:40} {f.get('score', '?')}/100")
        
        # Problèmes
        fichiers_problemes = [f for f in fichiers_tries if not f['valide']]
        if fichiers_problemes:
            lines.append(f"\n⚠️  FORMATIONS AVEC ERREURS ({len(fichiers_problemes)})")
            for f in fichiers_problemes[:5]:
                lines.append(f"  • {f['fichier']}")
                for err in f.get('errors', [])[:2]:
                    lines.append(f"    - {err}")
        
        lines.append("\n" + "="*70)
        return "\n".join(lines)

# Main
if __name__ == "__main__":
    import sys
    from pathlib import Path
    
    chemin_formations = Path(__file__).parent.parent / "data" / "dataset_skillflow" / "formations_json"
    
    validator = FormationValidator()
    results = validator.valider_dossier(chemin_formations)
    
    print(validator.generer_rapport(results))
    
    # Export JSON
    output_file = Path(__file__).parent.parent / "validation_report.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n📄 Rapport détaillé: {output_file}")
