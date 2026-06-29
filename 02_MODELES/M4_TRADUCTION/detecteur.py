"""
FICHIER: detecteur.py
ROLE: Détecter automatiquement la langue d'un texte (français, anglais, arabe)
AUTEUR: [Votre Nom]
DATE: Février 2026
VERSION: 2.0 (Améliorée)
"""

import re

class DetecteurLangue:
    """
    Détecte si un texte est en français, anglais ou arabe
    
    Utilisation:
        detecteur = DetecteurLangue()
        resultat = detecteur.detecter("Bonjour comment ça va")
        print(resultat['langue'])  # 'fr'
        print(resultat['confiance'])  # 0.83
    """
    
    def __init__(self):
        """Initialise les dictionnaires de mots enrichis"""
        
        # ============================================================
        # MOTS FRANÇAIS (COMPLET)
        # ============================================================
        self.mots_francais = [
            # Articles (9)
            'le', 'la', 'les', 'un', 'une', 'des', 'du', 'de', 'ce', 'cet', 'cette', 'ces',
            
            # Conjonctions (7)
            'et', 'ou', 'mais', 'donc', 'car', 'ni', 'or',
            
            # Prépositions (12)
            'dans', 'sur', 'sous', 'avec', 'sans', 'pour', 'par', 'vers', 'chez', 'entre',
            'pendant', 'depuis',
            
            # Pronoms personnels (16)
            'je', 'tu', 'il', 'elle', 'on', 'nous', 'vous', 'ils', 'elles',
            'me', 'te', 'se', 'lui', 'leur', 'eux', 'moi', 'toi', 'soi',
            
            # Pronoms possessifs (8)
            'mon', 'ton', 'son', 'notre', 'votre', 'leur', 'ma', 'ta', 'sa', 'mes', 'tes', 'ses',
            
            # Verbes fréquents (25)
            'est', 'sont', 'était', 'étaient', 'a', 'ont', 'avait', 'avaient',
            'être', 'avoir', 'faire', 'aller', 'venir', 'voir', 'pouvoir', 'vouloir',
            'savoir', 'devoir', 'falloir', 'mettre', 'prendre', 'comprendre',
            'dis', 'dit', 'fait', 'peut', 'veut', 'doit', 'faut',
            
            # Mots courants (15)
            'bonjour', 'salut', 'merci', 'svp', 'stp', 'oui', 'non', 'peut-être',
            'bien', 'mal', 'très', 'trop', 'assez', 'beaucoup', 'peu',
            
            # Mots RH (20)
            'formation', 'demande', 'certificat', 'budget', 'manager', 'employé',
            'compétence', 'session', 'catalogue', 'inscription', 'présence',
            'formateur', 'évaluation', 'objectif', 'carrière', 'poste',
            'équipe', 'projet', 'date', 'heure', 'lieu', 'prix', 'coût',
            'ressources', 'humaines', 'gestion', 'talent', 'recrutement'
        ]
        
        # ============================================================
        # MOTS ANGLAIS (COMPLET)
        # ============================================================
        self.mots_anglais = [
            # Articles (3)
            'the', 'a', 'an',
            
            # Conjonctions (8)
            'and', 'or', 'but', 'so', 'because', 'if', 'then', 'than',
            
            # Prépositions (15)
            'in', 'on', 'at', 'to', 'from', 'with', 'without', 'by', 'for', 'about',
            'under', 'over', 'between', 'among', 'through', 'during', 'since',
            
            # Pronoms personnels (20)
            'i', 'you', 'he', 'she', 'it', 'we', 'they',
            'me', 'him', 'her', 'us', 'them',
            'my', 'your', 'his', 'her', 'its', 'our', 'their',
            'mine', 'yours', 'his', 'hers', 'ours', 'theirs',
            
            # Verbes fréquents (30)
            'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did',
            'can', 'could', 'will', 'would', 'shall', 'should', 'may', 'might',
            'must', 'ought', 'need', 'dare',
            'say', 'said', 'get', 'got', 'make', 'made', 'go', 'went',
            'see', 'saw', 'know', 'knew', 'think', 'thought',
            
            # Mots courants (15)
            'hello', 'hi', 'thanks', 'thank', 'please', 'yes', 'no', 'maybe',
            'well', 'bad', 'very', 'too', 'enough', 'much', 'many',
            
            # Mots RH (20)
            'training', 'request', 'certificate', 'budget', 'manager', 'employee',
            'skill', 'session', 'catalog', 'registration', 'attendance',
            'trainer', 'evaluation', 'goal', 'career', 'position',
            'team', 'project', 'date', 'time', 'location', 'price', 'cost',
            'human', 'resources', 'management', 'talent', 'recruitment'
        ]
        
        # ============================================================
        # ARABE (détection par caractères)
        # ============================================================
        self.pattern_arabe = re.compile(r'[\u0600-\u06FF]')
    
    def detecter(self, texte):
        """
        Détecte la langue du texte avec calcul précis de confiance
        
        Args:
            texte: Le texte à analyser (peut être vide)
            
        Returns:
            dict: {
                'langue': 'fr'/'en'/'ar'/'inconnue',
                'confiance': float entre 0 et 1
            }
        """
        # Cas texte vide
        if not texte or not texte.strip():
            return {'langue': 'inconnue', 'confiance': 0}
        
        # Normalisation
        texte = texte.lower()
        
        # 1. DÉTECTION ARABE (par caractères)
        if self.pattern_arabe.search(texte):
            # Compter proportion de caractères arabes
            total_caracteres = len(texte)
            caracteres_arabes = len(re.findall(r'[\u0600-\u06FF]', texte))
            proportion_arabe = caracteres_arabes / total_caracteres if total_caracteres > 0 else 0
            
            if proportion_arabe > 0.3:  # Au moins 30% de caractères arabes
                return {
                    'langue': 'ar',
                    'confiance': round(min(proportion_arabe + 0.2, 0.99), 2)
                }
        
        # 2. TOKENISATION
        mots = re.findall(r'\b\w+\b', texte)
        if not mots:
            return {'langue': 'inconnue', 'confiance': 0}
        
        # 3. COMPTAGE
        score_fr = 0
        score_en = 0
        mots_connus = 0
        
        for mot in mots:
            if mot in self.mots_francais:
                score_fr += 1
                mots_connus += 1
            elif mot in self.mots_anglais:
                score_en += 1
                mots_connus += 1
        
        total_mots = len(mots)
        
        # 4. SI AUCUN MOT CONNU
        if mots_connus == 0:
            return {'langue': 'inconnue', 'confiance': 0}
        
        # 5. CALCUL DE LA CONFIANCE
        if score_fr > score_en:
            # La confiance est le ratio de mots français connus
            confiance = score_fr / total_mots
            # Bonus si beaucoup de mots français
            if score_fr > score_en * 2:
                confiance = min(confiance + 0.1, 1.0)
            return {
                'langue': 'fr',
                'confiance': round(confiance, 2)
            }
        elif score_en > score_fr:
            confiance = score_en / total_mots
            if score_en > score_fr * 2:
                confiance = min(confiance + 0.1, 1.0)
            return {
                'langue': 'en',
                'confiance': round(confiance, 2)
            }
        else:
            # Égalité parfaite
            return {
                'langue': 'fr',  # français par défaut
                'confiance': 0.5
            }
    
    def detecter_avec_details(self, texte):
        """
        Version détaillée qui retourne plus d'informations
        
        Returns:
            dict: {
                'langue': 'fr'/'en'/'ar',
                'confiance': 0.95,
                'details': {
                    'mots_fr': 5,
                    'mots_en': 1,
                    'total_mots': 10,
                    'pourcentage_fr': 50,
                    'pourcentage_en': 10
                }
            }
        """
        texte = texte.lower()
        mots = re.findall(r'\b\w+\b', texte)
        total = len(mots) if mots else 1
        
        compteur_fr = sum(1 for m in mots if m in self.mots_francais)
        compteur_en = sum(1 for m in mots if m in self.mots_anglais)
        
        # Détection arabe
        if self.pattern_arabe.search(texte):
            return {
                'langue': 'ar',
                'confiance': 0.95,
                'details': {
                    'methode': 'caracteres_arabes',
                    'texte_original': texte[:50] + '...' if len(texte) > 50 else texte
                }
            }
        
        # Détection principale
        resultat = self.detecter(texte)
        
        # Ajouter les détails
        resultat['details'] = {
            'mots_fr': compteur_fr,
            'mots_en': compteur_en,
            'total_mots': total,
            'pourcentage_fr': round(compteur_fr / total * 100, 1) if total > 0 else 0,
            'pourcentage_en': round(compteur_en / total * 100, 1) if total > 0 else 0
        }
        
        return resultat
    
    def est_francais(self, texte):
        """Retourne True si le texte est probablement en français"""
        return self.detecter(texte)['langue'] == 'fr'
    
    def est_anglais(self, texte):
        """Retourne True si le texte est probablement en anglais"""
        return self.detecter(texte)['langue'] == 'en'
    
    def est_arabe(self, texte):
        """Retourne True si le texte contient de l'arabe"""
        return bool(self.pattern_arabe.search(texte))
    
    def get_statistiques(self):
        """Retourne des stats sur le détecteur"""
        return {
            'mots_francais': len(self.mots_francais),
            'mots_anglais': len(self.mots_anglais),
            'total_mots': len(self.mots_francais) + len(self.mots_anglais)
        }


# ============================================================
# TEST RAPIDE
# ============================================================
if __name__ == "__main__":
    print("\n" + "="*70)
    print("🧪 TEST DU DÉTECTEUR DE LANGUE (VERSION AMÉLIORÉE)")
    print("="*70)
    
    detect = DetecteurLangue()
    
    # Afficher les statistiques
    stats = detect.get_statistiques()
    print(f"\n📊 Statistiques:")
    print(f"   Mots français: {stats['mots_francais']}")
    print(f"   Mots anglais: {stats['mots_anglais']}")
    print(f"   Total: {stats['total_mots']}")
    
    # Tester différentes phrases
    tests = [
        "Bonjour comment ça va aujourd'hui ?",
        "Hello how are you today ?",
        "Je veux une formation en Python",
        "I want a Python training course",
        "مرحبا كيف حالك",
        "Le budget est de 1500 euros",
        "The budget is 1500 euros",
        "Mélange de mots français and english words",
        "123456",  # Que des chiffres
        ""  # Texte vide
    ]
    
    print("\n🔍 RÉSULTATS DES TESTS:")
    print("-" * 70)
    
    for test in tests:
        resultat = detect.detecter_avec_details(test)
        print(f"\n📝 Texte: {test[:50]}{'...' if len(test) > 50 else ''}")
        print(f"   Langue: {resultat['langue']} (confiance: {resultat['confiance']})")
        
        if 'details' in resultat:
            if 'pourcentage_fr' in resultat['details']:
                print(f"   Détails: FR:{resultat['details']['pourcentage_fr']}% "
                      f"EN:{resultat['details']['pourcentage_en']}% "
                      f"({resultat['details']['mots_fr']}/{resultat['details']['mots_en']} mots)")
            else:
                print(f"   Détails: {resultat['details']}")
    
    print("\n" + "="*70)