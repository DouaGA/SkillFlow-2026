"""
FICHIER: dictionnaire.py
ROLE: Gérer le dictionnaire bilingue JSON
AUTEUR: [Votre Nom]
DATE: Février 2026
"""

import json
from pathlib import Path

class GestionnaireDictionnaire:
    """
    Charge et gère le dictionnaire depuis un fichier JSON
    
    Utilisation:
        dico = GestionnaireDictionnaire()
        trad = dico.chercher("formation")
        print(trad)  # "training"
    """
    
    def __init__(self, chemin="data/dictionnaire.json"):
        """
        Initialise le gestionnaire
        
        Args:
            chemin: Chemin vers le fichier dictionnaire
        """
        self.chemin = Path(__file__).parent / chemin
        self.dictionnaire = self._charger()
        print(f"✅ Dictionnaire chargé: {self.compter_mots()} mots")
    
    def _charger(self):
        """Charge le dictionnaire depuis le fichier"""
        try:
            with open(self.chemin, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("⚠️ Fichier non trouvé, création d'un dictionnaire vide")
            return {
                "fr_en": {},
                "en_fr": {},
                "expressions": {}
            }
    
    def chercher(self, mot, source='fr', cible='en'):
        """
        Cherche un mot dans le dictionnaire
        
        Args:
            mot: Mot à traduire
            source: Langue source ('fr', 'en')
            cible: Langue cible ('en', 'fr')
            
        Returns:
            str: Traduction ou None
        """
        if not mot:
            return None
        
        mot_cle = mot.lower().strip()
        cle = f"{source}_{cible}"
        
        # Chercher d'abord dans les expressions
        if source == 'fr' and cible == 'en':
            for expr, trad in self.dictionnaire.get('expressions', {}).items():
                if expr.lower() == mot_cle:
                    return trad
        
        # Chercher dans le dictionnaire principal
        if cle in self.dictionnaire:
            return self.dictionnaire[cle].get(mot_cle)
        
        return None
    
    def ajouter(self, mot, traduction, source='fr', cible='en'):
        """
        Ajoute un nouveau mot au dictionnaire
        
        Args:
            mot: Mot source
            traduction: Traduction
            source: Langue source
            cible: Langue cible
        """
        mot_cle = mot.lower().strip()
        trad_cle = traduction.lower().strip()
        
        cle = f"{source}_{cible}"
        
        if cle not in self.dictionnaire:
            self.dictionnaire[cle] = {}
        
        self.dictionnaire[cle][mot_cle] = trad_cle
        self._sauvegarder()
        print(f"✅ Mot ajouté: {mot} -> {traduction}")
    
    def _sauvegarder(self):
        """Sauvegarde le dictionnaire"""
        self.chemin.parent.mkdir(exist_ok=True)
        with open(self.chemin, 'w', encoding='utf-8') as f:
            json.dump(self.dictionnaire, f, indent=2, ensure_ascii=False)
    
    def compter_mots(self):
        """Retourne le nombre total de mots"""
        total = 0
        for cle in ['fr_en', 'en_fr']:
            total += len(self.dictionnaire.get(cle, {}))
        total += len(self.dictionnaire.get('expressions', {}))
        return total
    
    def lister(self, source='fr', cible='en'):
        """Liste tous les mots pour une paire de langues"""
        cle = f"{source}_{cible}"
        return self.dictionnaire.get(cle, {})