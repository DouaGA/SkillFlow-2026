#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
RETOKENISATION DU DATASET ENRICHI
"""

import json
import torch
from pathlib import Path
from transformers import AutoTokenizer

print("=" * 60)
print("🔧 RETOKENISATION DU DATASET")
print("=" * 60)

# Configuration
MODEL_PATH = Path("models/checkpoint-4")
DATA_PATH = Path("data/01_processed/training_data_enrichi.json")
OUTPUT_DIR = Path("data/02_tokenized")
MAX_LENGTH = 512

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 1. Charger le tokenizer
print("\n📝 Chargement du tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(str(MODEL_PATH))
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token
print(f"✅ Tokenizer chargé (vocab: {tokenizer.vocab_size} tokens)")

# 2. Charger le dataset
print("\n📖 Chargement du dataset enrichi...")
with open(DATA_PATH, "r", encoding="utf-8") as f:
    dataset = json.load(f)

textes = []
for exemple in dataset["train"]:
    texte_complet = exemple["prompt"] + exemple["completion"]
    textes.append(texte_complet)

print(f"✅ {len(textes)} textes chargés")

# 3. Tokeniser par batches
print("\n🔄 Tokenisation en cours...")
batch_size = 32
all_input_ids = []
all_attention_mask = []

for i in range(0, len(textes), batch_size):
    batch = textes[i:i+batch_size]
    encodings = tokenizer(
        batch,
        truncation=True,
        padding="max_length",
        max_length=MAX_LENGTH,
        return_tensors="pt"
    )
    all_input_ids.append(encodings["input_ids"])
    all_attention_mask.append(encodings["attention_mask"])
    
    if (i // batch_size) % 5 == 0:
        print(f"  Progression: {i}/{len(textes)}")

# 4. Concaténer
input_ids = torch.cat(all_input_ids, dim=0)
attention_mask = torch.cat(all_attention_mask, dim=0)

# 5. Créer les labels (copie de input_ids avec -100 pour padding)
labels = input_ids.clone()
labels[labels == tokenizer.pad_token_id] = -100

# 6. Split train/val
split_idx = int(len(input_ids) * 0.9)
train_data = {
    "input_ids": input_ids[:split_idx],
    "attention_mask": attention_mask[:split_idx],
    "labels": labels[:split_idx]
}
val_data = {
    "input_ids": input_ids[split_idx:],
    "attention_mask": attention_mask[split_idx:],
    "labels": labels[split_idx:]
}

print("\n" + "=" * 60)
print("📊 STATISTIQUES")
print("=" * 60)
print(f"📚 Total exemples: {len(input_ids)}")
print(f"📖 Train: {len(train_data['input_ids'])}")
print(f"📕 Validation: {len(val_data['input_ids'])}")
print(f"📏 Longueur max: {MAX_LENGTH} tokens")

# 7. Sauvegarde
print("\n💾 Sauvegarde...")
torch.save(train_data, OUTPUT_DIR / "train.pt")
torch.save(val_data, OUTPUT_DIR / "val.pt")
tokenizer.save_pretrained(OUTPUT_DIR / "tokenizer")

# Métadonnées
metadata = {
    "max_length": MAX_LENGTH,
    "vocab_size": tokenizer.vocab_size,
    "train_size": len(train_data['input_ids']),
    "val_size": len(val_data['input_ids']),
    "date": str(Path(DATA_PATH).stat().st_mtime)
}
with open(OUTPUT_DIR / "metadata.json", "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=2)

print(f"✅ train.pt: {train_data['input_ids'].shape}")
print(f"✅ val.pt: {val_data['input_ids'].shape if len(val_data['input_ids']) > 0 else 'vide'}")
print(f"✅ metadata.json")
print("=" * 60)