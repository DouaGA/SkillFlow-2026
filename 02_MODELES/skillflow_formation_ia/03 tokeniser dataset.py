#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════╗
║  SKILLFLOW — ÉTAPE 3 : TOKENISATION DU DATASET                      ║
║                                                                      ║
║  Ce script REMPLACE votre tokenize_dataset.py existant.             ║
║  Il est compatible avec votre structure de dossiers actuelle.        ║
║                                                                      ║
║  Usage :                                                             ║
║    python 03_tokeniser_dataset.py                                    ║
║    python 03_tokeniser_dataset.py --max_length 256                  ║
║    python 03_tokeniser_dataset.py --force_regen                     ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import json
import argparse
import logging
from pathlib import Path
import torch
from torch.utils.data import Dataset

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("tokeniser")


class FormationDataset(Dataset):
    """Dataset PyTorch pour les paires prompt/completion de formation."""

    def __init__(self, encodings):
        self.input_ids      = encodings["input_ids"]
        self.attention_mask = encodings["attention_mask"]
        self.labels         = encodings["labels"]

    def __len__(self):
        return len(self.input_ids)

    def __getitem__(self, idx):
        return {
            "input_ids":      self.input_ids[idx],
            "attention_mask": self.attention_mask[idx],
            "labels":         self.labels[idx],
        }


def charger_textes_jsonl(chemin_jsonl):
    """Charge les textes depuis un fichier JSONL."""
    textes = []
    chemin = Path(chemin_jsonl)
    if not chemin.exists():
        log.warning(f"Fichier non trouvé : {chemin}")
        return textes

    with open(chemin, encoding="utf-8") as f:
        for i, ligne in enumerate(f):
            ligne = ligne.strip()
            if not ligne:
                continue
            try:
                obj = json.loads(ligne)
                # Supporte les deux formats :
                # - {'text': '...'} (nouveau format)
                # - {'prompt': '...', 'completion': '...'} (ancien format)
                if "text" in obj:
                    texte = obj["text"]
                elif "prompt" in obj and "completion" in obj:
                    texte = obj["prompt"] + obj["completion"]
                else:
                    # Fallback : concatener toutes les valeurs string
                    texte = " ".join(str(v) for v in obj.values() if isinstance(v, str))

                if len(texte.strip()) >= 30:
                    textes.append(texte)
            except json.JSONDecodeError as e:
                log.warning(f"  Ligne {i+1} ignorée (JSON invalide) : {e}")

    log.info(f"  {len(textes)} textes valides chargés depuis {chemin.name}")
    return textes


def charger_textes_json(chemin_json):
    """Charge les textes depuis un fichier JSON (format training_data.json existant)."""
    textes = []
    chemin = Path(chemin_json)
    if not chemin.exists():
        return textes

    with open(chemin, encoding="utf-8") as f:
        data = json.load(f)

    # Format : {"train": [...], "validation": [...]}
    # ou : [{"prompt": ..., "completion": ...}, ...]
    if isinstance(data, dict):
        items = data.get("train", []) + data.get("validation", [])
    elif isinstance(data, list):
        items = data
    else:
        return textes

    for item in items:
        if isinstance(item, dict):
            if "text" in item:
                texte = item["text"]
            elif "prompt" in item and "completion" in item:
                texte = item["prompt"] + " " + item["completion"]
            else:
                continue
            if len(texte.strip()) >= 30:
                textes.append(texte)

    log.info(f"  {len(textes)} textes valides chargés depuis {chemin.name}")
    return textes


def tokeniser_textes(textes, tokenizer, max_length, batch_size=64):
    """
    Tokenise une liste de textes en batches pour économiser la mémoire.
    Retourne les encodings avec labels pour le language modeling.
    """
    log.info(f"  Tokenisation de {len(textes)} textes (max_length={max_length})...")

    all_input_ids      = []
    all_attention_mask = []

    for i in range(0, len(textes), batch_size):
        batch = textes[i:i + batch_size]
        encodings = tokenizer(
            batch,
            truncation=True,
            padding="max_length",
            max_length=max_length,
            return_tensors="pt",
        )
        all_input_ids.append(encodings["input_ids"])
        all_attention_mask.append(encodings["attention_mask"])

        if (i // batch_size) % 5 == 0:
            log.info(f"    Batch {i // batch_size + 1} / {(len(textes) - 1) // batch_size + 1}")

    # Concatener tous les batches
    input_ids_tensor      = torch.cat(all_input_ids, dim=0)
    attention_mask_tensor = torch.cat(all_attention_mask, dim=0)

    # Labels = input_ids, padding masqué avec -100
    labels = input_ids_tensor.clone()
    pad_id = tokenizer.pad_token_id
    if pad_id is not None:
        labels[labels == pad_id] = -100

    return {
        "input_ids":      input_ids_tensor,
        "attention_mask": attention_mask_tensor,
        "labels":         labels,
    }


def main():
    parser = argparse.ArgumentParser(description="Tokenise le dataset SkillFlow")
    parser.add_argument("--model_path",  default="models/checkpoint-4",
                        help="Dossier du modèle (pour charger le tokenizer)")
    parser.add_argument("--data_path",   default="data/01_processed",
                        help="Dossier contenant les fichiers JSONL/JSON")
    parser.add_argument("--output_dir",  default="data/02_tokenized",
                        help="Dossier de sortie pour train.pt et val.pt")
    parser.add_argument("--max_length",  type=int, default=256,
                        help="Longueur maximale des séquences (256 pour CPU)")
    parser.add_argument("--force_regen", action="store_true",
                        help="Régénérer même si train.pt existe déjà")
    args = parser.parse_args()

    output_dir  = Path(args.output_dir)
    data_path   = Path(args.data_path)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Vérifier si déjà tokenisé
    if (output_dir / "train.pt").exists() and not args.force_regen:
        log.info(f"train.pt existe déjà dans {output_dir}.")
        log.info("Utilisez --force_regen pour re-tokeniser.")
        return

    # ── Charger le tokenizer ──────────────────────────────────────────────────
    log.info(f"Chargement tokenizer depuis {args.model_path}...")
    try:
        from transformers import AutoTokenizer
        tokenizer = AutoTokenizer.from_pretrained(args.model_path)
    except Exception as e:
        log.error(f"Impossible de charger le tokenizer : {e}")
        log.error(f"Vérifiez que {args.model_path}/tokenizer_config.json existe")
        return

    # S'assurer que pad_token est défini
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
        log.info("  pad_token = eos_token")

    log.info(f"  Vocabulaire : {tokenizer.vocab_size} tokens")

    # ── Charger les textes ────────────────────────────────────────────────────
    log.info("\nChargement des données d'entraînement...")

    # Priorité : training_data_new.jsonl > training_data_new.json > training_data.jsonl
    textes_train = []
    textes_val   = []

    # 1. Essayer les nouveaux fichiers JSONL
    jsonl_train = data_path / "training_data_new.jsonl"
    jsonl_val   = data_path / "validation_data_new.jsonl"

    if jsonl_train.exists():
        textes_train = charger_textes_jsonl(jsonl_train)
    if jsonl_val.exists():
        textes_val = charger_textes_jsonl(jsonl_val)

    # 2. Si pas de nouveaux fichiers, utiliser les anciens
    if not textes_train:
        log.info("  Pas de nouveau JSONL, tentative avec les anciens fichiers...")
        ancien_jsonl = data_path / "training_data.jsonl"
        ancien_json  = data_path / "training_data.json"
        if ancien_jsonl.exists():
            textes_train = charger_textes_jsonl(ancien_jsonl)
        elif ancien_json.exists():
            all_textes   = charger_textes_json(ancien_json)
            split        = int(len(all_textes) * 0.9)
            textes_train = all_textes[:split]
            textes_val   = all_textes[split:]

    # 3. Essayer aussi formation_corpus.txt
    corpus_txt = data_path / "formation_corpus.txt"
    if corpus_txt.exists() and not textes_train:
        log.info(f"  Chargement de {corpus_txt.name}...")
        contenu = corpus_txt.read_text(encoding="utf-8")
        # Découper en segments de 512 mots
        mots    = contenu.split()
        for i in range(0, len(mots) - 100, 256):
            segment = " ".join(mots[i:i + 256])
            textes_train.append(segment)
        log.info(f"  {len(textes_train)} segments extraits du corpus")

    if not textes_train:
        log.error("Aucun texte d'entraînement trouvé !")
        log.error("Lancez d'abord : python 01_generer_corpus.py && python 02_corpus_vers_jsonl.py")
        return

    # Si pas de validation, créer depuis train
    if not textes_val and textes_train:
        split        = int(len(textes_train) * 0.9)
        textes_val   = textes_train[split:]
        textes_train = textes_train[:split]
        log.info(f"  Split auto : {len(textes_train)} train / {len(textes_val)} val")

    log.info(f"\nTotal : {len(textes_train)} train | {len(textes_val)} val")

    # ── Tokeniser ─────────────────────────────────────────────────────────────
    log.info("\nTokenisation du jeu d'entraînement...")
    enc_train  = tokeniser_textes(textes_train, tokenizer, args.max_length)
    dataset_train = FormationDataset(enc_train)

    log.info("\nTokenisation du jeu de validation...")
    enc_val    = tokeniser_textes(textes_val,   tokenizer, args.max_length)
    dataset_val = FormationDataset(enc_val)

    # ── Sauvegarder ───────────────────────────────────────────────────────────
    torch.save(dataset_train, output_dir / "train.pt")
    torch.save(dataset_val,   output_dir / "val.pt")

    # Sauvegarder le tokenizer
    tokenizer.save_pretrained(output_dir / "tokenizer")

    # Mettre à jour metadata.json
    meta = {
        "model_path":   str(args.model_path),
        "max_length":   args.max_length,
        "vocab_size":   tokenizer.vocab_size,
        "nb_train":     len(dataset_train),
        "nb_val":       len(dataset_val),
        "sources_train": str(jsonl_train) if jsonl_train.exists() else "training_data.json",
    }
    with open(output_dir / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    log.info(f"""
╔══════════════════════════════════════════════════════════╗
║  TOKENISATION TERMINÉE ✅                                ║
╠══════════════════════════════════════════════════════════╣
║  Train    : {len(dataset_train):<6} exemples → data/02_tokenized/train.pt  ║
║  Val      : {len(dataset_val):<6} exemples → data/02_tokenized/val.pt    ║
║  Max len  : {args.max_length} tokens                                    ║
╚══════════════════════════════════════════════════════════╝

Prochaine étape :
  python 04_finetuner.py --model_path models/checkpoint-4
    """)


if __name__ == "__main__":
    main()