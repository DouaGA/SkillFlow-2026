"""
awesome_parser.py  ─  VERSION FINALE COMPLÈTE
════════════════════════════════════════════════════════════════════════════
Lit les repos sindresorhus/awesome* DÉJÀ CLONÉS localement.
Supporte tous les formats Markdown : -, *, 1. 2. 3.

Placer ce fichier dans : skillflow_formation_ia/awesome_parser.py
(même dossier que app.py)

Repos à cloner dans skillflow_formation_ia/ :
  git clone --depth=1 https://github.com/sindresorhus/awesome.git
  git clone --depth=1 https://github.com/wsvincent/awesome-django.git
  git clone --depth=1 https://github.com/vinta/awesome-python.git
  git clone --depth=1 https://github.com/josephmisiti/awesome-machine-learning.git
  git clone --depth=1 https://github.com/enaqx/awesome-react.git
  git clone --depth=1 https://github.com/veggiemonk/awesome-docker.git
  git clone --depth=1 https://github.com/sindresorhus/awesome-nodejs.git
  git clone --depth=1 https://github.com/ChristosChristofidis/awesome-deep-learning.git
  git clone --depth=1 https://github.com/sorrycc/awesome-javascript.git
  git clone --depth=1 https://github.com/akullpp/awesome-java.git
  git clone --depth=1 https://github.com/avelino/awesome-go.git
  git clone --depth=1 https://github.com/awesome-css-group/awesome-css.git
  git clone --depth=1 https://github.com/donnemartin/awesome-aws.git
════════════════════════════════════════════════════════════════════════════
"""

from __future__ import annotations
import re
import os
from pathlib import Path
from functools import lru_cache

# ─────────────────────────────────────────────────────────────────────────────
# 1.  CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────

# Dossiers de base où chercher les repos clonés (ordre de priorité)
_BASE_CANDIDATES: list[Path] = [
    Path("."),                          # dossier courant (là où streamlit run app.py est lancé)
    Path(".."),
    Path(r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia"),
    Path(r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES"),
    Path("/home/claude"),               # sandbox
]

# Mapping sujet → (dossier_repo, fichier_readme)
_REPO_MAP: dict[str, tuple[str, str]] = {
    # Langages
    "python":             ("awesome-python",           "README.md"),
    "django":             ("awesome-django",           "README.md"),
    "flask":              ("awesome-python",           "README.md"),
    "fastapi":            ("awesome-python",           "README.md"),
    "javascript":         ("awesome-javascript",       "README.md"),
    "js":                 ("awesome-javascript",       "README.md"),
    "nodejs":             ("awesome-nodejs",           "README.md"),
    "node":               ("awesome-nodejs",           "README.md"),
    "typescript":         ("awesome-javascript",       "README.md"),
    "react":              ("awesome-react",            "README.md"),
    "java":               ("awesome-java",             "README.md"),
    "go":                 ("awesome-go",               "README.md"),
    "golang":             ("awesome-go",               "README.md"),
    "css":                ("awesome-css",              "README.md"),
    # IA / Data
    "machine learning":   ("awesome-machine-learning", "README.md"),
    "ml":                 ("awesome-machine-learning", "README.md"),
    "deep learning":      ("awesome-deep-learning",    "README.md"),
    "neural":             ("awesome-deep-learning",    "README.md"),
    "ia":                 ("awesome-machine-learning", "README.md"),
    "ai":                 ("awesome-machine-learning", "README.md"),
    # DevOps / Cloud
    "docker":             ("awesome-docker",           "README.md"),
    "devops":             ("awesome-docker",           "README.md"),
    "kubernetes":         ("awesome-docker",           "README.md"),
    "aws":                ("awesome-aws",              "README.md"),
    "cloud":              ("awesome-aws",              "README.md"),
    # Fallback
    "default":            ("awesome",                  "readme.md"),
}

# Mots déclenchant une réponse COURTE
_SHORT_KEYWORDS = [
    "en bref", "résumé", "résume", "courte", "court", "vite",
    "rapidement", "brièvement", "bref", "juste", "tldr", "tl;dr",
    "en 1 phrase", "en 2 phrases", "en quelques mots", "sumup", "short",
]


# ─────────────────────────────────────────────────────────────────────────────
# 2.  PARSEUR MARKDOWN UNIVERSEL
#     Supporte : - [...](url), * [...](url), 1. [...](url)
# ─────────────────────────────────────────────────────────────────────────────

# Regex universelle : accepte -, *, ou chiffre+point comme préfixe de liste
_LINK_RE = re.compile(
    r'^\s*(?:[-*]|\d+\.)\s+\[([^\]]+)\]\(([^)]+)\)(?:\s*[-—–:]\s*(.+))?',
    re.MULTILINE
)
_HEAD_RE = re.compile(r'^#{1,4}\s+(.+)')
_BADGE_RE = re.compile(r'\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)')   # nettoie les badges


def _find_base() -> Path | None:
    """Retourne le premier dossier contenant au moins un repo awesome."""
    for base in _BASE_CANDIDATES:
        b = base.resolve()
        if (b / "awesome").exists() or (b / "awesome-python").exists() or (b / "awesome-django").exists():
            return b
    return None


@lru_cache(maxsize=30)
def _parse_readme(repo_dir: str, readme_file: str) -> dict[str, list[dict[str, str]]]:
    """
    Parse un README awesome (tous formats Markdown).
    Retourne { "Section": [{title, url, desc}, ...] }
    Résultat mis en cache (lru_cache).
    """
    base = _find_base()
    if base is None:
        return {}

    # Chercher le fichier (insensible à la casse)
    path = base / repo_dir / readme_file
    if not path.exists():
        for alt in ["README.md", "readme.md", "Readme.md"]:
            p = base / repo_dir / alt
            if p.exists():
                path = p
                break
    if not path.exists():
        return {}

    text = path.read_text(encoding="utf-8", errors="ignore")
    result: dict[str, list[dict]] = {}
    current = "Général"

    for line in text.splitlines():
        line_clean = line.rstrip()

        # ── Titre de section ────────────────────────────────────────────
        m_head = _HEAD_RE.match(line_clean)
        if m_head:
            # Supprimer les badges et liens markdown dans le titre
            title_raw = _BADGE_RE.sub("", m_head.group(1))
            title_raw = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', title_raw)
            current = title_raw.strip()
            continue

        # ── Lien (format -, *, 1. 2. ...) ───────────────────────────────
        m_link = _LINK_RE.match(line_clean)
        if m_link:
            title = m_link.group(1).strip()
            url   = m_link.group(2).strip()
            desc  = (m_link.group(3) or "").strip()
            # Nettoyer la description (supprimer badges résiduels)
            desc = _BADGE_RE.sub("", desc).strip()
            # Ignorer les liens d'ancre internes (#...) et vides
            if url.startswith("#") or not url.startswith("http"):
                continue
            # Ignorer les entrées sans titre réel
            if len(title) < 2:
                continue
            result.setdefault(current, []).append({
                "title": title,
                "url":   url,
                "desc":  desc,
            })

    return result


# ─────────────────────────────────────────────────────────────────────────────
# 3.  RECHERCHE PAR SUJET
# ─────────────────────────────────────────────────────────────────────────────

def _detect_repo(sujet: str) -> tuple[str, str]:
    """Retourne (repo_dir, readme_file) pour le sujet donné."""
    sl = sujet.lower()
    for key, repo in _REPO_MAP.items():
        if key in sl:
            return repo
    return _REPO_MAP["default"]


def _search_sections(
    catalog: dict[str, list[dict]],
    keywords: list[str],
    max_items: int = 8,
    max_sections: int = 6,
) -> dict[str, list[dict]]:
    """
    Retourne les sections dont le titre OU les items correspondent aux mots-clés.
    Priorité : titre de section > description des items.
    """
    found: dict[str, list[dict]] = {}

    # 1. Sections dont le titre correspond
    for section, items in catalog.items():
        if not items:
            continue
        sec_low = section.lower()
        if any(kw in sec_low for kw in keywords):
            found[section] = [i for i in items if i["url"].startswith("http")][:max_items]
        if len(found) >= max_sections:
            break

    # 2. Si pas assez trouvé, chercher dans les descriptions
    if len(found) < 2:
        for section, items in catalog.items():
            if section in found:
                continue
            matches = [
                i for i in items
                if i["url"].startswith("http") and
                any(kw in (i["title"] + i["desc"]).lower() for kw in keywords)
            ]
            if matches:
                found[section] = matches[:max_items]
            if len(found) >= max_sections:
                break

    # 3. Fallback : premières sections non vides (hors table des matières)
    if not found:
        skip = {"général", "general", "contents", "table of contents",
                "contributing", "license", "table des matières"}
        for section, items in catalog.items():
            valid = [i for i in items if i["url"].startswith("http")]
            if valid and section.lower() not in skip:
                found[section] = valid[:max_items]
            if len(found) >= 3:
                break

    return found


def get_resources_for(sujet: str) -> dict[str, list[dict]]:
    """
    Point d'entrée public.
    Retourne { "Section": [{title, url, desc}, ...] }
    Retourne {} si les repos ne sont pas clonés.
    """
    repo_dir, readme_file = _detect_repo(sujet)
    catalog = _parse_readme(repo_dir, readme_file)
    if not catalog:
        return {}

    keywords = [w for w in re.split(r'\W+', sujet.lower()) if len(w) > 2]
    return _search_sections(catalog, keywords)


def awesome_disponible() -> bool:
    """True si au moins un repo awesome est présent localement."""
    return _find_base() is not None


# ─────────────────────────────────────────────────────────────────────────────
# 4.  FORMATEUR DE RÉPONSE ENRICHIE
# ─────────────────────────────────────────────────────────────────────────────

def demande_reponse_courte(question: str) -> bool:
    q = question.lower()
    return any(kw in q for kw in _SHORT_KEYWORDS)


def _format_resources_block(sections: dict[str, list[dict]], max_total: int = 15) -> str:
    """Formate les ressources awesome en bloc texte structuré."""
    if not sections:
        return ""

    lines = [
        "",
        "─── 📚 RESSOURCES FIABLES (source : awesome lists communautaires) ───",
    ]
    count = 0
    for section, items in sections.items():
        if count >= max_total:
            break
        lines.append(f"\n  📂 {section}")
        for item in items:
            if count >= max_total:
                break
            desc_part = f"\n      └─ {item['desc'][:90]}" if item["desc"] else ""
            lines.append(f"    • {item['title']}")
            if desc_part:
                lines.append(f"      └─ {item['desc'][:90]}")
            lines.append(f"      🔗 {item['url']}")
            count += 1

    lines.append("")
    return "\n".join(lines)


def construire_reponse(question: str, reponse_modele: str, sujet: str = "") -> str:
    """
    Enrichit la réponse brute du modèle local :
      - Mode COURT  : réponse du modèle tronquée à 3-5 phrases
      - Mode COMPLET: réponse modèle + ressources awesome bien structurées

    Args:
        question       : question posée par l'utilisateur
        reponse_modele : réponse brute générée par le modèle local
        sujet          : sujet détecté (optionnel)

    Returns:
        str : réponse finale enrichie et bien formatée
    """
    if not sujet:
        sujet = question

    rep = reponse_modele.strip()

    # ── Mode COURT ──────────────────────────────────────────────────────────
    if demande_reponse_courte(question):
        if len(rep) > 450:
            rep = rep[:450].rsplit(".", 1)[0] + "."
        return rep

    # ── Mode COMPLET ────────────────────────────────────────────────────────
    sections       = get_resources_for(sujet)
    ressources_blk = _format_resources_block(sections)

    parts: list[str] = []

    # 1. Réponse du modèle
    if rep:
        parts.append(rep)

    # 2. Ressources awesome
    if ressources_blk:
        parts.append(ressources_blk)
    else:
        # Pas de repo cloné → conseil générique
        parts.append(
            "\n💡 Astuce : Pour aller plus loin, consultez les awesome-lists sur "
            "https://github.com/sindresorhus/awesome — des ressources curatées "
            "par la communauté sur chaque technologie."
        )

    return "\n\n".join(parts)


# ─────────────────────────────────────────────────────────────────────────────
# 5.  NOUVELLE FONCTION repondre_ia_locale — À COLLER DANS app.py
#     (remplace l'ancienne entièrement)
# ─────────────────────────────────────────────────────────────────────────────

"""
COPIEZ CE BLOC DANS app.py pour remplacer l'ancienne repondre_ia_locale() :
─────────────────────────────────────────────────────────────────────────────

import awesome_parser   # en haut du fichier, avec les autres imports

def repondre_ia_locale(tokenizer, modele, question: str, contexte: str = "") -> str:
    \"\"\"
    Génère une réponse complète (25-35 lignes) enrichie par les awesome-lists.
    Réponse courte seulement si l'utilisateur le demande explicitement.
    \"\"\"
    short_mode = awesome_parser.demande_reponse_courte(question)

    if short_mode:
        instruction = (
            "Réponds en 2-3 phrases maximum, de façon directe et concise en français."
        )
        max_new_tokens = 120
    else:
        instruction = (
            "Réponds de façon COMPLÈTE et TRÈS DÉTAILLÉE en français. "
            "Structure ta réponse avec : définition claire, explication approfondie, "
            "exemples de code commentés si pertinent, cas d'usage réels, "
            "bonnes pratiques, erreurs fréquentes à éviter. "
            "Minimum 20 lignes bien structurées avec des séparateurs visuels."
        )
        max_new_tokens = 700

    prompt = (
        f"Tu es SkillFlow, un expert pédagogique senior en développement logiciel "
        f"et formation professionnelle.\\n"
        f"{instruction}\\n\\n"
        f"{contexte}"
        f"Question : {question}\\n\\n"
        f"Réponse :"
    )

    try:
        inputs = tokenizer(
            prompt, return_tensors="pt", truncation=True, max_length=512
        )
        with torch.no_grad():
            outputs = modele.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                repetition_penalty=1.15,
                pad_token_id=tokenizer.pad_token_id,
                eos_token_id=tokenizer.eos_token_id,
            )
        full = tokenizer.decode(outputs[0], skip_special_tokens=True)
        if "Réponse :" in full:
            rep = full.split("Réponse :")[-1].strip()
        else:
            rep = full[len(prompt):].strip()
        # Nettoyage : tronquer si trop long ou mal terminé
        if len(rep) > 1200:
            rep = rep[:1200].rsplit(".", 1)[0] + "."
        if not rep:
            rep = "Je n'ai pas pu générer une réponse. Reformulez votre question."
    except Exception as e:
        rep = f"Erreur modèle local : {e}"

    # Enrichir avec les ressources awesome
    return awesome_parser.construire_reponse(question, rep, sujet=question)

─────────────────────────────────────────────────────────────────────────────
"""


# ─────────────────────────────────────────────────────────────────────────────
# 6.  TEST EN LIGNE DE COMMANDE  →  python awesome_parser.py
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 65)
    print("  awesome_parser — TEST")
    print("=" * 65)
    print(f"\n  ✅ Repos disponibles : {awesome_disponible()}")
    print(f"  📁 Dossier base      : {_find_base()}\n")

    tests = [
        ("python",          "Qu'est-ce qu'un décorateur Python ?"),
        ("django",          "Comment créer un modèle Django ?"),
        ("machine learning","Qu'est-ce que le Random Forest ?"),
        ("deep learning",   "Explique les réseaux de neurones"),
        ("react",           "Comment fonctionne useEffect ?"),
        ("docker",          "Comment créer un Dockerfile ?"),
        ("javascript",      "Différence var let const ?"),
    ]

    for sujet, question in tests:
        print(f"─── {sujet.upper()} ──────────────────────────────────")
        print(f"  Q: {question}")
        sections = get_resources_for(sujet)
        total    = sum(len(v) for v in sections.values())
        print(f"  → {len(sections)} sections, {total} ressources trouvées")
        for sec, items in list(sections.items())[:2]:
            print(f"     📂 {sec}")
            for item in items[:3]:
                print(f"        • {item['title']}")
                print(f"          {item['url']}")
                if item["desc"]:
                    print(f"          └─ {item['desc'][:70]}")
        print()