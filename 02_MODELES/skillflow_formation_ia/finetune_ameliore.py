#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FINE-TUNING AMÉLIORÉ AVEC LE DATASET ENRICHI
"""

import json
import time
import logging
from pathlib import Path
from datetime import datetime, timedelta

import torch
from torch.utils.data import DataLoader, Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, get_linear_schedule_with_warmup

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("finetune")

class FormationDataset(Dataset):
    def __init__(self, path):
        data = torch.load(path, weights_only=False)
        self.input_ids = data["input_ids"]
        self.attention_mask = data["attention_mask"]
        self.labels = data["labels"]
    
    def __len__(self):
        return len(self.input_ids)
    
    def __getitem__(self, idx):
        return {
            "input_ids": self.input_ids[idx],
            "attention_mask": self.attention_mask[idx],
            "labels": self.labels[idx],
        }

def main():
    print("=" * 60)
    print("🚀 FINE-TUNING AMÉLIORÉ")
    print("=" * 60)
    
    # Configuration
    MODEL_PATH = "models/checkpoint-4"
    DATA_DIR = "data/02_tokenized"
    OUTPUT_DIR = "models/checkpoint-5"
    EPOCHS = 5
    BATCH_SIZE = 1
    LR = 2e-5
    GRAD_ACCUM = 8
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    log.info(f"Device: {device}")
    
    # 1. Charger le modèle
    log.info(f"\n📥 Chargement du modèle depuis {MODEL_PATH}")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_PATH,
        torch_dtype=torch.float32,
        low_cpu_mem_usage=True
    ).to(device)
    
    # 2. Charger les données
    log.info("\n📖 Chargement des données...")
    train_dataset = FormationDataset(Path(DATA_DIR) / "train.pt")
    val_dataset = FormationDataset(Path(DATA_DIR) / "val.pt")
    
    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE)
    
    log.info(f"Train: {len(train_dataset)} exemples")
    log.info(f"Val: {len(val_dataset)} exemples")
    
    # 3. Optimizer et scheduler
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR)
    total_steps = len(train_loader) * EPOCHS // GRAD_ACCUM
    scheduler = get_linear_schedule_with_warmup(
        optimizer,
        num_warmup_steps=100,
        num_training_steps=total_steps
    )
    
    # 4. Créer dossier de sortie
    output_dir = Path(OUTPUT_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 5. Entraînement
    log.info("\n🎯 DÉMARRAGE DE L'ENTRAÎNEMENT")
    log.info("=" * 50)
    
    best_loss = float("inf")
    train_losses = []
    val_losses = []
    
    for epoch in range(EPOCHS):
        log.info(f"\nÉPOQUE {epoch+1}/{EPOCHS}")
        log.info("-" * 30)
        
        # Train
        model.train()
        total_train_loss = 0
        optimizer.zero_grad()
        start_time = time.time()
        
        for i, batch in enumerate(train_loader):
            inputs = {k: v.to(device) for k, v in batch.items()}
            outputs = model(**inputs)
            loss = outputs.loss / GRAD_ACCUM
            loss.backward()
            
            if (i + 1) % GRAD_ACCUM == 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                scheduler.step()
                optimizer.zero_grad()
            
            total_train_loss += outputs.loss.item()
            
            if i % 10 == 0:
                elapsed = time.time() - start_time
                remaining = (len(train_loader) - i) * elapsed / max(i+1, 1)
                log.info(f"  Batch {i}/{len(train_loader)} | Loss: {outputs.loss.item():.4f} | ETA: {timedelta(seconds=int(remaining))}")
        
        avg_train_loss = total_train_loss / len(train_loader)
        train_losses.append(avg_train_loss)
        
        # Validation
        model.eval()
        total_val_loss = 0
        with torch.no_grad():
            for batch in val_loader:
                inputs = {k: v.to(device) for k, v in batch.items()}
                outputs = model(**inputs)
                total_val_loss += outputs.loss.item()
        
        avg_val_loss = total_val_loss / len(val_loader) if len(val_loader) > 0 else 0
        val_losses.append(avg_val_loss)
        
        log.info(f"\n✅ Train Loss: {avg_train_loss:.4f} | Val Loss: {avg_val_loss:.4f}")
        
        # Sauvegarde si meilleur modèle
        if avg_val_loss < best_loss:
            best_loss = avg_val_loss
            model.save_pretrained(output_dir)
            tokenizer.save_pretrained(output_dir)
            log.info(f"💾 Meilleur modèle sauvegardé dans {output_dir}")
    
    # 6. Rapport final
    log.info("\n" + "=" * 60)
    log.info("✅ ENTRAÎNEMENT TERMINÉ")
    log.info("=" * 60)
    log.info(f"📁 Modèle final: {output_dir}")
    log.info(f"📊 Train losses: {[f'{l:.4f}' for l in train_losses]}")
    log.info(f"📊 Val losses: {[f'{l:.4f}' for l in val_losses]}")
    log.info(f"🏆 Meilleure val loss: {best_loss:.4f}")
    
    # Sauvegarder l'historique
    history = {
        "train_losses": train_losses,
        "val_losses": val_losses,
        "best_loss": best_loss,
        "epochs": EPOCHS,
        "date": datetime.now().isoformat()
    }
    with open(output_dir / "history.json", "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)

if __name__ == "__main__":
    main()