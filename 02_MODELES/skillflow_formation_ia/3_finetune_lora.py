#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKILLFLOW - FINE-TUNING LORA
==============================
Lance le fine-tuning de ton modele avec les donnees preparees.

Prerequis:
    pip install transformers peft trl accelerate bitsandbytes datasets

Usage:
    python 3_finetune_lora.py

Duree estimee:
    GPU T4 (Colab gratuit) : ~4-6 heures
    GPU A100 (Colab Pro)   : ~1-2 heures
    CPU seulement          : TROP LONG (ne pas faire)

Resultat:
    models/skillflow-finetuned/  (nouveau checkpoint pret)
"""

import os
import json
from pathlib import Path

# ---------------------------------------------------------------------------
# CONFIGURATION - Modifier selon tes besoins
# ---------------------------------------------------------------------------

CONFIG = {
    # Modele de base (ton checkpoint actuel)
    "base_model": "models/checkpoint-5",

    # Donnees d'entrainement (produites par 2_merge_datasets.py)
    "train_data": "data/01_processed/final_training_data.jsonl",
    "val_data":   "data/01_processed/final_validation_data.jsonl",

    # Sortie du nouveau modele fine-tune
    "output_dir": "models/skillflow-finetuned",

    # Hyperparametres LoRA
    "lora_r": 16,           # Rang LoRA (16 = bon equilibre qualite/vitesse)
    "lora_alpha": 32,       # Alpha (generalement 2x lora_r)
    "lora_dropout": 0.05,

    # Entrainement
    "epochs": 3,
    "batch_size": 4,        # Reduire a 2 si manque de RAM GPU
    "gradient_accumulation": 4,
    "learning_rate": 2e-4,
    "max_seq_length": 512,  # Reduire a 256 si manque de memoire
    "warmup_ratio": 0.03,

    # Precision (bfloat16 si GPU Ampere+, sinon float16)
    "fp16": True,
    "bf16": False,
}


def check_requirements():
    """Verifie que les librairies sont installees."""
    missing = []
    for lib in ['transformers', 'peft', 'trl', 'accelerate', 'datasets']:
        try:
            __import__(lib)
        except ImportError:
            missing.append(lib)

    if missing:
        print(f"\nLIBRAIRIES MANQUANTES : {', '.join(missing)}")
        print("Installer avec :")
        print(f"  pip install {' '.join(missing)}")
        return False
    return True


def check_gpu():
    """Verifie la disponibilite du GPU."""
    try:
        import torch
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            vram = torch.cuda.get_device_properties(0).total_memory / 1e9
            print(f"GPU detecte : {gpu_name} ({vram:.1f} GB VRAM)")
            if vram < 8:
                print("ATTENTION : < 8 GB VRAM. Reduire batch_size a 2 et max_seq_length a 256")
            return True
        else:
            print("Pas de GPU detecte.")
            print("Options :")
            print("  1. Google Colab (gratuit) : https://colab.research.google.com")
            print("  2. Kaggle Notebooks (gratuit) : https://www.kaggle.com/code")
            print("  3. RunPod.io (payant ~$0.5/h)")
            return False
    except ImportError:
        print("PyTorch non installe : pip install torch")
        return False


def print_colab_instructions():
    """Affiche les instructions pour utiliser Google Colab."""
    print("""
=====================================
UTILISER GOOGLE COLAB (GRATUIT)
=====================================

1. Va sur https://colab.research.google.com
2. Cree un nouveau notebook
3. Menu : Runtime > Change runtime type > GPU (T4)
4. Colle et execute ce code dans une cellule :

!pip install transformers peft trl accelerate bitsandbytes datasets

from google.colab import drive
drive.mount('/content/drive')

# Copier ton projet depuis Drive
import shutil
shutil.copytree('/content/drive/MyDrive/SkillFlow', '/content/skillflow')

import os
os.chdir('/content/skillflow')

!python 3_finetune_lora.py

5. Le modele final sera sauvegarde dans :
   /content/skillflow/models/skillflow-finetuned/

6. Pour copier vers Drive :
!cp -r /content/skillflow/models/skillflow-finetuned /content/drive/MyDrive/SkillFlow/models/

=====================================
""")


def run_finetuning():
    """Lance le fine-tuning LoRA."""
    if not check_requirements():
        return

    has_gpu = check_gpu()
    if not has_gpu:
        print_colab_instructions()
        return

    # Import apres verification
    import torch
    from transformers import (
        AutoModelForCausalLM,
        AutoTokenizer,
        TrainingArguments,
        DataCollatorForSeq2Seq,
    )
    from peft import LoraConfig, get_peft_model, TaskType
    from trl import SFTTrainer
    from datasets import load_dataset

    print("\nChargement du modele de base...")
    print(f"Source : {CONFIG['base_model']}")

    # Charger le tokenizer
    tokenizer = AutoTokenizer.from_pretrained(
        CONFIG['base_model'],
        trust_remote_code=True,
    )
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    # Charger le modele
    model = AutoModelForCausalLM.from_pretrained(
        CONFIG['base_model'],
        torch_dtype=torch.float16 if CONFIG['fp16'] else torch.float32,
        device_map="auto",
        trust_remote_code=True,
    )

    # Configurer LoRA
    print("\nConfiguration LoRA...")
    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=CONFIG['lora_r'],
        lora_alpha=CONFIG['lora_alpha'],
        lora_dropout=CONFIG['lora_dropout'],
        target_modules=[
            "q_proj", "k_proj", "v_proj", "o_proj",
            "gate_proj", "up_proj", "down_proj",
        ],
        bias="none",
        inference_mode=False,
    )

    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # Charger les donnees
    print("\nChargement des donnees...")
    data_files = {
        "train": CONFIG['train_data'],
        "validation": CONFIG['val_data'],
    }
    dataset = load_dataset("json", data_files=data_files)
    print(f"Train : {len(dataset['train'])} exemples")
    print(f"Val   : {len(dataset['validation'])} exemples")

    # Arguments d'entrainement
    training_args = TrainingArguments(
        output_dir=CONFIG['output_dir'],
        num_train_epochs=CONFIG['epochs'],
        per_device_train_batch_size=CONFIG['batch_size'],
        gradient_accumulation_steps=CONFIG['gradient_accumulation'],
        learning_rate=CONFIG['learning_rate'],
        fp16=CONFIG['fp16'],
        bf16=CONFIG['bf16'],
        warmup_ratio=CONFIG['warmup_ratio'],
        lr_scheduler_type="cosine",
        logging_steps=10,
        evaluation_strategy="steps",
        eval_steps=100,
        save_strategy="steps",
        save_steps=100,
        save_total_limit=3,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        report_to="none",  # Changer en "wandb" si utilise WandB
        run_name="skillflow-lora",
    )

    # Trainer SFT (Supervised Fine-Tuning)
    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=dataset["train"],
        eval_dataset=dataset["validation"],
        dataset_text_field="text",
        max_seq_length=CONFIG['max_seq_length'],
        args=training_args,
    )

    print("\n" + "="*50)
    print("LANCEMENT DU FINE-TUNING")
    print("="*50)
    print(f"Epochs       : {CONFIG['epochs']}")
    print(f"Batch size   : {CONFIG['batch_size']}")
    print(f"LR           : {CONFIG['learning_rate']}")
    print(f"Max seq len  : {CONFIG['max_seq_length']}")
    print(f"Sortie       : {CONFIG['output_dir']}")
    print("="*50)

    # Lancer l'entrainement
    trainer.train()

    # Sauvegarder le modele final
    print(f"\nSauvegarde dans : {CONFIG['output_dir']}")
    trainer.save_model(CONFIG['output_dir'])
    tokenizer.save_pretrained(CONFIG['output_dir'])

    # Sauvegarder la config pour retrouver le modele
    config_saved = {**CONFIG, "training_completed": True}
    with open(f"{CONFIG['output_dir']}/training_config.json", 'w') as f:
        json.dump(config_saved, f, indent=2)

    print("\n" + "="*50)
    print("FINE-TUNING TERMINE !")
    print(f"Nouveau modele : {CONFIG['output_dir']}")
    print("\nPour utiliser dans SkillFlow :")
    print(f"  Changer 'MODEL_PATH' dans app.py vers : {CONFIG['output_dir']}")
    print("="*50)


def generate_test(prompt="Explique les bases de Python"):
    """
    Teste rapidement le modele fine-tune sur un prompt.
    Lancer apres 3_finetune_lora.py pour verifier la qualite.
    """
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import PeftModel

    print(f"\nTest du modele avec : '{prompt}'")
    print("-"*40)

    base = AutoModelForCausalLM.from_pretrained(
        CONFIG['base_model'],
        torch_dtype=torch.float16,
        device_map="auto",
    )
    tokenizer = AutoTokenizer.from_pretrained(CONFIG['base_model'])

    model = PeftModel.from_pretrained(base, CONFIG['output_dir'])
    model.eval()

    full_prompt = f"### Instruction:\n{prompt}\n\n### Response:\n"
    inputs = tokenizer(full_prompt, return_tensors="pt").to(model.device)

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=500,
            temperature=0.7,
            do_sample=True,
            top_p=0.9,
            pad_token_id=tokenizer.eos_token_id,
        )

    response = tokenizer.decode(
        outputs[0][inputs['input_ids'].shape[1]:],
        skip_special_tokens=True
    )
    print(response)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "test":
        prompt = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "Explique les bases de Python"
        generate_test(prompt)
    else:
        run_finetuning()