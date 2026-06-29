#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════╗
║  SKILLFLOW — ÉTAPE 2 : CONVERSION EN FORMAT FINE-TUNING             ║
║                                                                      ║
║  Transforme le corpus JSON en paires prompt → completion             ║
║  prêtes pour entraîner un modèle de langage (HuggingFace Trainer).   ║
║                                                                      ║
║  Stratégies de création de paires :                                  ║
║   1. Formation complète : prompt global → texte entier               ║
║   2. Par chapitre : prompt chapitre → contenu chapitre               ║
║   3. Exercices : prompt exercice → solution                          ║
║   4. Quiz : question → réponse                                       ║
║   5. Variations de prompt : reformulations du même contenu           ║
║                                                                      ║
║  Usage :                                                             ║
║    python 02_corpus_vers_jsonl.py                                    ║
║    python 02_corpus_vers_jsonl.py --input data/00_raw/corpus/        ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import json
import random
import argparse
import logging
import re
from pathlib import Path
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("corpus-to-jsonl")

random.seed(42)  # Reproductibilité


# ══════════════════════════════════════════════════════════════════════
#  TEMPLATES DE PROMPTS — variations pour robustesse du modèle
# ══════════════════════════════════════════════════════════════════════

TEMPLATES_FORMATION_COMPLETE = [
    "Génère une formation complète sur {sujet} pour niveau {niveau} sur {duree} jours.\nFORMATION {sujet_upper} :",
    "Crée un programme de formation professionnel sur {sujet} destiné à des apprenants de niveau {niveau}, durée : {duree} jours.\nCONTENU DE LA FORMATION :",
    "Je veux apprendre {sujet} en {duree} jours. Je suis de niveau {niveau}. Donne-moi un plan de formation complet.\nPLAN DE FORMATION :",
    "Développe un curriculum détaillé pour maîtriser {sujet} en {duree} jours, niveau {niveau}.\nCURRICULUM {sujet_upper} :",
    "Formation {sujet} — Niveau {niveau} — {duree} jours. Génère le contenu complet avec objectifs, plan, exercices et quiz.\nFORMATION COMPLÈTE :",
]

TEMPLATES_CHAPITRE = [
    "Dans une formation {sujet} niveau {niveau}, développe en détail le chapitre : {titre_chapitre}\nCONTENU DU CHAPITRE :",
    "Explique en profondeur le module '{titre_chapitre}' d'une formation {sujet} pour {niveau}.\nEXPLICATION DÉTAILLÉE :",
    "Formation {sujet} — Chapitre : {titre_chapitre}. Fournis la théorie, des exemples de code et des exercices.\nCONTENU :",
    "Quels sont les concepts essentiels à maîtriser dans '{titre_chapitre}' pour un développeur {sujet} {niveau} ?\nCONTENU PÉDAGOGIQUE :",
]

TEMPLATES_EXERCICE = [
    "Exercice de programmation {sujet} niveau {niveau} : {enonce}\nSOLUTION COMPLÈTE :",
    "Résous cet exercice {sujet} ({niveau}) : {enonce}\nCODE SOLUTION :",
    "Voici un exercice pratique {sujet} : {enonce}\nIMPLÉMENTATION :",
    "Exercice {sujet} — Durée estimée {duree_minutes} min — {niveau} :\n{enonce}\nSOLUTION ET EXPLICATION :",
]

TEMPLATES_QUIZ = [
    "Question de cours {sujet} : {question}\nRÉPONSE DÉTAILLÉE :",
    "{sujet} — Question technique : {question}\nEXPLICATION :",
    "En {sujet}, répondez à la question suivante : {question}\nRÉPONSE :",
    "Quiz {sujet} — Difficulté {difficulte} — {question}\nRÉPONSE CORRECTE ET JUSTIFICATION :",
]

TEMPLATES_ERREURS = [
    "Quelles sont les erreurs courantes en {sujet} à éviter ?\nERREURS ET SOLUTIONS :",
    "Un développeur {sujet} débutant fait souvent ces erreurs. Explique-les et donne les corrections.\nLISTE DES ERREURS :",
    "Formation {sujet} — Les pièges à éviter :\nERREURS FRÉQUENTES :",
]

TEMPLATES_BONNES_PRATIQUES = [
    "Quelles sont les bonnes pratiques essentielles en {sujet} ?\nBONNES PRATIQUES :",
    "Formation {sujet} — Conseils professionnels et meilleures pratiques :\nRECOMMANDATIONS :",
    "Pour écrire du code {sujet} de qualité professionnelle, quelles pratiques suivre ?\nGUIDE DES BONNES PRATIQUES :",
]


# ══════════════════════════════════════════════════════════════════════
#  EXTRACTEURS DE SECTIONS (depuis le texte généré)
# ══════════════════════════════════════════════════════════════════════

def extraire_chapitre(texte: str, num_chapitre: int) -> str:
    """Extrait le contenu d'un chapitre spécifique du texte complet."""
    pattern = rf'## CHAPITRE {num_chapitre} :.*?(?=## CHAPITRE {num_chapitre + 1} :|## PROJET FINAL|$)'
    match = re.search(pattern, texte, re.DOTALL)
    return match.group(0).strip() if match else ""


def extraire_section(texte: str, titre_section: str) -> str:
    """Extrait une section spécifique par son titre."""
    pattern = rf'### {re.escape(titre_section)}.*?(?=### |## |$)'
    match = re.search(pattern, texte, re.DOTALL)
    return match.group(0).strip() if match else ""


def extraire_exercices_texte(texte: str) -> list[dict]:
    """Extrait les exercices et solutions du texte."""
    exercices = []
    pattern = r'#### Exercice \d+\.\d+ : (.+?)\n\*\*Énoncé :\*\* (.+?)\n\n\*\*Solution :\*\*\n```\n(.+?)```'
    for match in re.finditer(pattern, texte, re.DOTALL):
        exercices.append({
            "titre": match.group(1).strip(),
            "enonce": match.group(2).strip(),
            "solution": match.group(3).strip(),
        })
    return exercices


def extraire_quiz_texte(texte: str) -> list[dict]:
    """Extrait les paires question/réponse du texte."""
    quiz = []
    pattern = r'\*\*Q\d+\. (.+?)\*\* \(Difficulté : (\w+)\)\nRéponse : (.+?)(?=\n\*\*Q|\n## |$)'
    for match in re.finditer(pattern, texte, re.DOTALL):
        quiz.append({
            "question": match.group(1).strip(),
            "difficulte": match.group(2).strip(),
            "reponse": match.group(3).strip(),
        })
    return quiz


def extraire_erreurs_texte(texte: str) -> str:
    """Extrait la section erreurs fréquentes."""
    return extraire_section(texte, "Erreurs fréquentes à éviter")


def extraire_bonnes_pratiques_texte(texte: str) -> str:
    """Extrait la section bonnes pratiques."""
    return extraire_section(texte, "Bonnes pratiques")


# ══════════════════════════════════════════════════════════════════════
#  CRÉATEURS DE PAIRES PROMPT / COMPLETION
# ══════════════════════════════════════════════════════════════════════

def creer_paires_depuis_entree(entree: dict) -> list[dict]:
    """
    Crée toutes les paires prompt/completion depuis une entrée du corpus.
    Retourne une liste de dictionnaires {prompt, completion, metadata}.
    """
    paires = []
    sujet  = entree["sujet"]
    niveau = entree["niveau"]
    duree  = entree["duree"]
    texte  = entree["texte"]
    chapitres = entree.get("chapitres", [])

    meta_base = {
        "sujet":  sujet,
        "niveau": niveau,
        "duree":  duree,
        "source": entree["id"],
    }

    # ── 1. Formation complète (plusieurs reformulations) ─────────────
    nb_templates_complet = min(2, len(TEMPLATES_FORMATION_COMPLETE))
    templates_choisis = random.sample(TEMPLATES_FORMATION_COMPLETE, nb_templates_complet)

    for tmpl in templates_choisis:
        prompt = tmpl.format(
            sujet=sujet,
            sujet_upper=sujet.upper(),
            niveau=niveau,
            duree=duree,
        )
        # Tronquer le texte de completion pour ne pas dépasser max_length
        completion = " " + texte[:3000]
        paires.append({
            "prompt": prompt,
            "completion": completion,
            "type": "formation_complete",
            **meta_base,
        })

    # ── 2. Par chapitre ──────────────────────────────────────────────
    for i, titre_chap in enumerate(chapitres, 1):
        contenu_chap = extraire_chapitre(texte, i)
        if len(contenu_chap) < 100:
            continue

        tmpl = random.choice(TEMPLATES_CHAPITRE)
        prompt = tmpl.format(
            sujet=sujet, niveau=niveau, titre_chapitre=titre_chap
        )
        paires.append({
            "prompt":     prompt,
            "completion": " " + contenu_chap[:2000],
            "type":       "chapitre",
            **meta_base,
        })

    # ── 3. Exercices extraits ────────────────────────────────────────
    exercices = extraire_exercices_texte(texte)
    for exo in exercices:
        if len(exo["solution"]) < 50:
            continue
        tmpl = random.choice(TEMPLATES_EXERCICE)
        prompt = tmpl.format(
            sujet=sujet, niveau=niveau,
            enonce=exo["enonce"][:300],
            duree_minutes=30,
        )
        paires.append({
            "prompt":     prompt,
            "completion": " " + exo["solution"],
            "type":       "exercice",
            **meta_base,
        })

    # ── 4. Quiz question/réponse ─────────────────────────────────────
    quiz_items = extraire_quiz_texte(texte)
    for q in quiz_items:
        tmpl = random.choice(TEMPLATES_QUIZ)
        prompt = tmpl.format(
            sujet=sujet, question=q["question"], difficulte=q.get("difficulte", "intermediaire")
        )
        paires.append({
            "prompt":     prompt,
            "completion": " " + q["reponse"],
            "type":       "quiz",
            **meta_base,
        })

    # ── 5. Erreurs fréquentes ────────────────────────────────────────
    section_erreurs = extraire_erreurs_texte(texte)
    if len(section_erreurs) > 100:
        tmpl = random.choice(TEMPLATES_ERREURS)
        prompt = tmpl.format(sujet=sujet)
        paires.append({
            "prompt":     prompt,
            "completion": " " + section_erreurs[:1500],
            "type":       "erreurs",
            **meta_base,
        })

    # ── 6. Bonnes pratiques ──────────────────────────────────────────
    section_bp = extraire_bonnes_pratiques_texte(texte)
    if len(section_bp) > 100:
        tmpl = random.choice(TEMPLATES_BONNES_PRATIQUES)
        prompt = tmpl.format(sujet=sujet)
        paires.append({
            "prompt":     prompt,
            "completion": " " + section_bp[:1500],
            "type":       "bonnes_pratiques",
            **meta_base,
        })

    return paires


# ══════════════════════════════════════════════════════════════════════
#  TOKENISATION ET VALIDATION
# ══════════════════════════════════════════════════════════════════════

def valider_paire(paire: dict, max_total_chars: int = 4000) -> bool:
    """Valide qu'une paire est utilisable pour l'entraînement."""
    prompt     = paire.get("prompt", "")
    completion = paire.get("completion", "")

    # Longueur minimale
    if len(prompt) < 20:
        return False
    if len(completion.strip()) < 50:
        return False

    # Longueur maximale combinée (éviter les truncations trop agressives)
    if len(prompt) + len(completion) > max_total_chars:
        return False

    return True


def preparer_pour_hf(paires: list[dict]) -> list[dict]:
    """
    Formate les paires pour HuggingFace Trainer.
    Combine prompt + completion en un seul 'text' avec token spécial.
    """
    return [
        {
            "text":       p["prompt"] + p["completion"],
            "prompt":     p["prompt"],
            "completion": p["completion"],
            "type":       p.get("type", "unknown"),
            "sujet":      p.get("sujet", ""),
            "niveau":     p.get("niveau", ""),
        }
        for p in paires
    ]


# ══════════════════════════════════════════════════════════════════════
#  PIPELINE PRINCIPAL
# ══════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input",  default="data/00_raw/corpus/corpus_complet.json")
    parser.add_argument("--output", default="data/01_processed")
    parser.add_argument("--split",  type=float, default=0.9, help="Ratio train/val")
    parser.add_argument("--min_chars", type=int, default=50)
    parser.add_argument("--max_chars", type=int, default=4000)
    args = parser.parse_args()

    input_path  = Path(args.input)
    output_dir  = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Charger le corpus
    if not input_path.exists():
        # Essayer de charger depuis les fichiers .txt individuels
        corpus_dir = input_path.parent if input_path.suffix == ".json" else input_path
        txt_files = list(corpus_dir.glob("*.txt"))
        if not txt_files:
            log.error(f"Pas de corpus trouvé dans {input_path}")
            log.info("Lancez d'abord : python 01_generer_corpus.py")
            return

        log.info(f"Chargement de {len(txt_files)} fichiers .txt")
        corpus = []
        for f in txt_files:
            texte = f.read_text(encoding="utf-8")
            parts = f.stem.split("_")
            corpus.append({
                "id": f.stem,
                "sujet": parts[1] if len(parts) > 1 else "Unknown",
                "niveau": parts[2] if len(parts) > 2 else "intermediaire",
                "duree": int(parts[3].replace("j", "")) if len(parts) > 3 else 7,
                "texte": texte,
                "chapitres": [],
            })
    else:
        log.info(f"Chargement du corpus : {input_path}")
        with open(input_path, encoding="utf-8") as f:
            corpus = json.load(f)

    log.info(f"Corpus chargé : {len(corpus)} formations")

    # Générer toutes les paires
    toutes_paires = []
    for entree in corpus:
        paires = creer_paires_depuis_entree(entree)
        valides = [p for p in paires if valider_paire(p, args.max_chars)]
        toutes_paires.extend(valides)

    log.info(f"Paires générées : {len(toutes_paires)}")

    # Mélanger
    random.shuffle(toutes_paires)

    # Stats par type
    stats_types = {}
    stats_sujets = {}
    for p in toutes_paires:
        t = p.get("type", "?")
        s = p.get("sujet", "?")
        stats_types[t]  = stats_types.get(t, 0) + 1
        stats_sujets[s] = stats_sujets.get(s, 0) + 1

    # Split train/validation
    split_idx   = int(len(toutes_paires) * args.split)
    train_paires = toutes_paires[:split_idx]
    val_paires   = toutes_paires[split_idx:]

    # Formater pour HuggingFace
    train_hf = preparer_pour_hf(train_paires)
    val_hf   = preparer_pour_hf(val_paires)

    # ── Sauvegardes ──────────────────────────────────────────────────

    # 1. JSONL pour HuggingFace Trainer (format principal)
    chemin_train = output_dir / "training_data_new.jsonl"
    with open(chemin_train, "w", encoding="utf-8") as f:
        for paire in train_hf:
            f.write(json.dumps(paire, ensure_ascii=False) + "\n")

    chemin_val = output_dir / "validation_data_new.jsonl"
    with open(chemin_val, "w", encoding="utf-8") as f:
        for paire in val_hf:
            f.write(json.dumps(paire, ensure_ascii=False) + "\n")

    # 2. JSON lisible (pour vérification)
    chemin_json = output_dir / "training_data_new.json"
    with open(chemin_json, "w", encoding="utf-8") as f:
        json.dump({
            "train":      train_hf[:50],  # échantillon pour vérif
            "validation": val_hf[:20],
        }, f, ensure_ascii=False, indent=2)

    # 3. Stats
    longueurs = [len(p["text"]) for p in train_hf]
    stats = {
        "date_generation":       datetime.now().isoformat(),
        "total_paires":          len(toutes_paires),
        "train":                 len(train_paires),
        "validation":            len(val_paires),
        "repartition_types":     stats_types,
        "repartition_sujets":    stats_sujets,
        "longueur_min":          min(longueurs) if longueurs else 0,
        "longueur_max":          max(longueurs) if longueurs else 0,
        "longueur_moyenne":      int(sum(longueurs) / len(longueurs)) if longueurs else 0,
        "total_tokens_estime":   sum(len(p["text"].split()) for p in train_hf),
    }

    chemin_stats = output_dir / "training_stats.json"
    with open(chemin_stats, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    log.info(f"""
╔══════════════════════════════════════════════════════════╗
║  DATASET FINE-TUNING PRÊT !                              ║
╠══════════════════════════════════════════════════════════╣
║  Total paires      : {len(toutes_paires):<6}                          ║
║  Train             : {len(train_paires):<6}                          ║
║  Validation        : {len(val_paires):<6}                          ║
╠══════════════════════════════════════════════════════════╣
║  Répartition types :                                     ║""")

    for t, n in sorted(stats_types.items()):
        log.info(f"║    {t:<25} : {n:<6}                      ║")

    log.info(f"""╠══════════════════════════════════════════════════════════╣
║  Fichiers générés :                                      ║
║    {chemin_train}
║    {chemin_val}
║    {chemin_stats}
╚══════════════════════════════════════════════════════════╝

Prochaine étape :
  python 03_lancer_finetuning.py --train_data {chemin_train}
    """)


if __name__ == "__main__":
    main()