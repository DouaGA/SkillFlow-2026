# verif_installation.py
import sys
import importlib

print("=" * 50)
print("VÉRIFICATION DE L'INSTALLATION")
print("=" * 50)

librairies = [
    "fastapi", "uvicorn", "pydantic",
    "sklearn", "pandas", "numpy",
    "nltk", "easyocr", "cv2", "requests"
]

toutes_ok = True

for lib in librairies:
    try:
        if lib == "sklearn":
            module = importlib.import_module("sklearn")
        elif lib == "cv2":
            module = importlib.import_module("cv2")
        else:
            module = importlib.import_module(lib)
        print(f"✅ {lib:15} version: {module.__version__}")
    except ImportError:
        print(f"❌ {lib:15} NON INSTALLÉ")
        toutes_ok = False
    except Exception as e:
        print(f"⚠️ {lib:15} erreur: {e}")

print("\n" + "=" * 50)
if toutes_ok:
    print("🎉 TOUT EST OK ! Vous pouvez commencer à coder !")
else:
    print("⚠️ Certaines librairies manquent. Réinstallez avec install.bat")
print("=" * 50)

# Télécharger les données NLTK
print("\nTéléchargement des données NLTK...")
import nltk
nltk.download('punkt')
nltk.download('stopwords')
print("✅ Données NLTK téléchargées")
print("✅ Données NLTK téléchargées")