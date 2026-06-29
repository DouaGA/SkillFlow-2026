#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKILLFLOW - FINE-TUNING OPTIMISÉ
Version rapide pour CPU (15-30 min au lieu de 24h)
"""

import json
import time
import torch
from pathlib import Path
from transformers import (
    AutoModelForCausalLM, 
    AutoTokenizer, 
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from peft import LoraConfig, get_peft_model, TaskType
from datasets import Dataset

print("="*60)
print("SKILLFLOW - FINE-TUNING OPTIMISÉ (RAPIDE)")
print("="*60)

# =============================================================
# CONFIGURATION OPTIMISÉE POUR CPU
# =============================================================
DATA_FILE = "data/01_processed/training_data_qualite.jsonl"
OUTPUT_DIR = "models/skillflow-finetuned"

# ⚡ OPTIMISATIONS CRITIQUES
MAX_EXAMPLES = 2000          # ← 2000 exemples (15-20 min au lieu de 24h)
MAX_LENGTH = 256             # ← 256 au lieu de 512 (2x plus rapide)
BATCH_SIZE = 4               # ← 4 au lieu de 1 (4x plus rapide)
GRADIENT_ACCUM = 2           # ← Batch effectif = 8
LEARNING_RATE = 3e-4
EPOCHS = 1
LORA_R = 4                   # ← Réduit de 8 à 4

print(f"\n⚙️ Configuration optimisée:")
print(f"   Exemples: {MAX_EXAMPLES}")
print(f"   Max length: {MAX_LENGTH}")
print(f"   Batch size: {BATCH_SIZE}")
print(f"   Gradient accumulation: {GRADIENT_ACCUM}")
print(f"   Batch effectif: {BATCH_SIZE * GRADIENT_ACCUM}")
print(f"   LoRA rank: {LORA_R}")

# Vérifier les données
data_path = Path(DATA_FILE)
if not data_path.exists():
    print(f"❌ Données non trouvées: {DATA_FILE}")
    exit(1)

print(f"\n📊 Utilisation de: {DATA_FILE}")
print(f"   Taille: {data_path.stat().st_size / (1024*1024):.1f} Mo")

reponse = input("\nVoulez-vous continuer? (oui/non): ").strip().lower()
if reponse not in ['oui', 'o', 'yes', 'y']:
    print("Annulé.")
    exit(0)

try:
    print("\n📥 Chargement du tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained("models/checkpoint-5")
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.pad_token_id = tokenizer.eos_token_id
    tokenizer.padding_side = "right"
    
    print("\n📥 Chargement du modèle...")
    model = AutoModelForCausalLM.from_pretrained(
        "models/checkpoint-5",
        torch_dtype=torch.float32,
        low_cpu_mem_usage=True,
    )
    print("   ✅ Modèle chargé")
    
    print("\n⚙️ Configuration LoRA (optimisée)...")
    lora_config = LoraConfig(
        r=LORA_R,                    # ← 4 au lieu de 8
        lora_alpha=8,                # ← Réduit
        target_modules=["q_proj", "v_proj"],  # Moins de modules = plus rapide
        lora_dropout=0.1,
        bias="none",
        task_type=TaskType.CAUSAL_LM,
    )
    
    model = get_peft_model(model, lora_config)
    
    # Calculer le nombre de paramètres entraînables
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"   Paramètres entraînables: {trainable_params:,} ({trainable_params/1e6:.1f}M)")
    
    print("\n📚 Chargement des données...")
    
    # Charger UNIQUEMENT les exemples nécessaires
    texts = []
    with open(data_path, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if i >= MAX_EXAMPLES:
                break
            try:
                data = json.loads(line)
                text = data.get("text", "")
                
                if not text:
                    instruction = data.get("instruction", "")
                    output = data.get("output", "")
                    if instruction and output:
                        text = f"### Instruction:\n{instruction}\n\n### Response:\n{output}"
                
                # Filtrer les textes trop longs ou trop courts
                if text and 50 < len(text) < 2000:
                    texts.append({"text": text})
                    
            except Exception as e:
                continue
    
    print(f"   ✅ {len(texts)} exemples chargés")
    
    if len(texts) < 10:
        print("   ❌ Pas assez d'exemples!")
        exit(1)
    
    # Créer le dataset
    dataset = Dataset.from_list(texts)
    
    # Split train/val
    dataset = dataset.shuffle(seed=42)
    split = int(len(dataset) * 0.9)
    train_dataset = dataset.select(range(split))
    val_dataset = dataset.select(range(split, len(dataset)))
    print(f"   Train: {len(train_dataset)} | Val: {len(val_dataset)}")
    
    # Tokenisation
    print("\n🔄 Tokenisation...")
    
    def tokenize_function(examples):
        return tokenizer(
            examples["text"],
            truncation=True,
            padding="max_length",
            max_length=MAX_LENGTH,
            return_tensors=None,
        )
    
    print("   Tokenisation du train...")
    train_dataset = train_dataset.map(
        tokenize_function, 
        batched=True,
        remove_columns=["text"],
        desc="Tokenizing train"
    )
    
    print("   Tokenisation du val...")
    val_dataset = val_dataset.map(
        tokenize_function, 
        batched=True,
        remove_columns=["text"],
        desc="Tokenizing val"
    )
    
    # Data collator
    data_collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer,
        mlm=False,
        pad_to_multiple_of=8,
    )
    
    # =============================================================
    # CONFIGURATION DE L'ENTRAÎNEMENT OPTIMISÉE
    # =============================================================
    steps_per_epoch = len(train_dataset) // (BATCH_SIZE * GRADIENT_ACCUM)
    temps_estime_min = steps_per_epoch * 0.6  # ~0.6 sec par step sur CPU
    
    print(f"\n📊 Statistiques d'entraînement:")
    print(f"   Steps par époque: {steps_per_epoch}")
    print(f"   Temps estimé: ~{temps_estime_min:.1f} minutes")
    
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        num_train_epochs=EPOCHS,
        per_device_train_batch_size=BATCH_SIZE,
        per_device_eval_batch_size=BATCH_SIZE,
        gradient_accumulation_steps=GRADIENT_ACCUM,
        learning_rate=LEARNING_RATE,
        warmup_steps=50,
        logging_steps=10,
        save_strategy="steps",
        save_steps=200,
        save_total_limit=2,
        eval_strategy="steps",
        eval_steps=200,
        fp16=False,
        report_to="none",
        dataloader_num_workers=0,
        remove_unused_columns=False,
        logging_dir=f"{OUTPUT_DIR}/logs",
    )
    
    # Créer le trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        data_collator=data_collator,
        tokenizer=tokenizer,
    )
    
    print("\n🚀 DÉMARRAGE DE L'ENTRAÎNEMENT...")
    print(f"   Batch effectif: {BATCH_SIZE * GRADIENT_ACCUM}")
    print(f"   Steps: {steps_per_epoch}")
    print(f"   Temps estimé: ~{temps_estime_min:.1f} minutes")
    print("\n   (Appuyez sur Ctrl+C pour interrompre)\n")
    
    debut = time.time()
    
    # Entraînement
    train_result = trainer.train()
    
    fin = time.time()
    temps_minutes = (fin - debut) / 60
    print(f"\n✅ Entraînement terminé en {temps_minutes:.1f} minutes")
    
    # Sauvegarde
    print("\n💾 Sauvegarde du modèle...")
    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)
    
    # Sauvegarde des métriques
    with open(f"{OUTPUT_DIR}/training_stats.json", 'w', encoding='utf-8') as f:
        json.dump({
            "loss": train_result.training_loss,
            "steps": train_result.global_step,
            "epochs": EPOCHS,
            "examples": len(train_dataset),
            "duration_minutes": temps_minutes,
            "config": {
                "max_examples": MAX_EXAMPLES,
                "max_length": MAX_LENGTH,
                "batch_size": BATCH_SIZE,
                "gradient_accumulation": GRADIENT_ACCUM,
                "lora_r": LORA_R
            }
        }, f, indent=2)
    
    print("\n" + "="*60)
    print("✅ FINE-TUNING TERMINÉ AVEC SUCCÈS !")
    print("="*60)
    print(f"📁 Modèle sauvegardé: {OUTPUT_DIR}")
    print(f"📊 Perte finale: {train_result.training_loss:.4f}")
    print(f"⏱️ Temps total: {temps_minutes:.1f} minutes")
    print("\n🎯 Pour utiliser le modèle dans SkillFlow:")
    print("   Modifier skillflow.py ligne 21:")
    print("   DOSSIER_MODELE = Path('models/skillflow-finetuned')")
    
except KeyboardInterrupt:
    print("\n\n⚠️ Entraînement interrompu par l'utilisateur.")
    if 'model' in locals():
        print("💾 Sauvegarde partielle...")
        partial_dir = OUTPUT_DIR + "-partial"
        model.save_pretrained(partial_dir)
        tokenizer.save_pretrained(partial_dir)
        print(f"   Sauvegardé dans {partial_dir}")
        
except Exception as e:
    print(f"\n❌ ERREUR: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()