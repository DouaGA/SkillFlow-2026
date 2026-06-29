# test_ollama_corrige.py
import subprocess
import os
import time

# VOTRE chemin spécifique
CHEMIN_OLLAMA = r"C:\Users\ASUS1\AppData\Local\Programs\Ollama\ollama.exe"

def run_ollama(prompt, timeout=60):
    """Exécute ollama avec timeout plus long"""
    try:
        # Construction de la commande
        cmd = f'"{CHEMIN_OLLAMA}" run phi3:mini "{prompt}"'
        print(f"🔍 Commande: {cmd[:50]}...")  # Affiche début seulement
        
        print("⏳ Génération en cours (peut prendre 30-60 secondes)...")
        start = time.time()
        
        resultat = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            timeout=timeout
        )
        
        end = time.time()
        print(f"✅ Réponse reçue en {end-start:.1f} secondes")
        
        if resultat.returncode == 0:
            # Décodage
            for encodage in ['utf-8', 'latin-1', 'cp1252']:
                try:
                    return resultat.stdout.decode(encodage).strip()
                except:
                    continue
            return resultat.stdout.decode('utf-8', errors='ignore').strip()
        else:
            return f"❌ Erreur: {resultat.stderr}"
            
    except subprocess.TimeoutExpired:
        return f"❌ Timeout après {timeout} secondes (trop long)"
    except Exception as e:
        return f"❌ Exception: {str(e)}"

def get_ollama_version():
    """Récupère la version d'Ollama (sans 'run')"""
    try:
        cmd = f'"{CHEMIN_OLLAMA}" --version'
        resultat = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        if resultat.returncode == 0:
            return resultat.stdout.strip()
        else:
            return f"Erreur: {resultat.stderr}"
    except Exception as e:
        return f"Erreur: {str(e)}"

print("🧪 TEST D'OLLAMA AVEC PHI-3")
print("=" * 70)
print(f"📁 Chemin Ollama: {CHEMIN_OLLAMA}")
print("=" * 70)

# Test 1: Vérifier que le fichier existe
if not os.path.exists(CHEMIN_OLLAMA):
    print(f"❌ ERREUR: Ollama n'est pas trouvé à ce chemin!")
else:
    print("✅ Ollama trouvé!")
    
    # Test 2: Version (corrigé)
    print("\n📝 VERSION OLLAMA:")
    print("-" * 40)
    version = get_ollama_version()
    print(version)
    
    # Test 3: Vérifier que le modèle phi3 existe
    print("\n🔍 VÉRIFICATION DU MODÈLE...")
    cmd_list = f'"{CHEMIN_OLLAMA}" list'
    resultat = subprocess.run(cmd_list, shell=True, capture_output=True, text=True)
    if "phi3" in resultat.stdout:
        print("✅ Modèle phi3:mini trouvé!")
    else:
        print("❌ Modèle phi3:mini non trouvé. Téléchargez-le avec:")
        print(f'   "{CHEMIN_OLLAMA}" pull phi3:mini')
    
    # Test 4: Question simple (avec timeout long)
    print("\n📝 QUESTION 1: Qu'est-ce que Python?")
    print("-" * 40)
    print("⏳ Cela peut prendre 30-60 secondes...")
    reponse = run_ollama("Explique ce qu'est Python en 2 phrases", timeout=120)
    print(reponse)
    
    # Test 5: Plan de cours
    print("\n📝 QUESTION 2: Plan de cours Python")
    print("-" * 40)
    print("⏳ Génération du plan...")
    reponse = run_ollama("Crée un plan de cours pour apprendre Python en 3 modules", timeout=120)
    print(reponse)

print("\n" + "=" * 70)
input("✅ Appuyez sur Entrée pour quitter...")