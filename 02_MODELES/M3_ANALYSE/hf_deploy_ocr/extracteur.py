"""
FICHIER: extracteur.py
ROLE: Extraire les informations de TOUS types de certificats
AUTEUR: [Votre Nom]
DATE: Février 2026
"""

import re
import json

class ExtracteurInfos:
    """Extracteur universel qui s'adapte à tout type de certificat"""
    
    def __init__(self, chemin_patterns="patterns.json"):
        with open(chemin_patterns, 'r', encoding='utf-8') as f:
            self.patterns = json.load(f)
    
    def extraire_date(self, texte):
        """Extrait une date quel que soit le format"""
        patterns_date = [
            # Format DataCamp: FEB 20, 2026
            r'COMPLETED ON\s*([A-Z]{3,9}\s+\d{1,2},?\s*\d{4})',
            r'([A-Z]{3,9}\s+\d{1,2},?\s*\d{4})',
            # Format français: 15/03/2025
            r'(\d{2}[/-]\d{2}[/-]\d{4})',
            # Format international: 2025-03-15
            r'(\d{4}-\d{2}-\d{2})',
            # Format texte: 15 mars 2025
            r'(\d{1,2}\s+(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)\s+\d{4})',
        ]
        
        for pattern in patterns_date:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                return match.group(1).strip() if match.groups() else match.group(0).strip()
        return None
    
    def extraire_nom(self, texte):
        """Extrait un nom quel que soit le format"""
        patterns_nom = [
            # DataCamp style
            r'AWARDED TO\s*([A-Za-zÀ-ÿ\s]+?)(?:\n|FOR|$)',
            r'HAS BEEN AWARDED TO\s*([A-Za-zÀ-ÿ\s]+?)(?:\n|FOR|$)',
            # Français standard
            r'Nom[ :]*([A-Za-zÀ-ÿ\s]+)',
            r'Prénom[ :]*([A-Za-zÀ-ÿ\s]+)',
            r'Décerné à[ :]*([A-Za-zÀ-ÿ\s]+)',
            r'Participant[ :]*([A-Za-zÀ-ÿ\s]+)',
            # Anglais
            r'Name[ :]*([A-Za-z\s]+)',
            r'This certifies that\s*([A-Za-z\s]+)',
            r'Presented to\s*([A-Za-z\s]+)',
        ]
        
        for pattern in patterns_nom:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                nom = match.group(1).strip()
                # Nettoyer le nom (enlever les mots clés qui suivent)
                nom = re.sub(r'\s+(FOR|HAS|AWARDED).*$', '', nom, flags=re.IGNORECASE)
                return nom if nom else None
        return None
    
    def extraire_formation(self, texte):
        """Extrait le nom de la formation quel que soit le format"""
        patterns_formation = [
            # DataCamp style
            r'COMPLETING\s*([A-Za-zÀ-ÿ\s]+?)(?:\n|LENGTH|ON|$)',
            r'FOR SUCCESSFULLY COMPLETING\s*([A-Za-zÀ-ÿ\s]+?)(?:\n|LENGTH|ON|$)',
            r'COMPLETED\s*([A-Za-zÀ-ÿ\s]+?)(?:\n|ON|$)',
            # Français
            r'Formation[ :]*([A-Za-zÀ-ÿ\s]+)',
            r'Cours[ :]*([A-Za-zÀ-ÿ\s]+)',
            # Anglais
            r'Course[ :]*([A-Za-z\s]+)',
            r'Training[ :]*([A-Za-z\s]+)',
            r'Program[ :]*([A-Za-z\s]+)',
            r'has completed\s*([A-Za-z\s]+)',
            r'successfully completed\s*([A-Za-z\s]+)',
        ]
        
        for pattern in patterns_formation:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                formation = match.group(1).strip()
                # Nettoyer la formation
                formation = re.sub(r'\s+(LENGTH|ON|COMPLETED).*$', '', formation, flags=re.IGNORECASE)
                return formation if formation else None
        return None
    
    def extraire_organisme(self, texte):
        """Extrait l'organisme certificateur"""
        # Liste des organismes connus
        for organisme in self.patterns.get('organisme_connus', []):
            if organisme.lower() in texte.lower():
                return organisme
        
        # Chercher des patterns génériques
        patterns_org = [
            r'Organisme[ :]*([A-Za-zÀ-ÿ\s]+)',
            r'Délivré par[ :]*([A-Za-zÀ-ÿ\s]+)',
            r'Issued by[ :]*([A-Za-z\s]+)',
            r'Presented by[ :]*([A-Za-z\s]+)',
            r'([A-Za-z]+\.(com|org|io|net))',
            r'(DataCamp|Microsoft|Google|Cisco|IBM)'
        ]
        
        for pattern in patterns_org:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                return match.group(1).strip() if match.groups() else match.group(0).strip()
        return None
    
    def extraire_note(self, texte):
        """Extrait une note ou un score"""
        patterns_note = [
            r'(\d{1,3}\s*%)',
            r'(\d{1,3}/\d{1,3})',
            r'Note[ :]*(\d{1,3})',
            r'Score[ :]*(\d{1,3})',
        ]
        
        for pattern in patterns_note:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                return match.group(1).strip() if match.groups() else match.group(0).strip()
        return None
    
    def extraire_email(self, texte):
        """Extrait un email"""
        pattern = r'([\w\.-]+@[\w\.-]+\.[a-z]{2,})'
        match = re.search(pattern, texte, re.IGNORECASE)
        return match.group(1) if match else None
    
    def extraire_tout(self, texte):
        """Extrait TOUTES les informations possibles"""
        infos = {
            'nom': self.extraire_nom(texte),
            'formation': self.extraire_formation(texte),
            'organisme': self.extraire_organisme(texte),
            'date': self.extraire_date(texte),
            'note': self.extraire_note(texte),
            'email': self.extraire_email(texte)
        }
        
        # Nettoyer les valeurs
        for key, value in infos.items():
            if value:
                infos[key] = value.strip()
        
        return infos
def extraire_force(self, texte):
    """Extraction forcée sans patterns - dernier recours"""
    infos = {}
    
    # Chercher des noms (2 mots avec majuscules)
    mots = texte.split()
    for i in range(len(mots)-1):
        if (len(mots[i]) > 2 and mots[i][0].isupper() and 
            len(mots[i+1]) > 2 and mots[i+1][0].isupper()):
            infos['nom'] = f"{mots[i]} {mots[i+1]}"
            break
    
    # Chercher des formations (mots techniques)
    formations = ['Python', 'Java', 'Azure', 'AWS', 'Excel', 'SQL', 
                  'Data', 'Management', 'Project', 'Agile']
    for mot in mots:
        if mot in formations:
            infos['formation'] = mot
            break
    
    # Chercher des dates
    import re
    date_match = re.search(r'\d{2}[/-]\d{2}[/-]\d{4}', texte)
    if date_match:
        infos['date'] = date_match.group(0)
    
    return infos