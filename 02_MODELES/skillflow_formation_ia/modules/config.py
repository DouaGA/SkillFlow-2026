import os
from pathlib import Path

# ==============================================================================
# CONFIGURATION GLOBALE
# ==============================================================================
DOSSIER_MODELE    = Path("models/checkpoint-5")
DOSSIER_PROCESSED = Path("data/01_processed")
DOSSIER_SORTIE    = Path("data/00_raw/formations_entreprise")
DOSSIER_SORTIE.mkdir(parents=True, exist_ok=True)

MODES = {
    "Cours Complet":     "cours",
    "Exercices":         "exercices",
    " Quiz":               "quiz",
    "Plan Détaillé":     "plan",
    " PDFs par Chapitre": "chapitres_pdf",
}

RESSOURCES = {
    "docs":          "https://www.google.com/search?q={s}+documentation",
    "tutoriel":      "https://www.google.com/search?q={s}+tutorial",
    "exercices":     "https://www.google.com/search?q={s}+exercises",
    "video":         "https://www.youtube.com/results?search_query={s}+tutorial",
    "livre":         "https://www.google.com/search?q={s}+book",
    "certification": "https://www.google.com/search?q={s}+certification",
}

ROLES = {
    "tuteur":     "Guide l'apprenant par questions sans donner la réponse.",
    "expert":     "Répond avec des détails techniques avancés.",
    "débutant":   "Explique simplement comme à un novice.",
    "stratège":   "Donne un plan d'action concret et stratégique.",
    "socratique": "Pose des questions ouvertes pour stimuler la réflexion.",
}

# ==============================================================================
# CONVERSION EMOJI → LUCIDE ICONS
# ==============================================================================
EMOJI_TO_LUCIDE = {
    "📚": "books", "📖": "book", "🏋️": "dumbbell", "❓": "help-circle", 
    "🗓️": "calendar", "💬": "message-circle", "⚡": "zap", "🧠": "brain",
    "🎓": "graduation-cap", "🎯": "target", "📝": "pen-tool", "🔊": "volume-2",
    "🎤": "microphone", "💡": "lightbulb", "🔗": "link", "📂": "folder",
    "✅": "check", "❌": "x", "⚠️": "alert-circle", "🔄": "rotate-cw",
    "🃏": "layers", "📊": "bar-chart-3", "➕": "plus", "🎭": "mask",
    "🔑": "key", "⏳": "hourglass", "👁️": "eye", "📥": "download",
    "🚀": "rocket", "⬡": "hexagon",
}

NEWS_API_KEY    = os.environ.get("NEWS_API_KEY", "")
WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "")
