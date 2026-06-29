"""
FICHIER: analyseur.py
ROLE: Analyseur universel pour tous les certificats uploadés par les employés
"""

import os
import re
import pytesseract
import pdf2image
from PIL import Image
from datetime import datetime

# Configuration des chemins (ADAPTER A VOTRE PC)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
POPPLER_PATH = r'C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\poppler-25.12.0\Library\bin'
os.environ['PATH'] = POPPLER_PATH + ';' + os.environ.get('PATH', '')

class AnalyseurUniversel:
    """
    Analyseur universel pour tous les certificats
    Utilise par l'API quand un employe upload un fichier
    """
    
    def __init__(self):
        """Initialise l'analyseur"""
        print("Analyseur universel initialise")
        
        # Liste des organismes connus
        self.organismes_connus = [
            "DataCamp", "Alight", "Microsoft", "Google", "Cisco", "Oracle",
            "IBM", "Amazon", "AWS", "LinkedIn", "Coursera", "Udemy",
            "OpenClassrooms", "Simplon", "AFPA", "CNED", "University",
            "Ecole", "School", "College", "Institut", "Academy", "Scrum"
        ]
    
    def extraire_texte(self, chemin_fichier):
        """
        Extrait le texte d'un fichier (image ou PDF)
        
        Args:
            chemin_fichier: Chemin vers le fichier uploade
            
        Returns:
            str: Texte extrait
        """
        print(f"Analyse du fichier: {os.path.basename(chemin_fichier)}")
        
        try:
            # Si c'est un PDF
            if chemin_fichier.lower().endswith('.pdf'):
                print("   Conversion PDF en image...")
                images = pdf2image.convert_from_path(chemin_fichier, dpi=300)
                image = images[0]
                print(f"   {len(images)} page(s) convertie(s)")
            else:
                # Si c'est une image
                print("   Chargement de l'image...")
                image = Image.open(chemin_fichier)
            
            # Redimensionner si trop grande
            max_size = (2000, 2000)
            image.thumbnail(max_size, Image.Resampling.LANCZOS)
            print(f"   Dimensions: {image.size[0]}x{image.size[1]}")
            
            # OCR avec Tesseract
            print("   Reconnaissance de texte (OCR)...")
            texte = pytesseract.image_to_string(
                image, 
                lang='fra+eng',
                config='--psm 6 --oem 3'
            )
            
            print(f"   Texte extrait: {len(texte)} caracteres")
            return texte
            
        except Exception as e:
            print(f"   Erreur: {str(e)}")
            return None
    
    def extraire_informations(self, texte):
        """
        Extrait les informations structurees du texte
        
        Args:
            texte: Texte brut extrait par OCR
            
        Returns:
            dict: Informations structurees
        """
        infos = {
            'nom': None,
            'prenom': None,
            'formation': None,
            'organisme': None,
            'date_obtention': None,
            'note': None,
            'certificat_id': None
        }
        
        if not texte:
            return infos
        
        # Afficher le texte pour debug
        print("\n   TEXTE BRUT EXTRAIT:")
        print("-" * 40)
        print(texte)
        print("-" * 40)
        
        # Nettoyer le texte pour faciliter l'extraction
        texte_propre = re.sub(r'\n+', ' ', texte)  # Remplacer les retours a la ligne par des espaces
        texte_propre = re.sub(r'\s+', ' ', texte_propre)  # Supprimer les espaces multiples
        
        # 1. EXTRAIRE LE NOM
        # Patterns pour differents formats de nom
        patterns_nom = [
            # Format DataCamp
            r'AWARDED TO\s*([A-Za-z\s]+?)(?:\s+FOR|\s+IN|\s*$)',
            # Format Scrum
            r'certify that\s*([A-Za-z\s]+?)(?:\s+has|\s+is|\s*$)',
            r'This is to certify that\s*([A-Za-z\s]+?)(?:\s+has|\s*$)',
            # Format generique (deux mots avec majuscules)
            r'([A-Z][a-z]+\s+[A-Z][a-z]+)',
            # Secours : capture de tout nom possible
            r'(?:^|\n)([a-z]+\s+[a-z]+)(?:\n|$)'
        ]
        
        for pattern in patterns_nom:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                nom_complet = match.group(1).strip() if len(match.groups()) > 0 else match.group(0).strip()
                
                # Nettoyer le nom (enlever les mots qui suivent)
                nom_complet = re.sub(r'\s+FOR.*$', '', nom_complet, flags=re.IGNORECASE)
                nom_complet = re.sub(r'\s+has.*$', '', nom_complet, flags=re.IGNORECASE)
                nom_complet = re.sub(r'\s+is.*$', '', nom_complet, flags=re.IGNORECASE)
                
                # Nettoyer les espaces multiples
                nom_complet = re.sub(r'\s+', ' ', nom_complet).strip()
                
                if nom_complet:
                    # Separer prenom et nom
                    parties = nom_complet.split()
                    if len(parties) >= 2:
                        infos['prenom'] = parties[0].capitalize()
                        infos['nom'] = ' '.join(parties[1:]).capitalize()
                    else:
                        infos['nom'] = nom_complet.capitalize()
                    
                    print(f"   Nom trouve: {nom_complet}")
                    break
        
        # 2. EXTRAIRE LA FORMATION
        patterns_formation = [
            # Format DataCamp
            r'COMPLETING\s*([A-Za-z\s]+?)(?:\s+LENGTH|\s+ON|\s*$)',
            # Format Scrum
            r'certification exam for\s*([A-Za-z\s]+?)(?:\s+and|\s*$)',
            r'designated as an?\s*([A-Za-z\s]+?)(?:\s*\||\s*$)',
            # Format generique
            r'(?:^|\n)([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)(?:\n|$)'
        ]
        
        for pattern in patterns_formation:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                formation = match.group(1).strip() if len(match.groups()) > 0 else match.group(0).strip()
                
                # Nettoyer la formation
                formation = re.sub(r'\s+LENGTH.*$', '', formation, flags=re.IGNORECASE)
                formation = re.sub(r'\s+ON.*$', '', formation, flags=re.IGNORECASE)
                formation = re.sub(r'\s+and.*$', '', formation, flags=re.IGNORECASE)
                formation = re.sub(r'\s+', ' ', formation).strip()
                
                if formation:
                    infos['formation'] = formation
                    print(f"   Formation trouvee: {formation}")
                    break
        
        # 3. EXTRAIRE LA DATE
        patterns_date = [
            r'Granted Date\s*:?\s*([A-Za-z]+\s+\d{1,2},?\s*\d{4})',
            r'COMPLETED ON\s*:?\s*([A-Za-z]+\s+\d{1,2},?\s*\d{4})',
            r'Date\s*:?\s*(\d{2}[/-]\d{2}[/-]\d{4})',
            r'(\d{2}[/-]\d{2}[/-]\d{4})'
        ]
        
        for pattern in patterns_date:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                date_val = match.group(1).strip() if len(match.groups()) > 0 else match.group(0).strip()
                if date_val:
                    infos['date_obtention'] = date_val
                    print(f"   Date trouvee: {date_val}")
                    break
        
        # 4. EXTRAIRE L'ORGANISME
        # Chercher d'abord dans la liste des organismes connus
        for organisme in self.organismes_connus:
            if organisme.lower() in texte.lower():
                infos['organisme'] = organisme
                print(f"   Organisme trouve: {organisme}")
                break
        
        # Si pas trouve, chercher avec patterns
        if not infos['organisme']:
            patterns_org = [
                r'(?:^|\n)([A-Z][a-z]+(?:\.(?:com|org|io|net)))',
                r'([A-Z][a-z]+(?:[A-Z][a-z]+))'
            ]
            for pattern in patterns_org:
                match = re.search(pattern, texte)
                if match:
                    org = match.group(1).strip()
                    if org and len(org) > 3:
                        infos['organisme'] = org
                        print(f"   Organisme trouve: {org}")
                        break
        
        # 5. EXTRAIRE LA NOTE
        patterns_note = [
            r'(\d{1,3}\s*%)',
            r'(\d{1,3}/\d{1,3})'
        ]
        
        for pattern in patterns_note:
            match = re.search(pattern, texte)
            if match:
                note = match.group(1).strip() if len(match.groups()) > 0 else match.group(0).strip()
                if note:
                    infos['note'] = note
                    print(f"   Note trouvee: {note}")
                    break
        
        # 6. EXTRAIRE L'ID DU CERTIFICAT
        patterns_id = [
            r'[#]\s*(\d+)',
            r'ID\s*:?\s*(\d+)',
            r'Certificate\s+ID\s*:?\s*(\d+)'
        ]
        
        for pattern in patterns_id:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                cert_id = match.group(1).strip()
                if cert_id:
                    infos['certificat_id'] = cert_id
                    print(f"   ID trouve: {cert_id}")
                    break
        
        return infos
    
    def analyser(self, chemin_fichier):
        """
        Analyse complete d'un certificat uploade
        
        Args:
            chemin_fichier: Chemin vers le fichier uploade
            
        Returns:
            dict: Resultat structure pour l'interface employe
        """
        print("\n" + "="*60)
        print("ANALYSE DE CERTIFICAT")
        print("="*60)
        
        # 1. Extraire le texte
        texte = self.extraire_texte(chemin_fichier)
        
        if not texte:
            return {
                'success': False,
                'erreur': "Impossible d'extraire le texte du fichier",
                'fichier': os.path.basename(chemin_fichier)
            }
        
        # 2. Extraire les informations
        infos = self.extraire_informations(texte)
        
        # 3. Calculer un score de confiance
        champs_trouves = sum(1 for v in infos.values() if v)
        confiance = round(champs_trouves / len(infos), 2)
        
        # 4. Preparer le resultat pour l'interface
        resultat = {
            'success': True,
            'fichier': os.path.basename(chemin_fichier),
            'date_analyse': datetime.now().isoformat(),
            'confiance': confiance,
            'statut': 'automatique' if confiance >= 0.5 else 'a_valider',
            'informations': infos,
            'texte_brut': texte[:500] + '...' if len(texte) > 500 else texte
        }
        
        print("\n" + "="*60)
        print("RESULTAT DE L'ANALYSE")
        print("="*60)
        print(f"Fichier: {resultat['fichier']}")
        print(f"Confiance: {confiance}")
        print(f"Statut: {resultat['statut']}")
        print("\nInformations extraites:")
        for champ, valeur in infos.items():
            if valeur:
                print(f"  + {champ}: {valeur}")
            else:
                print(f"  - {champ}: Non detecte")
        
        return resultat
    
    def analyser_batch(self, dossier):
        """
        Analyse tous les fichiers d'un dossier (pour tests)
        
        Args:
            dossier: Chemin vers le dossier contenant les fichiers
        """
        print("\nANALYSE DE DOSSIER: " + dossier)
        
        if not os.path.exists(dossier):
            print("Dossier non trouve")
            return []
        
        fichiers = [f for f in os.listdir(dossier) 
                   if f.lower().endswith(('.png', '.jpg', '.jpeg', '.pdf'))]
        
        print(f"{len(fichiers)} fichier(s) trouve(s)")
        
        resultats = []
        for fichier in fichiers:
            chemin = os.path.join(dossier, fichier)
            resultat = self.analyser(chemin)
            resultats.append({
                'fichier': fichier,
                'resultat': resultat
            })
        
        return resultats


# ============================================================
# TEST RAPIDE
# ============================================================
if __name__ == "__main__":
    import sys
    
    print("\n" + "="*70)
    print("TEST DE L'ANALYSEUR UNIVERSEL")
    print("="*70)
    
    # Creer l'analyseur
    analyseur = AnalyseurUniversel()
    
    # Si un chemin est passe en argument
    if len(sys.argv) > 1:
        chemin = sys.argv[1]
        analyseur.analyser(chemin)
    else:
        # Sinon, analyser le dossier de test
        dossier_test = "certificats_test"
        if os.path.exists(dossier_test):
            analyseur.analyser_batch(dossier_test)
        else:
            print(f"\nDossier {dossier_test} non trouve")
            print("   Utilisation: python analyseur.py <chemin_fichier>")