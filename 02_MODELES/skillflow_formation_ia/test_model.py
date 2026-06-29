#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW — DIAGNOSTIC DU MODÈLE ET DES DONNÉES
Remplace l'ancien test_model.py inutilisé.
Vérifie : modèle, tokenizer, données, génération rapide, PDF.
Usage : python test_model.py
"""

import json
import sys
import time
import io
from pathlib import Path
from datetime import datetime

# ==============================================================================
# CONFIGURATION (identique à app.py)
# ==============================================================================

DOSSIER_MODELE    = Path("models/checkpoint-5")
DOSSIER_PROCESSED = Path("data/01_processed")
DOSSIER_SORTIE    = Path("data/00_raw/formations_entreprise")

# Couleurs terminal
VERT   = "\033[92m"
ROUGE  = "\033[91m"
JAUNE  = "\033[93m"
BLEU   = "\033[94m"
RESET  = "\033[0m"
GRAS   = "\033[1m"

def ok(msg):    print(f"  {VERT}✅ {msg}{RESET}")
def err(msg):   print(f"  {ROUGE}❌ {msg}{RESET}")
def warn(msg):  print(f"  {JAUNE}⚠️  {msg}{RESET}")
def info(msg):  print(f"  {BLEU}ℹ️  {msg}{RESET}")
def titre(msg): print(f"\n{GRAS}{BLEU}{'='*60}{RESET}\n{GRAS}  {msg}{RESET}\n{'='*60}")


# ==============================================================================
# TEST 1 — STRUCTURE DES DOSSIERS
# ==============================================================================

def test_dossiers():
    titre("TEST 1 — Structure des dossiers")
    dossiers = {
        "Modèle (checkpoint-5)":    DOSSIER_MODELE,
        "Données processed":        DOSSIER_PROCESSED,
        "Formations entreprise":    DOSSIER_SORTIE,
        "Données raw":              Path("data/00_raw"),
        "Checkpoint-4 (backup)":    Path("models/checkpoint-4"),
    }
    tous_ok = True
    for nom, chemin in dossiers.items():
        if chemin.exists():
            ok(f"{nom} → {chemin}")
        else:
            warn(f"{nom} introuvable → {chemin}")
            tous_ok = False
    return tous_ok


# ==============================================================================
# TEST 2 — FICHIERS DU MODÈLE
# ==============================================================================

def test_fichiers_modele():
    titre("TEST 2 — Fichiers du modèle")
    fichiers_requis = ["config.json", "tokenizer_config.json"]
    tous_ok = True

    if not DOSSIER_MODELE.exists():
        err(f"Dossier modèle introuvable : {DOSSIER_MODELE}")
        return False

    for nom in fichiers_requis:
        chemin = DOSSIER_MODELE / nom
        if chemin.exists():
            ok(f"{nom} présent")
        else:
            err(f"{nom} MANQUANT — modèle probablement incomplet")
            tous_ok = False

    # Lister tous les fichiers avec taille
    fichiers = sorted(DOSSIER_MODELE.glob("*"))
    total_mo = 0.0
    for f in fichiers:
        if f.is_file():
            taille = f.stat().st_size / 1024 / 1024
            total_mo += taille
            info(f"{f.name:40s}  {taille:8.2f} Mo")
    info(f"Taille totale du modèle : {total_mo:.1f} Mo")
    return tous_ok


# ==============================================================================
# TEST 3 — DONNÉES D'ENTRAÎNEMENT
# ==============================================================================

def test_donnees():
    titre("TEST 3 — Données d'entraînement")

    for nom in ["training_data_new.json", "training_data.json"]:
        chemin = DOSSIER_PROCESSED / nom
        if not chemin.exists():
            warn(f"{nom} introuvable")
            continue
        try:
            with open(chemin, "r", encoding="utf-8") as f:
                data = json.load(f)
            exemples = data.get("train", data) if isinstance(data, dict) else data
            if isinstance(exemples, list):
                ok(f"{nom} — {len(exemples)} exemples chargés")
                # Afficher les types disponibles
                types = {}
                for ex in exemples:
                    t = ex.get("type", "inconnu")
                    types[t] = types.get(t, 0) + 1
                for t, n in sorted(types.items(), key=lambda x: -x[1]):
                    info(f"  type={t!r:20s}  {n} exemples")
                return True
            else:
                warn(f"{nom} — format inattendu (pas une liste)")
        except Exception as e:
            err(f"{nom} — erreur lecture : {e}")

    warn("Aucune donnée d'entraînement trouvée. Lancez : python pipeline_extraction.py")
    return False


# ==============================================================================
# TEST 4 — CHARGEMENT DU TOKENIZER
# ==============================================================================

def test_tokenizer():
    titre("TEST 4 — Chargement du tokenizer")
    try:
        from transformers import AutoTokenizer
        t0 = time.time()
        tok = AutoTokenizer.from_pretrained(str(DOSSIER_MODELE))
        duree = time.time() - t0
        ok(f"Tokenizer chargé en {duree:.1f}s")
        info(f"Vocab size : {tok.vocab_size}")
        info(f"pad_token  : {tok.pad_token!r}")
        info(f"eos_token  : {tok.eos_token!r}")

        # Test d'encodage
        texte  = "Bonjour, ceci est un test de tokenisation."
        tokens = tok.encode(texte)
        ok(f"Encodage test : {len(tokens)} tokens pour '{texte}'")
        return True
    except Exception as e:
        err(f"Erreur tokenizer : {e}")
        return False


# ==============================================================================
# TEST 5 — CHARGEMENT DU MODÈLE
# ==============================================================================

def test_modele():
    titre("TEST 5 — Chargement du modèle")
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        info(f"Device : {'GPU' if torch.cuda.is_available() else 'CPU'}")

        t0  = time.time()
        tok = AutoTokenizer.from_pretrained(str(DOSSIER_MODELE))
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token
        mod = AutoModelForCausalLM.from_pretrained(
            str(DOSSIER_MODELE), torch_dtype=torch.float32, low_cpu_mem_usage=True
        )
        mod.eval()
        duree = time.time() - t0
        ok(f"Modèle chargé en {duree:.1f}s")

        # Compter les paramètres
        nb_params = sum(p.numel() for p in mod.parameters())
        ok(f"Paramètres : {nb_params / 1e6:.1f}M")
        return tok, mod
    except Exception as e:
        err(f"Erreur chargement modèle : {e}")
        return None, None


# ==============================================================================
# TEST 6 — GÉNÉRATION RAPIDE
# ==============================================================================

def test_generation(tok, mod):
    titre("TEST 6 — Génération rapide (test court)")
    if tok is None or mod is None:
        warn("Modèle non disponible, test ignoré.")
        return False
    try:
        import torch
        prompt = "Génère une introduction courte sur Python :\n"
        inputs = tok(prompt, return_tensors="pt", truncation=True, max_length=128)
        t0 = time.time()
        with torch.no_grad():
            out = mod.generate(
                **inputs,
                max_new_tokens=80,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                pad_token_id=tok.pad_token_id,
            )
        duree = time.time() - t0
        texte = tok.decode(out[0], skip_special_tokens=True)
        reponse = texte[len(prompt):].strip()
        ok(f"Génération en {duree:.1f}s")
        info(f"Extrait : {reponse[:120]}...")
        return True
    except Exception as e:
        err(f"Erreur génération : {e}")
        return False


# ==============================================================================
# TEST 7 — GÉNÉRATION PDF
# ==============================================================================

def test_pdf():
    titre("TEST 7 — Génération PDF")
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet

        buffer  = io.BytesIO()
        doc     = SimpleDocTemplate(buffer, pagesize=A4)
        styles  = getSampleStyleSheet()
        story   = [
            Paragraph("TEST PDF — SkillFlow Formation IA", styles["Heading1"]),
            Spacer(1, 20),
            Paragraph(f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", styles["Normal"]),
            Paragraph("Si vous lisez ce PDF, la génération fonctionne correctement.", styles["Normal"]),
        ]
        doc.build(story)
        taille = buffer.tell() / 1024
        ok(f"PDF test généré ({taille:.1f} Ko)")

        # Sauvegarder dans formations_entreprise
        DOSSIER_SORTIE.mkdir(parents=True, exist_ok=True)
        chemin_test = DOSSIER_SORTIE / "test_diagnostic.pdf"
        buffer.seek(0)
        with open(chemin_test, "wb") as f:
            f.write(buffer.read())
        ok(f"PDF sauvegardé : {chemin_test}")
        return True
    except Exception as e:
        err(f"Erreur PDF : {e}")
        return False


# ==============================================================================
# RAPPORT FINAL
# ==============================================================================

def rapport(resultats: dict):
    titre("RAPPORT FINAL")
    nb_ok  = sum(1 for v in resultats.values() if v)
    nb_tot = len(resultats)
    for nom, statut in resultats.items():
        if statut:
            ok(f"{nom}")
        else:
            err(f"{nom}")
    print()
    if nb_ok == nb_tot:
        print(f"{VERT}{GRAS}  🎉 Tous les tests passent ({nb_ok}/{nb_tot}) — Prêt à lancer app.py !{RESET}")
        print(f"\n  Commande : {BLEU}streamlit run app.py{RESET}\n")
    else:
        print(f"{JAUNE}{GRAS}  ⚠️  {nb_ok}/{nb_tot} tests OK — Corrigez les erreurs avant de lancer app.py{RESET}\n")


# ==============================================================================
# MAIN
# ==============================================================================

if __name__ == "__main__":
    print(f"\n{GRAS}{'='*60}")
    print(f"  SKILLFLOW IA — DIAGNOSTIC COMPLET")
    print(f"  {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"{'='*60}{RESET}")

    resultats = {}

    resultats["Dossiers"]          = test_dossiers()
    resultats["Fichiers modèle"]   = test_fichiers_modele()
    resultats["Données"]           = test_donnees()
    resultats["Tokenizer"]         = test_tokenizer()

    tok, mod = test_modele()
    resultats["Modèle"]            = tok is not None

    resultats["Génération"]        = test_generation(tok, mod)
    resultats["PDF"]               = test_pdf()

    rapport(resultats)

    # Code de sortie : 0 si tout OK, 1 sinon
    sys.exit(0 if all(resultats.values()) else 1)