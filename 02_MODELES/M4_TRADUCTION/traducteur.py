"""
FICHIER: traducteur.py
ROLE: Traducteur principal pour l'interface employé
AUTEUR: [Votre Nom]
DATE: Février 2026
"""

import re
from datetime import datetime
from detecteur import DetecteurLangue
from dictionnaire import GestionnaireDictionnaire

class Traducteur:
    """
    Traducteur spécialisé pour le vocabulaire RH
    
    Utilisation:
        trad = Traducteur()
        resultat = trad.traduire("Je veux une formation")
        print(resultat['texte_traduit'])  # "I want a training"
    """
    
    def __init__(self, chemin_dictionnaire="data/dictionnaire.json"):
        """
        Initialise le traducteur
        
        Args:
            chemin_dictionnaire: Chemin vers le fichier dictionnaire
        """
        print("\n" + "="*60)
        print("INITIALISATION DU TRADUCTEUR")
        print("="*60)
        
        self.detecteur = DetecteurLangue()
        self.dictionnaire = GestionnaireDictionnaire(chemin_dictionnaire)
        
        # Statistiques
        self.stats = {
            'traductions': 0,
            'mots_traduits': 0,
            'mots_non_trouves': 0
        }
        
        print("✅ Traducteur prêt")
        print("="*60)
    
    def traduire(self, texte, cible='en'):
        """
        Traduit un texte vers la langue cible
        
        Args:
            texte: Le texte à traduire
            cible: Langue cible ('en', 'fr')
            
        Returns:
            dict: Résultat de la traduction
        """
        # 1. Détecter la langue source
        detection = self.detecteur.detecter(texte)
        source = detection['langue']
        
        # Si la source = cible, pas besoin de traduire
        if source == cible:
            return {
                'success': True,
                'texte_original': texte,
                'texte_traduit': texte,
                'source': source,
                'cible': cible,
                'note': 'Déjà dans la langue cible'
            }
        
        # 2. Tokenisation (découpage intelligent)
        tokens = self._tokeniser(texte)
        
        # 3. Traduction
        mots_traduits = []
        mots_non_trouves = []
        
        for token in tokens:
            # Vérifier si c'est de la ponctuation
            if self._est_ponctuation(token):
                mots_traduits.append(token)
                continue
            
            # Nettoyer le token (enlever ponctuation attachée)
            mot_propre = re.sub(r'[^\w]', '', token)
            if not mot_propre:
                mots_traduits.append(token)
                continue
            
            # Chercher la traduction
            traduction = self.dictionnaire.chercher(mot_propre, source, cible)
            
            if traduction:
                # Garder la casse du mot original
                if token[0].isupper():
                    traduction = traduction.capitalize()
                mots_traduits.append(traduction)
                self.stats['mots_traduits'] += 1
            else:
                # Mot non trouvé, on le garde entre crochets
                mots_traduits.append(f"[{token}]")
                mots_non_trouves.append(token)
                self.stats['mots_non_trouves'] += 1
        
        # 4. Reconstruction de la phrase
        texte_traduit = self._reconstruire(mots_traduits)
        
        # 5. Post-traitement
        texte_traduit = self._post_traiter(texte_traduit, source, cible)
        
        # 6. Statistiques
        self.stats['traductions'] += 1
        nb_mots = len([t for t in tokens if not self._est_ponctuation(t)])
        
        return {
            'success': True,
            'texte_original': texte,
            'texte_traduit': texte_traduit,
            'source': source,
            'cible': cible,
            'confiance_source': detection['confiance'],
            'taux_conversion': round((nb_mots - len(mots_non_trouves)) / nb_mots, 2) if nb_mots > 0 else 1,
            'mots_traduits': nb_mots - len(mots_non_trouves),
            'mots_total': nb_mots,
            'mots_non_trouves': mots_non_trouves,
            'timestamp': datetime.now().isoformat()
        }
    
    def _tokeniser(self, texte):
        """
        Découpe le texte en tokens en gardant la ponctuation
        
        Args:
            texte: Le texte à découper
            
        Returns:
            list: Liste de tokens
        """
        # Pattern qui capture les mots et la ponctuation
        tokens = re.findall(r'\b\w+\b|[^\w\s]', texte)
        return tokens
    
    def _est_ponctuation(self, token):
        """Vérifie si un token est de la ponctuation"""
        return re.match(r'^[^\w]+$', token) is not None
    
    def _reconstruire(self, tokens):
        """
        Reconstruit une phrase à partir des tokens
        
        Args:
            tokens: Liste de tokens
            
        Returns:
            str: Phrase reconstruite
        """
        phrase = ''
        for i, token in enumerate(tokens):
            # Ajouter un espace avant les mots (sauf premier et sauf ponctuation)
            if i > 0 and not self._est_ponctuation(token):
                phrase += ' '
            phrase += token
        return phrase
    
    def _post_traiter(self, texte, source, cible):
        """
        Applique des règles de post-traitement
        
        Args:
            texte: Texte traduit
            source: Langue source
            cible: Langue cible
            
        Returns:
            str: Texte amélioré
        """
        # Règle: Enlever les espaces avant la ponctuation
        texte = re.sub(r'\s+([,.;:!?])', r'\1', texte)
        
        # Règle: Majuscule en début de phrase
        if texte and texte[0].islower():
            texte = texte[0].upper() + texte[1:]
        
        # Règle spéciale pour français -> anglais
        if source == 'fr' and cible == 'en':
            # Inversion adjectif-nom pour les formations
            texte = re.sub(r'formation\s+(\w+)', r'\1 training', texte)
        
        return texte
    
    def get_stats(self):
        """Retourne les statistiques d'utilisation"""
        return self.stats


# ============================================================
# TEST RAPIDE
# ============================================================
if __name__ == "__main__":
    print("\n" + "="*70)
    print("TEST DU TRADUCTEUR")
    print("="*70)
    
    # Créer le traducteur
    trad = Traducteur()
    
    # Phrases de test
    tests = [
        "Je veux une formation Python",
        "Le budget est de 1500 euros",
        "Comment ajouter un certificat",
        "Merci beaucoup pour votre aide",
        "The training request is pending",
        "مدير الموارد البشرية"
    ]
    
    print("\nRÉSULTATS DES TESTS:")
    print("-" * 70)
    
    for test in tests:
        print(f"\nOriginal: {test}")
        resultat = trad.traduire(test, cible='en')
        print(f"Traduit : {resultat['texte_traduit']}")
        print(f"         (source: {resultat['source']}, confiance: {resultat['confiance_source']})")
        print(f"         {resultat['mots_traduits']}/{resultat['mots_total']} mots traduits")
        
        if resultat['mots_non_trouves']:
            print(f"         Mots inconnus: {', '.join(resultat['mots_non_trouves'])}")
    
    print("\n" + "="*70)
    print("STATISTIQUES")
    print("="*70)
    stats = trad.get_stats()
    print(f"Traductions: {stats['traductions']}")
    print(f"Mots traduits: {stats['mots_traduits']}")
    print(f"Mots inconnus: {stats['mots_non_trouves']}")