#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKILLFLOW - TEST RAPIDE (100 exemples, ~10-15 min sur CPU)
"""

import json
import time
import torch  # ← AJOUT OBLIGATOIRE
from pathlib import Path

print("="*60)
print("SKILLFLOW - TEST RAPIDE (100 EXEMPLES)")
print("="*60)

# Vérifier les données
data_file = Path("data/01_processed/final_training_data.jsonl")
if not data_file.exists():
    print("❌ Données non trouvées")
    exit(1)

print("\n📊 Chargement des données (100 exemples seulement)...")

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
    from peft import LoraConfig, get_peft_model
    from trl import SFTTrainer
    from datasets import load_dataset
    
    # Charger seulement 100 exemples
    dataset = load_dataset("json", data_files={"train": str(data_file)})
    dataset["train"] = dataset["train"].select(range(100))
    print(f"   ✅ {len(dataset['train'])} exemples chargés")
    
    print("\n📥 Chargement du tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained("models/checkpoint-5")
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    
    print("\n📥 Chargement du modèle...")
    model = AutoModelForCausalLM.from_pretrained(
        "models/checkpoint-5",
        torch_dtype=torch.float32,
        device_map="cpu",
        low_cpu_mem_usage=True
    )
    print("   ✅ Modèle chargé")
    
    print("\n⚙️ Configuration LoRA...")
    lora_config = LoraConfig(
        r=8,
        lora_alpha=16,
        target_modules=["q_proj", "v_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()
    
    print("\n🎯 Configuration de l'entraînement...")
    training_args = TrainingArguments(
        output_dir="models/skillflow-finetuned-light",
        num_train_epochs=2,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        learning_rate=2e-4,
        warmup_ratio=0.03,
        logging_steps=5,
        save_strategy="steps",
        save_steps=50,
        save_total_limit=1,
        fp16=False,
        report_to="none",
        dataloader_num_workers=0,
    )
    
    print("\n🏋️ Création du trainer...")
    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=dataset["train"],
        dataset_text_field="text",
        max_seq_length=256,
    )
    
    print("\n🚀 DÉMARRAGE DE L'ENTRAÎNEMENT...")
    print("⏱️ Temps estimé: 10-15 minutes")
    print("")
    
    debut = time.time()
    trainer.train()
    fin = time.time()
    
    print(f"\n✅ Entraînement terminé en {(fin-debut)/60:.1f} minutes")
    
    print("\n💾 Sauvegarde...")
    trainer.save_model("models/skillflow-finetuned-light")
    tokenizer.save_pretrained("models/skillflow-finetuned-light")
    
    print("\n" + "="*60)
    print("✅ TEST TERMINÉ AVEC SUCCÈS !")
    print("="*60)
    print("📁 Modèle de test: models/skillflow-finetuned-light")
    print("\n🎯 Pour tester le modèle:")
    print("   from transformers import pipeline")
    print("   pipe = pipeline('text-generation', model='models/skillflow-finetuned-light')")
    print("   pipe('### Instruction:\\nExplique Python\\n\\n### Response:\\n')")
    
except Exception as e:
    print(f"\n❌ ERREUR: {e}")
    import traceback
    traceback.print_exc()