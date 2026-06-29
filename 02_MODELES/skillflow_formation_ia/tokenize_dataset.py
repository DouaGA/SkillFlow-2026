#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW — TOKENISATION POUR FINE-TUNING
==========================================
À lancer APRÈS pipeline_extraction.py.
Produit train.pt et val.pt dans data/02_tokenized/.

Usage:
    python tokenize_dataset.py \
        --model_path models/checkpoint-4 \
        --data_path data/01_processed/training_data_new.jsonl \
        --output_dir data/02_tokenized \
        --max_length 512
"""

import json
import torch
import argparse
from pathlib import Path
from transformers import AutoTokenizer

def tokeniser(model_path, data_path, output_dir, max_length=512):
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    data_path = Path(data_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    exemples = []
    with open(data_path, "r", encoding="utf-8") as f:
        for ligne in f:
            ex = json.loads(ligne.strip())
            texte = ex["prompt"] + ex["completion"]
            exemples.append(texte)

    print(f"Tokenisation de {len(exemples)} exemples...")
    encodings = tokenizer(
        exemples,
        truncation=True,
        max_length=max_length,
        padding="max_length",
        return_tensors="pt"
    )

    split = int(len(exemples) * 0.9)
    torch.save(
        {"input_ids": encodings["input_ids"][:split],
         "attention_mask": encodings["attention_mask"][:split]},
        output_dir / "train.pt"
    )
    torch.save(
        {"input_ids": encodings["input_ids"][split:],
         "attention_mask": encodings["attention_mask"][split:]},
        output_dir / "val.pt"
    )
    print(f"✅ train.pt ({split} ex.) et val.pt ({len(exemples)-split} ex.) sauvegardés.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_path",  default="models/checkpoint-4")
    parser.add_argument("--data_path",   default="data/01_processed/training_data_new.jsonl")
    parser.add_argument("--output_dir",  default="data/02_tokenized")
    parser.add_argument("--max_length",  type=int, default=512)
    args = parser.parse_args()
    tokeniser(args.model_path, args.data_path, args.output_dir, args.max_length)
