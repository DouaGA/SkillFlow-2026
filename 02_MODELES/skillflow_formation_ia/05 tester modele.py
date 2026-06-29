#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════╗
║  SKILLFLOW — ÉTAPE 5 : TEST DU MODÈLE FINE-TUNÉ                     ║
║                                                                      ║
║  Compare les générations avant et après fine-tuning.                 ║
║  Calcule aussi la perplexité pour mesurer l'amélioration.            ║
║                                                                      ║
║  Usage :                                                             ║
║    python 05_tester_modele.py                                        ║
║    python 05_tester_modele.py --model_apres models/checkpoint-5      ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import json
import math
import argparse
import logging
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("testeur")


def charger_modele(path):
    """Charge un modèle et son tokenizer."""
    log.info(f"  Chargement : {path}")
    tokenizer = AutoTokenizer.from_pretrained(path)
    model     = AutoModelForCausalLM.from_pretrained(path, torch_dtype=torch.float32)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model.eval()
    return model, tokenizer


def generer(model, tokenizer, prompt, max_new=200, temperature=0.7):
    """Génère du texte depuis un prompt."""
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=200)
    with torch.no_grad():
        outputs = model.generate(
            inputs["input_ids"],
            attention_mask=inputs["attention_mask"],
            max_new_tokens=max_new,
            do_sample=True,
            temperature=temperature,
            top_p=0.9,
            top_k=50,
            repetition_penalty=1.3,
            pad_token_id=tokenizer.eos_token_id,
        )
    nouveaux_tokens = outputs[0][inputs["input_ids"].shape[1]:]
    return tokenizer.decode(nouveaux_tokens, skip_special_tokens=True).strip()


def calculer_perplexite(model, tokenizer, textes, max_length=256):
    """Calcule la perplexité moyenne sur un ensemble de textes (plus bas = mieux)."""
    model.eval()
    perplexites = []
    with torch.no_grad():
        for texte in textes[:30]:  # Limiter pour la vitesse
            tokens = tokenizer(
                texte, truncation=True, max_length=max_length, return_tensors="pt"
            )
            if tokens["input_ids"].shape[1] < 5:
                continue
            outputs = model(
                input_ids=tokens["input_ids"],
                labels=tokens["input_ids"],
            )
            perplexite = math.exp(min(outputs.loss.item(), 10))
            perplexites.append(perplexite)
    return sum(perplexites) / len(perplexites) if perplexites else 999


def analyser_qualite(texte):
    """Score de qualité basique (0-100) basé sur des heuristiques."""
    score = 0
    mots  = texte.split()
    score += min(len(mots) * 0.5, 30)                          # Longueur (max 30)
    if any(c in texte for c in ["#", "##", "###"]):
        score += 15                                              # Structure markdown
    if "```" in texte or "def " in texte or "class " in texte:
        score += 15                                              # Contenu code
    if any(w in texte.lower() for w in ["objectif", "exercice", "chapitre"]):
        score += 20                                              # Vocabulaire formation
    if len(set(mots)) / max(len(mots), 1) > 0.5:
        score += 20                                              # Diversité vocabulaire
    return min(int(score), 100)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_avant", default="models/checkpoint-4")
    parser.add_argument("--model_apres", default="models/checkpoint-5")
    parser.add_argument("--max_new",     type=int,   default=200)
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--skip_avant",  action="store_true",
                        help="Ne pas tester le modèle avant (plus rapide)")
    args = parser.parse_args()

    # Prompts de test variés
    prompts_test = [
        "Génère une formation complète sur Python niveau débutant sur 3 jours.\n# FORMATION :",
        "Dans une formation Java niveau intermédiaire, développe le chapitre POO.\n## CHAPITRE :",
        "Exercice Python : créer une calculatrice avec gestion d'erreurs.\n**Énoncé :**",
        "Question SQL : quelle est la différence entre INNER JOIN et LEFT JOIN ?\nRéponse :",
        "Quelles sont les bonnes pratiques en React pour les composants ?\nBonnes pratiques :",
    ]

    resultats = []

    # ── Test modèle APRÈS ──────────────────────────────────────────────────
    log.info(f"\nTest du modèle APRÈS fine-tuning : {args.model_apres}")
    if not Path(args.model_apres).exists():
        log.error(f"Modèle non trouvé : {args.model_apres}")
        log.error("Le fine-tuning n'a peut-être pas encore été lancé.")
        return

    model_apres, tok_apres = charger_modele(args.model_apres)

    reponses_apres = []
    for prompt in prompts_test:
        rep = generer(model_apres, tok_apres, prompt, args.max_new, args.temperature)
        reponses_apres.append(rep)

    ppl_apres = calculer_perplexite(model_apres, tok_apres,
                                    [p + r for p, r in zip(prompts_test, reponses_apres)])
    del model_apres  # Libérer la mémoire

    # ── Test modèle AVANT (optionnel) ─────────────────────────────────────
    reponses_avant = []
    ppl_avant      = None

    if not args.skip_avant and Path(args.model_avant).exists():
        log.info(f"\nTest du modèle AVANT fine-tuning : {args.model_avant}")
        model_avant, tok_avant = charger_modele(args.model_avant)

        for prompt in prompts_test:
            rep = generer(model_avant, tok_avant, prompt, args.max_new, args.temperature)
            reponses_avant.append(rep)

        ppl_avant = calculer_perplexite(model_avant, tok_avant,
                                        [p + r for p, r in zip(prompts_test, reponses_avant)])
        del model_avant

    # ── Affichage comparatif ───────────────────────────────────────────────
    print("\n" + "=" * 65)
    print("  RÉSULTATS DU TEST — COMPARAISON AVANT/APRÈS FINE-TUNING")
    print("=" * 65)

    for i, (prompt, rep_apres) in enumerate(zip(prompts_test, reponses_apres), 1):
        print(f"\n{'─'*65}")
        print(f"TEST {i} : {prompt[:60]}...")
        print(f"{'─'*65}")

        if reponses_avant:
            rep_avant = reponses_avant[i-1]
            score_avant = analyser_qualite(rep_avant)
            mots_avant  = len(rep_avant.split())
            print(f"\n🔴 AVANT fine-tuning (score: {score_avant}/100, {mots_avant} mots):")
            print(f"   {rep_avant[:300]}{'...' if len(rep_avant) > 300 else ''}")

        score_apres = analyser_qualite(rep_apres)
        mots_apres  = len(rep_apres.split())
        print(f"\n🟢 APRÈS fine-tuning (score: {score_apres}/100, {mots_apres} mots):")
        print(f"   {rep_apres[:300]}{'...' if len(rep_apres) > 300 else ''}")

        if reponses_avant:
            delta_score = score_apres - score_avant
            delta_mots  = mots_apres  - mots_avant
            print(f"\n   📊 Amélioration : score {delta_score:+d}/100 | mots {delta_mots:+d}")

        resultats.append({
            "prompt":      prompt[:80],
            "score_avant": analyser_qualite(reponses_avant[i-1]) if reponses_avant else None,
            "score_apres": score_apres,
            "mots_avant":  len(reponses_avant[i-1].split()) if reponses_avant else None,
            "mots_apres":  mots_apres,
        })

    # ── Résumé ─────────────────────────────────────────────────────────────
    print(f"\n{'='*65}")
    print("  RÉSUMÉ")
    print(f"{'='*65}")

    if ppl_avant is not None:
        print(f"  Perplexité AVANT  : {ppl_avant:.2f}  (plus bas = mieux)")
    print(f"  Perplexité APRÈS  : {ppl_apres:.2f}  (plus bas = mieux)")

    if ppl_avant:
        amelio_ppl = ((ppl_avant - ppl_apres) / ppl_avant) * 100
        print(f"  Amélioration PPL  : {amelio_ppl:+.1f}%")

    scores_apres = [r["score_apres"] for r in resultats]
    print(f"  Score qualité moy : {sum(scores_apres)/len(scores_apres):.1f}/100")

    if reponses_avant:
        scores_avant = [r["score_avant"] for r in resultats if r["score_avant"] is not None]
        delta_moyen  = sum(scores_apres) / len(scores_apres) - sum(scores_avant) / len(scores_avant)
        print(f"  Amélioration moy  : {delta_moyen:+.1f} points")

    print(f"\n  Modèle testé : {args.model_apres}")

    # Sauvegarder le rapport
    rapport = {
        "date":            __import__("datetime").datetime.now().isoformat(),
        "model_avant":     args.model_avant,
        "model_apres":     args.model_apres,
        "perplexite_avant": ppl_avant,
        "perplexite_apres": ppl_apres,
        "resultats":        resultats,
    }
    rapport_path = Path(args.model_apres) / "test_rapport.json"
    with open(rapport_path, "w", encoding="utf-8") as f:
        json.dump(rapport, f, indent=2, ensure_ascii=False)
    print(f"\n  Rapport sauvegardé : {rapport_path}")
    print(f"{'='*65}\n")


if __name__ == "__main__":
    main()