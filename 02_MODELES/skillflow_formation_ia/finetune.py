#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW — FINE-TUNING SUR VOS DONNÉES
========================================
Lance le fine-tuning de checkpoint-4 sur vos formations extraites.

Usage:
    python finetune.py \
        --model_path models/checkpoint-4 \
        --train_data data/02_tokenized/train.pt \
        --val_data   data/02_tokenized/val.pt \
        --output_dir models/checkpoint-5 \
        --epochs 3 --batch_size 2 --lr 2e-5

Conseils:
    - epochs=3  suffit pour un petit dataset (<1000 exemples)
    - batch_size=2 avec gradient_accumulation=4 = batch effectif de 8
    - Sauvegardes automatiques toutes les 50 steps dans output_dir/
"""

import torch
import argparse
from pathlib import Path
from transformers import (
    AutoModelForCausalLM, AutoTokenizer,
    TrainingArguments, Trainer, DataCollatorForLanguageModeling
)
from torch.utils.data import Dataset


class FormationDataset(Dataset):
    def __init__(self, path):
        data = torch.load(path)
        self.input_ids      = data["input_ids"]
        self.attention_mask = data["attention_mask"]

    def __len__(self):
        return len(self.input_ids)

    def __getitem__(self, idx):
        return {
            "input_ids":      self.input_ids[idx],
            "attention_mask": self.attention_mask[idx],
            "labels":         self.input_ids[idx].clone(),
        }


def finetune(args):
    print(f"Chargement du modèle depuis {args.model_path}...")
    tokenizer = AutoTokenizer.from_pretrained(args.model_path)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        args.model_path,
        torch_dtype=torch.float32,
        low_cpu_mem_usage=True,
    )

    train_dataset = FormationDataset(args.train_data)
    val_dataset   = FormationDataset(args.val_data)
    print(f"Dataset train: {len(train_dataset)} ex. | val: {len(val_dataset)} ex.")

    training_args = TrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=4,
        learning_rate=args.lr,
        weight_decay=0.01,
        warmup_steps=50,
        logging_steps=10,
        save_steps=50,
        eval_steps=50,
        evaluation_strategy="steps",
        save_total_limit=3,
        load_best_model_at_end=True,
        fp16=False,  # CPU — désactiver fp16
        report_to="none",
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False),
    )

    print("Démarrage du fine-tuning...")
    trainer.train()
    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    print(f"✅ Modèle fine-tuné sauvegardé dans {args.output_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_path",  default="models/checkpoint-4")
    parser.add_argument("--train_data",  default="data/02_tokenized/train.pt")
    parser.add_argument("--val_data",    default="data/02_tokenized/val.pt")
    parser.add_argument("--output_dir",  default="models/checkpoint-5")
    parser.add_argument("--epochs",      type=int,   default=3)
    parser.add_argument("--batch_size",  type=int,   default=2)
    parser.add_argument("--lr",          type=float, default=2e-5)
    args = parser.parse_args()
    finetune(args)
