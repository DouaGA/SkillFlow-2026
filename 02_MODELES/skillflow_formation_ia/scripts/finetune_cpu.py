#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKILLFLOW - FINE-TUNING SUR CPU (OPTIMISÉ)
Parfait pour PC sans GPU
"""

import json
import time
from pathlib import Path

print("="*60)
print("SKILLFLOW - FINE-TUNING SUR CPU")
print("="*60)

# Vérifier les données
data_file = Path("data/01_processed/final_training_data.jsonl")
if not data_file.exists():
    print("❌ Données non trouvées. Lance d'abord: python scripts/merge_all_data.py")
    exit(1)

# Compter les exemples
with open(data_file, 'r', encoding='utf-8') as f:
    nb = sum(1 for _ in f)
print(f"✅ {nb} exemples de formation")

print("\n⚠️ ATTENTION: Fine-tuning sur CPU = TRÈS LENT")
print(f"   Temps estimé: {nb / 100:.0f} minutes à {nb / 50:.0f} minutes")
print("   (soit plusieurs heures)")
print("\n   Si c'est trop long, utilise Google Colab (gratuit)")
print("   Ou réduis le nombre d'exemples avec la ligne commentée\n")

# Demander confirmation
reponse = input("Voulez-vous continuer ? (oui/non): ")
if reponse.lower() != "oui":
    print("Annulé")
    exit(0)

try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
    from peft import LoraConfig, get_peft_model
    from trl import SFTTrainer
    from datasets import load_dataset
    
    print("\n📊 Chargement du dataset...")
    # OPTION: Réduire le nombre d'exemples pour un test rapide
    dataset = load_dataset("json", data_files={
        "train": "data/01_processed/final_training_data.jsonl",
    })
    
    # Pour un test rapide, ne prendre que 100 exemples
    # dataset["train"] = dataset["train"].select(range(100))
    print(f"   Train: {len(dataset['train'])} exemples")
    
    print("\n📥 Chargement du tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained("models/checkpoint-5")
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    
    print("\n📥 Chargement du modèle (cela peut prendre 2-3 min)...")
    model = AutoModelForCausalLM.from_pretrained(
        "models/checkpoint-5",
        torch_dtype=torch.float32,  # CPU utilise float32
        device_map="cpu",            # Forcer CPU
        low_cpu_mem_usage=True
    )
    
    print("\n⚙️ Configuration LoRA (paramètres réduits pour CPU)...")
    lora_config = LoraConfig(
        r=8,                        # Rang plus petit = plus rapide
        lora_alpha=16,
        target_modules=["q_proj", "v_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )
    
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()
    
    print("\n🎯 Configuration de l'entraînement (optimisée CPU)...")
    training_args = TrainingArguments(
        output_dir="models/skillflow-finetuned",
        num_train_epochs=1,                    # 1 époque seulement
        per_device_train_batch_size=1,         # Batch size 1 pour CPU
        gradient_accumulation_steps=8,         # Accumuler pour compenser
        learning_rate=2e-4,
        warmup_ratio=0.03,
        logging_steps=10,
        save_strategy="steps",
        save_steps=100,
        save_total_limit=1,
        fp16=False,                            # CPU = pas de FP16
        report_to="none",
        dataloader_num_workers=0,              # Éviter les problèmes CPU
    )
    
    print("\n🏋️ Création du trainer...")
    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=dataset["train"],
        dataset_text_field="text",
        max_seq_length=256,                    # Réduire la longueur pour CPU
    )
    
    print("\n🚀 DÉMARRAGE DE L'ENTRAÎNEMENT...")
    print("⏱️ Attends patiemment... (peut prendre plusieurs heures)")
    
    debut = time.time()
    trainer.train()
    fin = time.time()
    
    print(f"\n✅ Entraînement terminé en {(fin-debut)/60:.1f} minutes")
    
    print("\n💾 Sauvegarde du modèle...")
    trainer.save_model("models/skillflow-finetuned")
    tokenizer.save_pretrained("models/skillflow-finetuned")
    
    print("\n" + "="*60)
    print("✅ FINE-TUNING TERMINÉ AVEC SUCCÈS !")
    print("="*60)
    print("📁 Modèle sauvegardé: models/skillflow-finetuned")
    
except Exception as e:
    print(f"\n❌ ERREUR: {e}")
    import traceback
    traceback.print_exc()