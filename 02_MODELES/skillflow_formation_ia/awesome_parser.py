"""
awesome_parser.py — VERSION REPO UNIQUE
════════════════════════════════════════════════════════════════════════════
Utilise UNIQUEMENT le repo sindresorhus/awesome déjà cloné.
Pas besoin de cloner des dizaines de sous-repos !

Structure attendue :
  skillflow_formation_ia/
  ├── app.py
  ├── awesome_parser.py   ← ce fichier
  └── awesome/            ← le seul repo cloné
        └── readme.md     ← contient 568 liens vers tous les sujets

Pour cloner (une seule fois) :
  git clone --depth=1 https://github.com/sindresorhus/awesome.git
════════════════════════════════════════════════════════════════════════════
"""

from __future__ import annotations
import re
import sys
from pathlib import Path
from functools import lru_cache

# ─────────────────────────────────────────────────────────────────────────────
# 1. LOCALISER LE REPO AWESOME CLONÉ
# ─────────────────────────────────────────────────────────────────────────────

def _find_awesome_readme() -> Path | None:
    """Cherche le readme.md du repo sindresorhus/awesome."""
    # Chercher depuis le dossier du script, puis dossier courant
    bases = [
        Path(__file__).resolve().parent,   # même dossier que app.py
        Path(".").resolve(),               # dossier courant
        Path("..").resolve(),
    ]
    for base in bases:
        for candidate in ["awesome/readme.md", "awesome/README.md"]:
            p = base / candidate
            if p.exists():
                return p
    return None


# ─────────────────────────────────────────────────────────────────────────────
# 2. PARSER LE README PRINCIPAL
#    Format : - [Titre](https://github.com/...) - Description
# ─────────────────────────────────────────────────────────────────────────────

_LINK_RE = re.compile(
    r'[-\t]\s*\[([^\]]+)\]\((https://[^)]+)\)(?:\s*[-—–]\s*([^\n\[]+))?'
)
_SECTION_RE = re.compile(r'^##\s+(.+)', re.MULTILINE)


@lru_cache(maxsize=1)
def _parse_awesome_index() -> dict[str, list[dict]]:
    """
    Parse le readme.md principal et retourne :
    {
      "Python": [{"title": "awesome-python", "url": "https://...", "desc": "..."}, ...],
      "Machine Learning": [...],
      ...
    }
    """
    readme = _find_awesome_readme()
    if not readme:
        return {}

    text = readme.read_text(encoding="utf-8", errors="ignore")
    result: dict[str, list[dict]] = {}
    current_section = "General"

    for line in text.splitlines():
        # Détecter les sections ## 
        m_sec = _SECTION_RE.match(line)
        if m_sec:
            current_section = m_sec.group(1).strip()
            continue

        # Extraire les liens
        m = _LINK_RE.search(line)
        if m:
            title = m.group(1).strip()
            url   = m.group(2).strip()
            desc  = (m.group(3) or "").strip()

            # Garder seulement les liens GitHub valides (pas les ancres #)
            if not url.startswith("https://github.com"):
                continue
            # Ignorer les descriptions qui sont en fait d'autres liens
            if desc.startswith("[") or desc.startswith("http"):
                desc = ""

            result.setdefault(current_section, []).append({
                "title": title,
                "url":   url,
                "desc":  desc,
            })

    return result


# ─────────────────────────────────────────────────────────────────────────────
# 3. MAPPING UNIVERSEL — TOUS SUJETS → SECTION DU README
# ─────────────────────────────────────────────────────────────────────────────

# Mapping : mot-clé dans la question → section dans le readme sindresorhus/awesome
# + titre exact du lien à chercher
_TOPIC_MAP: dict[str, dict] = {
    # ── Langages de programmation ────────────────────────────────────────────
    "python":           {"section": "Programming Languages", "title_kw": "python"},
    "javascript":       {"section": "Programming Languages", "title_kw": "javascript"},
    "typescript":       {"section": "Programming Languages", "title_kw": "typescript"},
    "java":             {"section": "Programming Languages", "title_kw": "java"},
    "go":               {"section": "Programming Languages", "title_kw": "go"},
    "golang":           {"section": "Programming Languages", "title_kw": "go"},
    "rust":             {"section": "Programming Languages", "title_kw": "rust"},
    "php":              {"section": "Programming Languages", "title_kw": "php"},
    "ruby":             {"section": "Programming Languages", "title_kw": "ruby"},
    "swift":            {"section": "Programming Languages", "title_kw": "swift"},
    "kotlin":           {"section": "Programming Languages", "title_kw": "kotlin"},
    "scala":            {"section": "Programming Languages", "title_kw": "scala"},
    "r language":       {"section": "Programming Languages", "title_kw": "r "},
    "c++":              {"section": "Programming Languages", "title_kw": "c++"},

    # ── Front-End ────────────────────────────────────────────────────────────
    "react":            {"section": "Front-End Development", "title_kw": "react"},
    "vue":              {"section": "Front-End Development", "title_kw": "vue"},
    "angular":          {"section": "Front-End Development", "title_kw": "angular"},
    "css":              {"section": "Front-End Development", "title_kw": "css"},
    "html":             {"section": "Front-End Development", "title_kw": "html"},
    "webpack":          {"section": "Front-End Development", "title_kw": "webpack"},
    "svelte":           {"section": "Front-End Development", "title_kw": "svelte"},
    "tailwind":         {"section": "Front-End Development", "title_kw": "tailwind"},
    "nextjs":           {"section": "Front-End Development", "title_kw": "next"},
    "next.js":          {"section": "Front-End Development", "title_kw": "next"},

    # ── Back-End ─────────────────────────────────────────────────────────────
    "django":           {"section": "Back-End Development", "title_kw": "django"},
    "flask":            {"section": "Back-End Development", "title_kw": "flask"},
    "fastapi":          {"section": "Back-End Development", "title_kw": "fastapi"},
    "nodejs":           {"section": "Platforms",            "title_kw": "node.js"},
    "node":             {"section": "Platforms",            "title_kw": "node.js"},
    "graphql":          {"section": "Back-End Development", "title_kw": "graphql"},
    "rest api":         {"section": "Back-End Development", "title_kw": "rest"},
    "microservices":    {"section": "Back-End Development", "title_kw": "microservices"},
    "spring":           {"section": "Back-End Development", "title_kw": "spring"},

    # ── Bases de données ─────────────────────────────────────────────────────
    "sql":              {"section": "Databases",            "title_kw": "sql"},
    "postgresql":       {"section": "Databases",            "title_kw": "postgres"},
    "mysql":            {"section": "Databases",            "title_kw": "mysql"},
    "mongodb":          {"section": "Databases",            "title_kw": "mongodb"},
    "redis":            {"section": "Databases",            "title_kw": "redis"},
    "database":         {"section": "Databases",            "title_kw": ""},
    "nosql":            {"section": "Databases",            "title_kw": ""},
    "sqlite":           {"section": "Databases",            "title_kw": "sqlite"},
    "elasticsearch":    {"section": "Databases",            "title_kw": "elasticsearch"},

    # ── IA / Data Science ────────────────────────────────────────────────────
    "machine learning": {"section": "Computer Science",     "title_kw": "machine learning"},
    "deep learning":    {"section": "Computer Science",     "title_kw": "deep learning"},
    "neural":           {"section": "Computer Science",     "title_kw": "deep learning"},
    "ia":               {"section": "Computer Science",     "title_kw": "machine learning"},
    "ai":               {"section": "Computer Science",     "title_kw": "machine learning"},
    "data science":     {"section": "Big Data",             "title_kw": ""},
    "nlp":              {"section": "Computer Science",     "title_kw": "natural language"},
    "computer vision":  {"section": "Computer Science",     "title_kw": "computer vision"},
    "llm":              {"section": "Computer Science",     "title_kw": ""},

    # ── DevOps / Cloud ───────────────────────────────────────────────────────
    "docker":           {"section": "Back-End Development", "title_kw": "docker"},
    "kubernetes":       {"section": "Back-End Development", "title_kw": "kubernetes"},
    "devops":           {"section": "Back-End Development", "title_kw": ""},
    "aws":              {"section": "Platforms",            "title_kw": "amazon web services"},
    "cloud":            {"section": "Platforms",            "title_kw": "cloud"},
    "linux":            {"section": "Platforms",            "title_kw": "linux"},
    "bash":             {"section": "Development Environment", "title_kw": "bash"},
    "git":              {"section": "Development Environment", "title_kw": "git"},
    "github":           {"section": "Development Environment", "title_kw": "github"},
    "ci/cd":            {"section": "Back-End Development", "title_kw": ""},

    # ── Mobile ───────────────────────────────────────────────────────────────
    "android":          {"section": "Platforms",            "title_kw": "android"},
    "ios":              {"section": "Platforms",            "title_kw": "ios"},
    "flutter":          {"section": "Platforms",            "title_kw": "flutter"},
    "react native":     {"section": "Platforms",            "title_kw": "react native"},

    # ── Sécurité ─────────────────────────────────────────────────────────────
    "sécurité":         {"section": "Security",             "title_kw": ""},
    "securite":         {"section": "Security",             "title_kw": ""},
    "pentest":          {"section": "Security",             "title_kw": "hacking"},
    "cybersécurité":    {"section": "Security",             "title_kw": ""},
    "hacking":          {"section": "Security",             "title_kw": "hacking"},
    "cryptography":     {"section": "Security",             "title_kw": "cryptography"},

    # ── Maths & Sciences ─────────────────────────────────────────────────────
    "mathématiques":    {"section": "Theory",               "title_kw": "math"},
    "maths":            {"section": "Theory",               "title_kw": "math"},
    "math":             {"section": "Theory",               "title_kw": "math"},
    "algorithmes":      {"section": "Theory",               "title_kw": "algorithm"},
    "algorithms":       {"section": "Theory",               "title_kw": "algorithm"},
    "statistiques":     {"section": "Big Data",             "title_kw": ""},

    # ── Business & Carrière ──────────────────────────────────────────────────
    "interview":        {"section": "Work",                 "title_kw": "interview"},
    "entretien":        {"section": "Work",                 "title_kw": "interview"},
    "remote":           {"section": "Work",                 "title_kw": "remote"},
    "freelance":        {"section": "Work",                 "title_kw": ""},

    # ── Tests ────────────────────────────────────────────────────────────────
    "testing":          {"section": "Testing",              "title_kw": ""},
    "test unitaire":    {"section": "Testing",              "title_kw": ""},

    # ── Éditeurs / Outils ────────────────────────────────────────────────────
    "vscode":           {"section": "Editors",              "title_kw": "vscode"},
    "vim":              {"section": "Editors",              "title_kw": "vim"},
    "neovim":           {"section": "Editors",              "title_kw": "neovim"},

    # ── Design ───────────────────────────────────────────────────────────────
    "design":           {"section": "Front-End Development", "title_kw": "design"},
    "ux":               {"section": "Front-End Development", "title_kw": ""},
    "figma":            {"section": "Front-End Development", "title_kw": ""},
}

# Mots qui demandent une réponse courte
_SHORT_KEYWORDS = {
    "en bref", "résumé", "résume", "courte", "court", "vite",
    "rapidement", "brièvement", "bref", "tldr", "tl;dr",
    "en 1 phrase", "en 2 phrases", "en quelques mots", "short",
}


# ─────────────────────────────────────────────────────────────────────────────
# 4. RECHERCHE DE RESSOURCES
# ─────────────────────────────────────────────────────────────────────────────

def _detect_topic(sujet: str) -> dict | None:
    """Retourne le mapping pour le sujet donné."""
    s = sujet.lower()
    # Chercher par longueur décroissante (plus spécifique d'abord)
    for kw in sorted(_TOPIC_MAP.keys(), key=len, reverse=True):
        if kw in s:
            return {"keyword": kw, **_TOPIC_MAP[kw]}
    return None


def get_resources_for(sujet: str) -> dict[str, list[dict]]:
    """
    Retourne les ressources depuis le repo awesome cloné.
    Format : { "Section": [{title, url, desc}, ...] }
    """
    index = _parse_awesome_index()
    if not index:
        return {}

    topic = _detect_topic(sujet)
    if not topic:
        # Recherche générale par mots-clés dans tous les titres
        return _search_all(sujet, index)

    section  = topic.get("section", "")
    title_kw = topic.get("title_kw", "").lower()

    results: dict[str, list[dict]] = {}

    # 1. Chercher dans la section ciblée
    if section in index:
        items = index[section]
        if title_kw:
            matching = [i for i in items if title_kw in i["title"].lower()]
        else:
            # Prendre tous les items de la section (max 8)
            matching = items[:8]

        if matching:
            results[section] = matching[:8]

    # 2. Si pas assez de résultats, chercher dans toutes les sections
    if not results or sum(len(v) for v in results.values()) < 3:
        extra = _search_all(sujet, index, exclude_section=section)
        results.update(extra)

    return results


def _search_all(
    sujet: str,
    index: dict[str, list[dict]],
    exclude_section: str = "",
    max_results: int = 6,
) -> dict[str, list[dict]]:
    """Recherche par mots-clés dans tous les titres et descriptions."""
    words = [w for w in re.split(r'\W+', sujet.lower()) if len(w) > 2]
    found: dict[str, list[dict]] = {}
    count = 0

    for section, items in index.items():
        if section == exclude_section:
            continue
        matches = []
        for item in items:
            text = (item["title"] + " " + item["desc"]).lower()
            if any(w in text for w in words):
                matches.append(item)
        if matches:
            found[section] = matches[:4]
            count += len(matches)
        if count >= max_results:
            break

    return found


def awesome_disponible() -> bool:
    """True si le repo awesome est cloné et lisible."""
    return _find_awesome_readme() is not None


# ─────────────────────────────────────────────────────────────────────────────
# 5. FORMATAGE DE LA RÉPONSE ENRICHIE
# ─────────────────────────────────────────────────────────────────────────────

def demande_reponse_courte(question: str) -> bool:
    q = question.lower()
    return any(kw in q for kw in _SHORT_KEYWORDS)


def _format_resources(sections: dict[str, list[dict]], max_total: int = 12) -> str:
    """Formate les ressources en bloc texte lisible."""
    if not sections:
        return ""

    lines = [
        "",
        "─── 📚 RESSOURCES (source : sindresorhus/awesome) ──────────────────",
    ]
    count = 0
    for section, items in sections.items():
        if count >= max_total:
            break
        lines.append(f"\n  📂 {section}")
        for item in items:
            if count >= max_total:
                break
            lines.append(f"    • {item['title']}")
            if item["desc"]:
                lines.append(f"      └─ {item['desc'][:90]}")
            lines.append(f"      🔗 {item['url']}")
            count += 1
    lines.append("")
    return "\n".join(lines)


def construire_reponse(question: str, reponse_modele: str, sujet: str = "") -> str:
    """
    Enrichit la réponse du modèle avec les ressources awesome.
    - Mode COURT  : réponse tronquée (si "en bref", "résume"...)
    - Mode COMPLET: réponse + ressources awesome bien formatées
    """
    if not sujet:
        sujet = question

    rep = reponse_modele.strip()

    # Mode court → pas de ressources
    if demande_reponse_courte(question):
        return rep[:450].rsplit(".", 1)[0] + "." if len(rep) > 450 else rep

    # Mode complet → ajouter les ressources
    sections      = get_resources_for(sujet)
    ressources_blk = _format_resources(sections)

    parts = [rep]
    if ressources_blk:
        parts.append(ressources_blk)
    else:
        parts.append(
            "\n💡 Conseil : Clonez https://github.com/sindresorhus/awesome.git "
            "dans votre dossier projet pour obtenir des ressources fiables."
        )

    return "\n\n".join(parts)


# ─────────────────────────────────────────────────────────────────────────────
# 6. TEST EN LIGNE DE COMMANDE
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("  awesome_parser — TEST")
    print("=" * 60)
    readme = _find_awesome_readme()
    print(f"\n  README trouvé : {readme}")
    print(f"  Disponible    : {awesome_disponible()}")

    if awesome_disponible():
        index = _parse_awesome_index()
        total = sum(len(v) for v in index.values())
        print(f"  Sections      : {len(index)}")
        print(f"  Total liens   : {total}")
        print()

        tests = [
            "python",
            "machine learning",
            "docker",
            "react",
            "sécurité",
            "mathématiques",
            "interview technique",
            "base de données sql",
        ]

        for q in tests:
            sections = get_resources_for(q)
            total_r = sum(len(v) for v in sections.values())
            print(f"  [{q:<25}] → {total_r} ressources")
            for sec, items in list(sections.items())[:1]:
                for item in items[:2]:
                    print(f"    • {item['title']}")
                    print(f"      {item['url']}")
            print()
    else:
        print("\n  ❌ Repo awesome non trouvé !")
        print("  → Clonez-le avec :")
        print("    git clone --depth=1 https://github.com/sindresorhus/awesome.git")