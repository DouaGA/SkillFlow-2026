import random
import re
import time
from datetime import datetime
from difflib import SequenceMatcher
import requests
from modules.config import EMOJI_TO_LUCIDE, NEWS_API_KEY, WEATHER_API_KEY

def emoji_to_lucide_html(text):
    """Convertit les emojis en icônes Lucide HTML"""
    for emoji, icon in EMOJI_TO_LUCIDE.items():
        text = text.replace(emoji, f"")
    return text

def get_news_fr():
    if not NEWS_API_KEY:
        return ["⚠️ Clé NewsAPI non configurée"]
    try:
        d = requests.get(f"https://newsapi.org/v2/top-headlines?country=fr&pageSize=3&apiKey={NEWS_API_KEY}", timeout=5).json()
        if d.get('status') == 'ok':
            return [f"📰 {a['title']}" for a in d['articles'][:3]]
    except: pass
    return ["❌ Actualités indisponibles"]

def get_meteo(ville="Paris"):
    if not WEATHER_API_KEY:
        return "⚠️ Clé OpenWeatherMap non configurée"
    try:
        d = requests.get(f"http://api.openweathermap.org/data/2.5/weather?q={ville}&appid={WEATHER_API_KEY}&lang=fr&units=metric", timeout=5).json()
        if d.get('cod') == 200:
            return f"{round(d['main']['temp'])}°C, {d['weather'][0]['description']} à {ville}"
    except: pass
    return f"❌ Météo indisponible pour {ville}"

def get_fait():
    try:
        import randfacts
        return randfacts.getFact()
    except:
        return random.choice([
            "Python a été créé en 1991 par Guido van Rossum.",
            "Le premier ordinateur pesait 27 tonnes.",
            "90% des données mondiales ont été créées ces 2 dernières années.",
            "Le bug vient d'un vrai insecte trouvé en 1947.",
        ])

def similarity(a, b):
    """Calcule la similarité entre deux chaînes 0-1"""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def trouver_domaine_proche(texte, threshold=0.6):
    """Trouve le domaine le plus proche par fuzzy matching"""
    t_norm = texte.lower().strip()
    
    # Aliases et variations (On pourrait les mettre dans config ou data aussi)
    variations_domaines = {
        "django": ["django", "djanggo", "diango", "jango"],
        "python": ["python", "pithon", "pitôn", "python3"],
        "machine learning": ["machine learning", "machine léarning", "machinal", "ml", "machine l"],
        "deep learning": ["deep learning", "deep leurning", "deep l", "deeplearning"],
        "devops": ["devops", "dévops", "dev ops", "devop"],
        "cloud": ["cloud", "cloude", "clou", "aws", "azure", "gcp"],
        "project management": ["project management", "projet management", "management", "agile", "scrum"],
        "marketing": ["marketing", "marke", "mark", "digital", "seo", "publicité"],
        "microsoft excel": ["excel", "excelle", "excel", "microsoft", "xlsm"],
        "comptabilité": ["comptabilité", "compta", "comptable", "finance", "bilan"],
        "ressources humaines": ["ressources humaines", "rh", "human resources", "hr", "recruitement", "recrutement"],
        "anglais": ["anglais", "english", "langue", "toeic", "toefl"],
        "ux/ui design": ["design", "ui", "ux", "figma", "design ui", "uxui"],
        "mathématiques": ["mathématiques", "math", "maths", "mathéma"],
        "finance": ["finance", "financier", "bourse", "portefeuille", "investissem"],
    }
    
    # Chercher la meilleure correspondance
    best_domaine = None
    best_score = threshold
    
    for domaine, variations in variations_domaines.items():
        for var in variations:
            score = similarity(t_norm, var)
            if score > best_score:
                best_score = score
                best_domaine = domaine
    
    return best_domaine, best_score

def extraire_question_sur_domaine(texte, domaine):
    """Extrait la question relative au domaine"""
    t_lower = texte.lower()
    declencheurs = ["sur", "c'est quoi", "c'est", "explique", "comment", "pourquoi", "apprendre", "formation", "cours"]
    
    for decl in declencheurs:
        if decl in t_lower:
            idx = t_lower.find(decl)
            reste = texte[idx + len(decl):].strip()
            if reste:
                return reste
    return texte

def repair_and_parse_json(text):
    """
    Répare et parse un JSON potentiellement malformé venant de n8n.
    Gère les escape sequences mal formées comme \\n\\ → \\n
    
    Args:
        text: Texte brut à parser
        
    Returns:
        dict: Données parsées si succès, sinon None
    """
    import json
    
    if not text:
        return None
    
    try:
        # 1. Essai direct d'abord
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    try:
        # 2. Réparer les escape sequences malformées: \n\ → \n
        repaired = re.sub(r'\\n\\s+', '\\n', text)
        return json.loads(repaired)
    except json.JSONDecodeError:
        pass
    
    try:
        # 3. Chercher un objet JSON dans le texte
        json_match = re.search(r'\{[\s\S]*\}', text)
        if json_match:
            json_str = json_match.group()
            repaired = re.sub(r'\\n\\s+', '\\n', json_str)
            return json.loads(repaired)
    except json.JSONDecodeError:
        pass
    
    try:
        # 4. Essayer de nettoyer les caractères de contrôle et espaces problématiques
        # Remplacer les combinaisons \n\ (backslash-n backslash-espace) par \n
        cleaned = text.replace('\n\\ ', '\\n')
        cleaned = cleaned.replace('\\n\\ ', '\\n')
        cleaned = re.sub(r'\\n[\s\\]+', '\\n', cleaned)
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass
    
    return None
def parse_ai_formation_to_json(text, sujet_initial="Formation"):
    """
    Transforme une réponse texte structurée de l'IA ([TITRE], [CONTENU], etc.)
    en un dictionnaire compatible avec le format JSON de SkillFlow.
    """
    data = {
        "titre": sujet_initial,
        "sujet": sujet_initial,
        "description": "",
        "objectifs": [],
        "chapitres": [],
        "quiz_global": [],
        "ressources": [],
        "metadata": {
            "version": "2.0",
            "generateur": "SkillFlow AI Checkpoint-5",
            "date_creation": datetime.now().isoformat()
        }
    }
    
    # Extraction simple par blocs [SECTION]
    sections = re.split(r'\[([A-ZÀ-Ÿ\s_]+)\]', text)
    
    current_key = None
    for i, part in enumerate(sections):
        if i == 0: continue
        
        if i % 2 == 1: # C'est une clé [NOM]
            current_key = part.strip().upper()
        else: # C'est le contenu
            content = part.strip()
            if not content: continue
            
            if current_key == "TITRE":
                data["titre"] = content
                data["sujet"] = content
            elif current_key == "DESCRIPTION":
                data["description"] = content
            elif current_key == "OBJECTIFS":
                data["objectifs"] = [line.strip("- ").strip() for line in content.split("\n") if line.strip()]
            elif current_key == "CONTENU":
                # On crée un chapitre unique pour le contenu généré
                data["chapitres"].append({
                    "numero": 1,
                    "titre": "Contenu Théorique",
                    "sections": [{"titre": "Cours", "contenu": content}]
                })
            elif current_key == "EXERCICE":
                if data["chapitres"]:
                    data["chapitres"][0]["exercice"] = {"enonce": content}
                else:
                    data["chapitres"].append({"numero": 1, "titre": "Exercice", "exercice": {"enonce": content}})
            elif current_key == "ERREURS À ÉVITER" or current_key == "ERREURS":
                data["erreurs_frequentes"] = content
            elif current_key == "RESSOURCES":
                data["ressources"] = [{"nom": line.strip("- ").strip(), "url": "#"} for line in content.split("\n") if line.strip()]

    return data
