#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FINE-TUNING TINYLLAMA - VERSION CORRIGÉE
Avec gestion correcte des devices
"""

# ============================================
# IMPORTS
# ============================================
import torch
import sys
from pathlib import Path
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from datasets import Dataset

print("="*60)
print("🎯 FINE-TUNING TINYLLAMA - VERSION CORRIGÉE")
print("="*60)

# ============================================
# 1. CONFIGURATION
# ============================================
print("\n📦 ÉTAPE 1: Configuration")
print("-" * 40)

project_root = Path.cwd()
model_path = project_root / "models" / "tinyllama-formation-final"
data_path = project_root / "data" / "02_tokenized" / "train.pt"
tokenizer_path = project_root / "output" / "tokenizer" / "darija_tokenizer.model"

model_path.mkdir(parents=True, exist_ok=True)
print(f"📁 Modèle sera sauvegardé dans: {model_path}")

# ============================================
# 2. DONNÉES
# ============================================
print("\n📊 ÉTAPE 2: Chargement des données")
print("-" * 40)

sys.path.append(str(project_root))
from minbpe import RegexTokenizer

# Tokenizer personnalisé
tokenizer_custom = RegexTokenizer()
tokenizer_custom.load(model_file=str(tokenizer_path))
print(f"✅ Tokenizer personnalisé chargé: {len(tokenizer_custom.vocab)} tokens")

# Charger les données
data_tensor = torch.load(data_path, map_location="cpu")  # Forcer CPU pour éviter les problèmes
print(f"✅ Données chargées: {data_tensor.shape}")

# Convertir en texte
texts = []
for seq in data_tensor:
    text = tokenizer_custom.decode(seq.tolist())
    texts.append(text)

dataset = Dataset.from_dict({"text": texts})
print(f"✅ Dataset créé: {len(dataset)} exemples")

# ============================================
# 3. MODÈLE
# ============================================
print("\n🤖 ÉTAPE 3: Chargement du modèle")
print("-" * 40)

model_name = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
print(f"🔄 Chargement de {model_name}...")

# Tokenizer HuggingFace
tokenizer = AutoTokenizer.from_pretrained(model_name)
tokenizer.pad_token = tokenizer.eos_token
print("✅ Tokenizer HF chargé")

# Modèle - FORCER LE CHARGEMENT SUR CPU D'ABORD
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype=torch.float16,
    device_map="cpu",  # Commencer sur CPU
    low_cpu_mem_usage=True
)

# Déplacer sur GPU si disponible
if torch.cuda.is_available():
    model = model.to("cuda")
    print("✅ Modèle déplacé sur GPU")
else:
    print("⚠️ GPU non disponible, utilisation CPU (sera très lent)")

print(f"✅ Modèle chargé! {sum(p.numel() for p in model.parameters())/1e6:.1f}M paramètres")

# ============================================
# 4. LORA
# ============================================
print("\n🔧 ÉTAPE 4: Configuration LoRA")
print("-" * 40)

# Préparer le modèle pour LoRA
model = prepare_model_for_kbit_training(model)

lora_config = LoraConfig(
    r=8,
    lora_alpha=16,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_dropout=0.1,
    bias="none",
    task_type="CAUSAL_LM"
)

model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

# ============================================
# 5. TOKENIZATION
# ============================================
print("\n🔤 ÉTAPE 5: Tokenization des données")
print("-" * 40)

def tokenize_function(examples):
    return tokenizer(
        examples["text"],
        truncation=True,
        padding="max_length",
        max_length=256,  # Réduire pour économiser la mémoire
        return_tensors="pt"
    )

tokenized_dataset = dataset.map(tokenize_function, batched=True, remove_columns=["text"])
print(f"✅ Dataset tokenizé: {len(tokenized_dataset)} exemples")

# Data collator
data_collator = DataCollatorForLanguageModeling(
    tokenizer=tokenizer,
    mlm=False,
)

# ============================================
# 6. TRAINING
# ============================================
print("\n🚀 ÉTAPE 6: Lancement du fine-tuning")
print("-" * 40)

training_args = TrainingArguments(
    output_dir=str(model_path),
    num_train_epochs=1,  # 1 époque pour tester
    per_device_train_batch_size=1,
    gradient_accumulation_steps=2,
    warmup_steps=10,
    logging_steps=5,
    save_strategy="epoch",
    learning_rate=2e-4,
    fp16=torch.cuda.is_available(),  # FP16 seulement si GPU
    report_to="none",
    save_total_limit=1,
    remove_unused_columns=False,
    dataloader_pin_memory=False,  # Éviter les problèmes de mémoire
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset,
    data_collator=data_collator,
)

print("⏳ Entraînement en cours...")
trainer.train()

# ============================================
# 7. SAUVEGARDE
# ============================================
print("\n💾 ÉTAPE 7: Sauvegarde")
print("-" * 40)

model.save_pretrained(str(model_path))
tokenizer.save_pretrained(str(model_path))
print(f"✅ Modèle sauvegardé dans: {model_path}")

# ============================================
# 8. TEST
# ============================================
print("\n🧪 ÉTAPE 8: Test")
print("-" * 40)

model.eval()
prompt = "Génère un plan de formation Python"
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

with torch.no_grad():
    outputs = model.generate(
        **inputs,
        max_new_tokens=50,
        temperature=0.7,
        do_sample=True,
        pad_token_id=tokenizer.eos_token_id
    )

response = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(f"\n📝 Prompt: {prompt}")
print(f"🤖 Réponse: {response}")

print("\n" + "="*60)
print("✅ FINE-TUNING TERMINÉ!")
print("="*60)