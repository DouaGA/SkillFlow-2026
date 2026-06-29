"""
FICHIER: tests.py
ROLE: Tests simples pour l'analyseur
"""

import os
import sys
from analyseur import AnalyseurCertificat

def test_analyseur():
    """Test simple de l'analyseur"""
    print("="*60)
    print("🧪 TEST DE L'ANALYSEUR DE CERTIFICATS")
    print("="*60)
    
    # Créer l'analyseur
    analyseur = AnalyseurCertificat()
    
    # Vérifier que le dossier de test existe
    if not os.path.exists("certificats_test"):
        print("\n❌ Dossier 'certificats_test' non trouvé")
        return
    
    # Lister les fichiers de test
    fichiers = [f for f in os.listdir("certificats_test") 
                if f.lower().endswith(('.png', '.jpg', '.jpeg', '.pdf'))]
    
    if not fichiers:
        print("\n❌ Aucun fichier de test trouvé")
        return
    
    print(f"\n📁 {len(fichiers)} fichier(s) de test trouvé(s)")
    
    # Tester chaque fichier
    for fichier in fichiers:
        chemin = os.path.join("certificats_test", fichier)
        resultat = analyseur.analyser_pour_interface(chemin)
        
        print(f"\n📄 {fichier}:")
        if resultat['success']:
            print(f"   ✅ Succès - Confiance: {resultat['confiance']:.2f}")
            for champ, valeur in resultat['infos'].items():
                if valeur != 'Non détecté':
                    print(f"      • {champ}: {valeur}")
        else:
            print(f"   ❌ Erreur: {resultat.get('erreur', 'Inconnue')}")
    
    print("\n" + "="*60)
    print("✅ TESTS TERMINÉS")
    print("="*60)

if __name__ == "__main__":
    test_analyseur()