#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SCRIPT DE FINE-TUNING PHI-3 SUR TES DONNÉES
Version corrigée - SANS use_auth_token
"""

import torch
import json
import sys
from pathlib import Path
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    BitsAndBytesConfig
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTTrainer
from datasets import Dataset

print("="*60)
print("🎯 FINE-TUNING PHI-3 POUR FORMATIONS")
print("="*60)

# ============================================
# 1. CONFIGURATION
# ============================================
print("\n📦 ÉTAPE 1: Configuration")
print("-" * 40)

# Chemins
project_root = Path.cwd()
model_path = project_root / "models" / "phi3-formation-final"
data_path = project_root / "data" / "02_tokenized" / "train.pt"
tokenizer_path = project_root / "output" / "tokenizer" / "darija_tokenizer.model"

# Créer les dossiers
model_path.mkdir(parents=True, exist_ok=True)

print(f"📁 Modèle sera sauvegardé dans: {model_path}")
print(f"📁 Données: {data_path}")

# Vérifier que les fichiers existent
if not data_path.exists():
    print(f"❌ Fichier non trouvé: {data_path}")
    print("   Exécute d'abord le script create_tokenizer.py")
    sys.exit(1)

if not tokenizer_path.exists():
    print(f"❌ Fichier tokenizer non trouvé: {tokenizer_path}")
    print("   Exécute d'abord le script create_tokenizer.py")
    sys.exit(1)

# ============================================
# 2. CHARGEMENT DU TOKENIZER
# ============================================
print("\n🔤 ÉTAPE 2: Chargement du tokenizer")
print("-" * 40)

# Ajouter le chemin pour minbpe
sys.path.append(str(project_root))

try:
    from minbpe import RegexTokenizer
    tokenizer_custom = RegexTokenizer()
    tokenizer_custom.load(model_file=str(tokenizer_path))
    print(f"✅ Tokenizer chargé: {len(tokenizer_custom.vocab)} tokens")
except Exception as e:
    print(f"❌ Erreur chargement tokenizer: {e}")
    sys.exit(1)

# ============================================
# 3. CHARGEMENT DES DONNÉES
# ============================================
print("\n📊 ÉTAPE 3: Chargement des données")
print("-" * 40)

# Charger les données tokenizées
data_tensor = torch.load(data_path)
print(f"✅ Données chargées: {data_tensor.shape}")

# Convertir en format texte pour le training
texts = []
for i, seq in enumerate(data_tensor):
    # Décoder les tokens
    text = tokenizer_custom.decode(seq.tolist())
    texts.append(text)
    if i < 3:
        print(f"\n📝 Exemple {i+1}:")
        print(f"   {text[:100]}...")

dataset = Dataset.from_dict({"text": texts})
print(f"\n✅ Dataset créé: {len(dataset)} exemples")

# ============================================
# 4. CHARGEMENT DE PHI-3
# ============================================
print("\n🤖 ÉTAPE 4: Chargement de Phi-3")
print("-" * 40)

# Configuration pour la quantification 4-bit
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_use_double_quant=True
)

# Charger le modèle - VERSION CORRIGÉE
model_name = "microsoft/Phi-3-mini-4k-instruct"
print(f"🔄 Téléchargement de {model_name}...")
print("⏳ Cela peut prendre quelques minutes...")

try:
    # Sans use_auth_token
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True
    )
    
    tokenizer_hf = AutoTokenizer.from_pretrained(
        model_name, 
        trust_remote_code=True
    )
    tokenizer_hf.pad_token = tokenizer_hf.eos_token
    
    print(f"✅ Modèle chargé!")
    print(f"📊 Paramètres: {sum(p.numel() for p in model.parameters())/1e6:.1f}M")
    
except Exception as e:
    print(f"❌ Erreur chargement modèle: {e}")
    print("\n🔧 Solutions:")
    print("   1. pip install --upgrade transformers")
    print("   2. pip install huggingface-hub")
    print("   3. Vérifie ta connexion")
    sys.exit(1)

# ============================================
# 5. CONFIGURATION LORA
# ============================================
print("\n🔧 ÉTAPE 5: Configuration LoRA")
print("-" * 40)

lora_config = LoraConfig(
    r=8,
    lora_alpha=16,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_dropout=0.1,
    bias="none",
    task_type="CAUSAL_LM"
)

model = prepare_model_for_kbit_training(model)
model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

# ============================================
# 6. CONFIGURATION DE L'ENTRAÎNEMENT
# ============================================
print("\n⚙️ ÉTAPE 6: Configuration de l'entraînement")
print("-" * 40)

training_args = TrainingArguments(
    output_dir=str(model_path),
    num_train_epochs=1,
    per_device_train_batch_size=1,
    gradient_accumulation_steps=4,
    warmup_steps=50,
    logging_steps=10,
    save_strategy="epoch",
    learning_rate=2e-4,
    fp16=True,
    report_to="none",
    save_total_limit=2,
    remove_unused_columns=False,
)

trainer = SFTTrainer(
    model=model,
    args=training_args,
    train_dataset=dataset,
    tokenizer=tokenizer_hf,
    max_seq_length=1024,
    dataset_text_field="text",
)

# ============================================
# 7. LANCEMENT DE L'ENTRAÎNEMENT
# ============================================
print("\n🚀 ÉTAPE 7: Lancement du fine-tuning")
print("-" * 40)
print("⏳ Cela peut prendre 30-60 minutes...")

try:
    trainer.train()
    print("✅ Fine-tuning terminé!")
except Exception as e:
    print(f"❌ Erreur: {e}")
    sys.exit(1)

# ============================================
# 8. SAUVEGARDE
# ============================================
print("\n💾 ÉTAPE 8: Sauvegarde du modèle")
print("-" * 40)

model.save_pretrained(str(model_path))
tokenizer_hf.save_pretrained(str(model_path))

print(f"✅ Modèle sauvegardé dans: {model_path}")

# ============================================
# 9. TEST RAPIDE
# ============================================
print("\n🧪 ÉTAPE 9: Test rapide")
print("-" * 40)

def generate_response(prompt):
    inputs = tokenizer_hf(f"<|user|>\n{prompt}\n<|assistant|>\n", return_tensors="pt")
    inputs = {k: v.to(model.device) for k, v in inputs.items()}
    
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=100,
            temperature=0.7,
            do_sample=True,
            top_p=0.9,
            pad_token_id=tokenizer_hf.eos_token_id
        )
    
    response = tokenizer_hf.decode(outputs[0], skip_special_tokens=True)
    return response.split("<|assistant|>")[-1].strip()

test_prompt = "Génère un plan de formation Python"
print(f"\n📝 Test: {test_prompt}")
print(f"🤖 Réponse: {generate_response(test_prompt)}")

print("\n" + "="*60)
print("🎯 FINE-TUNING TERMINÉ!")
print("="*60)