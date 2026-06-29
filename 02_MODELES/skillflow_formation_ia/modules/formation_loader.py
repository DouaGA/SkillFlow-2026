#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FORMATION LOADER — Chargeur centralisé des formations JSON
Charge les 79+ formations depuis data/dataset_skillflow/formations_json/
et fournit une recherche fuzzy rapide par sujet.
"""

import json
import logging
from pathlib import Path
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)

# Répertoire racine des formations JSON
FORMATIONS_JSON_DIR = Path("data/dataset_skillflow/formations_json")

# Alias pour la recherche fuzzy (sujet tapé → clé de fichier)
ALIAS_MAP = {
    # Tech
    "python": "python", "py": "python",
    "javascript": "javascript", "js": "javascript",
    "react": "react", "reactjs": "react",
    "vue": "vue3", "vuejs": "vue3", "vue.js": "vue3",
    "typescript": "typescript", "ts": "typescript",
    "nodejs": "nodejs", "node": "nodejs", "node.js": "nodejs",
    "docker": "docker",
    "kubernetes": "kubernetes", "k8s": "kubernetes",
    "git": "git",
    "java": "java",
    "rust": "rust",
    "linux": "linux",
    "postgresql": "postgresql", "postgres": "postgresql",
    "html": "html_css", "css": "html_css", "html css": "html_css",
    "fastapi": "fastapi", "fast api": "fastapi",
    "flutter": "flutter",
    "graphql": "graphql",
    "microservices": "microservices",
    "blockchain": "blockchain",
    "deep learning": "deep_learning", "deeplearning": "deep_learning",
    "devops": "devops_cicd", "cicd": "devops_cicd", "ci/cd": "devops_cicd",
    "aws": "aws_cloud", "cloud": "aws_cloud", "aws cloud": "aws_cloud",
    "securite": "securite_web", "sécurité": "securite_web", "security": "securite_web",
    # IA / Data
    "artificial intelligence": "intelligence_artificielle",
    "intelligence artificielle": "intelligence_artificielle",
    "ia": "intelligence_artificielle", "ai": "intelligence_artificielle",
    "machine learning": "machine_learning", "ml": "machine_learning",
    "data science": "data_science", "datascience": "data_science",
    "nlp": "nlp", "natural language": "nlp",
    "computer vision": "computer_vision", "vision": "computer_vision",
    "mlops": "mlops",
    "power bi": "powerbi", "powerbi": "powerbi",
    "spark": "spark", "apache spark": "spark",
    "statistiques": "statistiques", "stats": "statistiques",
    "reinforcement learning": "reinforcement_learning",
    "time series": "time_series", "séries temporelles": "time_series",
    "recommender": "recommender_systems", "recommendation": "recommender_systems",
    # Business
    "finance": "finance",
    "marketing": "marketing_digital", "marketing digital": "marketing_digital",
    "comptabilite": "comptabilite", "comptabilité": "comptabilite",
    "entrepreneuriat": "entrepreneuriat",
    "management": "management_strategique",
    "negociation": "negociation", "négociation": "negociation",
    "rh": "rh_gestion_talents", "ressources humaines": "rh_gestion_talents",
    "supply chain": "supply_chain", "logistique": "supply_chain",
    "vente": "vente_b2b", "b2b": "vente_b2b",
    "lean": "lean_management", "lean management": "lean_management",
    "product management": "product_management", "product": "product_management",
    "communication": "communication_interne",
    # Design
    "ux": "ux_ui_design", "ui": "ux_ui_design", "ux/ui": "ux_ui_design", "ux ui": "ux_ui_design",
    "figma": "figma",
    "design graphique": "design_graphique", "graphic design": "design_graphique",
    "3d": "3d_blender", "blender": "3d_blender",
    "motion design": "motion_design", "motion": "motion_design",
    "accessibilite": "accessibilite_web", "accessibilité": "accessibilite_web",
    "design system": "design_system",
    # Langues
    "anglais": "anglais_business", "english": "anglais_business",
    "espagnol": "espagnol", "spanish": "espagnol",
    "arabe": "arabe_des_affaires", "arabic": "arabe_des_affaires",
    "francais": "francais_professionnel", "français": "francais_professionnel",
    "prise de parole": "communication_prise_parole", "public speaking": "communication_prise_parole",
    # Sciences
    "mathematiques": "mathematiques", "mathématiques": "mathematiques", "math": "mathematiques",
    "physique": "physique_quantique", "physique quantique": "physique_quantique",
    "biologie": "biologie_moleculaire",
    "chimie": "chimie_organique",
    "astronomie": "astronomie",
    "ecologie": "ecologie", "écologie": "ecologie",
    "neurosciences": "neurosciences",
    # Autres
    "excel": "excel_avance", "microsoft excel": "excel_avance",
    "sql": "sql",
    "gestion de projet": "gestion_projet", "project management": "gestion_projet",
    "scrum": "scrum_agile", "agile": "scrum_agile",
    "psychologie": "psychologie",
    "gestion du temps": "gestion_temps", "time management": "gestion_temps",
    "intelligence emotionnelle": "intelligence_emotionnelle",
    "mindfulness": "mindfulness", "méditation": "mindfulness",
    "prise de decision": "prise_de_decision", "decision making": "prise_de_decision",
}


class FormationLoader:
    """Chargeur centralisé et indexé de toutes les formations JSON."""

    def __init__(self):
        self._formations = {}       # clé (stem) → données JSON complètes
        self._index_sujet = {}      # sujet normalisé → clé
        self._index_domaine = {}    # domaine → [clés]
        self._loaded = False

    def charger_tout(self):
        """Charge tous les fichiers JSON de tous les sous-dossiers."""
        if self._loaded:
            return

        self._charger_interne()

    def recharger_tout(self):
        """Force le rechargement depuis le disque (utile après correction)."""
        self._formations = {}
        self._index_sujet = {}
        self._index_domaine = {}
        self._charger_interne()
        self._loaded = True
        logger.info(f"[FormationLoader] 🔄 Rechargement forcé : {len(self._formations)} formations.")

    def _charger_interne(self):
        """Logique interne de chargement."""
        if not FORMATIONS_JSON_DIR.exists():
            logger.warning(f"Dossier formations introuvable: {FORMATIONS_JSON_DIR}")
            return

        json_files = list(FORMATIONS_JSON_DIR.glob("**/*.json"))
        logger.info(f"[FormationLoader] Chargement de {len(json_files)} formations...")

        for json_file in json_files:
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    data = json.load(f)

                # Clé = nom du fichier sans extension et sans le préfixe "formation_"
                stem = json_file.stem.lower()
                cle = stem.replace("formation_", "")

                self._formations[cle] = data

                # Indexer par sujet
                sujet = data.get("sujet", data.get("titre", "")).lower()
                if sujet:
                    self._index_sujet[sujet] = cle

                # Indexer aussi par la clé brute du fichier
                self._index_sujet[cle] = cle
                self._index_sujet[stem] = cle

                # Indexer par domaine
                domaine = data.get("domaine", json_file.parent.name)
                if domaine not in self._index_domaine:
                    self._index_domaine[domaine] = []
                self._index_domaine[domaine].append(cle)

            except Exception as e:
                logger.error(f"Erreur chargement {json_file.name}: {e}")

        self._loaded = True
        logger.info(f"[FormationLoader] ✅ {len(self._formations)} formations chargées, {len(self._index_domaine)} domaines")

    def _similarity(self, a: str, b: str) -> float:
        """Similarité entre deux chaînes (0-1)."""
        return SequenceMatcher(None, a.lower().strip(), b.lower().strip()).ratio()

    def trouver_formation(self, sujet: str) -> dict | None:
        """
        Trouve la formation la plus pertinente pour un sujet donné.
        
        Priorité:
        1. Alias exact
        2. Match exact sur clé de fichier
        3. Match exact dans l'index de sujets
        4. Fuzzy matching sur tous les sujets/clés
        
        Returns: dict complet de la formation, ou None si rien trouvé
        """
        self.charger_tout()
        t = sujet.lower().strip()

        # 1. Alias direct
        if t in ALIAS_MAP:
            cle = ALIAS_MAP[t]
            if cle in self._formations:
                logger.info(f"[FormationLoader] Trouvé via alias: '{t}' → '{cle}'")
                return self._formations[cle]

        # 2. Match exact sur clé
        cle_norm = t.replace(" ", "_").replace("-", "_")
        if cle_norm in self._formations:
            logger.info(f"[FormationLoader] Trouvé via clé exacte: '{cle_norm}'")
            return self._formations[cle_norm]

        # 3. Match exact dans l'index sujet
        if t in self._index_sujet:
            return self._formations[self._index_sujet[t]]

        # 4. Fuzzy matching
        best_score = 0.0
        best_cle = None

        # Chercher dans les alias
        for alias, cle in ALIAS_MAP.items():
            score = self._similarity(t, alias)
            if score > best_score:
                best_score = score
                best_cle = cle

        # Chercher dans les sujets indexés
        for sujet_idx, cle in self._index_sujet.items():
            score = self._similarity(t, sujet_idx)
            if score > best_score:
                best_score = score
                best_cle = cle

        # Chercher dans les titres des formations
        for cle, data in self._formations.items():
            titre = data.get("sujet", "")
            score = self._similarity(t, titre)
            if score > best_score:
                best_score = score
                best_cle = cle

        # Seuil minimum de 0.45 pour la pertinence
        if best_cle and best_score >= 0.45:
            logger.info(f"[FormationLoader] Trouvé via fuzzy: '{t}' → '{best_cle}' (score={best_score:.2f})")
            return self._formations[best_cle]

        logger.info(f"[FormationLoader] Aucune formation trouvée pour '{t}' (meilleur score={best_score:.2f})")
        return None

    def lister_domaines(self) -> dict:
        """Retourne un dict domaine → liste de formations {name, data}."""
        self.charger_tout()
        result = {}
        for domaine, cles in self._index_domaine.items():
            result[domaine] = []
            for cle in cles:
                data = self._formations[cle]
                result[domaine].append({
                    "name": data.get("sujet", cle),
                    "data": data,
                })
        return result

    def get_toutes_formations(self) -> dict:
        """Retourne toutes les formations {clé → données}."""
        self.charger_tout()
        return self._formations

    def count(self) -> int:
        """Nombre total de formations chargées."""
        self.charger_tout()
        return len(self._formations)


# Singleton global
_loader = None

def get_formation_loader() -> FormationLoader:
    """Retourne le singleton FormationLoader."""
    global _loader
    if _loader is None:
        _loader = FormationLoader()
        _loader.charger_tout()
    return _loader
