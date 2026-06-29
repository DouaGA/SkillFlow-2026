#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PRÉPARATION FINALE DU MODÈLE - VERSION SIMPLE
Utilise formation_python_exemple.pdf comme référence
"""

import json
import torch
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM
from torch.utils.data import Dataset, DataLoader

print("="*60)
print("🎯 PRÉPARATION FINALE DU MODÈLE")
print("="*60)

# Configuration
CHEMIN_MODELE = Path("models/checkpoint-4")
CHEMIN_SORTIE = Path("models/checkpoint-5")
CHEMIN_EXEMPLE = Path("data/00_raw/formations_entreprise/formation_python_exemple.pdf")

# 1. Extraire le texte de l'exemple
print("\n📖 Extraction de l'exemple...")

def extraire_pdf(chemin):
    try:
        import pypdf
        reader = pypdf.PdfReader(str(chemin))
        texte = []
        for page in reader.pages:
            if page_text := page.extract_text():
                texte.append(page_text)
        return "\n".join(texte)
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return ""

contenu_exemple = extraire_pdf(CHEMIN_EXEMPLE)
print(f"✅ {len(contenu_exemple)} caractères extraits")
print(f"📄 Environ {len(contenu_exemple)//2000} pages")

# 2. Créer le dataset avec CE SEUL exemple
print("\n📚 Création du dataset...")

prompts = [
    "Génère une formation complète et détaillée sur Python niveau intermédiaire sur 7 jours.\nFORMATION:",
    "Crée un cours professionnel sur Python avec objectifs, chapitres et exercices.\nCOURS:",
    "Développe une formation Python de 7 jours avec tous les détails.\nFORMATION COMPLÈTE:",
    "Élabore un programme de formation Python niveau intermédiaire sur 7 jours.\nPROGRAMME:",
]

textes = [prompt + " " + contenu_exemple for prompt in prompts]

# 3. Tokeniser
print("\n🔄 Tokenisation...")

tokenizer = AutoTokenizer.from_pretrained(str(CHEMIN_MODELE))
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

encodings = tokenizer(
    textes,
    truncation=True,
    padding="max_length",
    max_length=1024,
    return_tensors="pt"
)

# Créer les labels (copie de input_ids avec -100 pour padding)
labels = encodings["input_ids"].clone()
labels[labels == tokenizer.pad_token_id] = -100

class SimpleDataset(Dataset):
    def __init__(self, encodings, labels):
        self.input_ids = encodings["input_ids"]
        self.attention_mask = encodings["attention_mask"]
        self.labels = labels
    
    def __len__(self):
        return len(self.input_ids)
    
    def __getitem__(self, idx):
        return {
            "input_ids": self.input_ids[idx],
            "attention_mask": self.attention_mask[idx],
            "labels": self.labels[idx],
        }

dataset = SimpleDataset(encodings, labels)
loader = DataLoader(dataset, batch_size=1, shuffle=True)

print(f"✅ Dataset créé: {len(dataset)} exemples")

# 4. Charger le modèle
print("\n🤖 Chargement du modèle...")

model = AutoModelForCausalLM.from_pretrained(
    str(CHEMIN_MODELE),
    torch_dtype=torch.float32,
    low_cpu_mem_usage=True
)

# 5. Fine-tuning RAPIDE
print("\n🚀 Fine-tuning (5-10 minutes)...")

optimizer = torch.optim.AdamW(model.parameters(), lr=1e-5)

for epoch in range(5):
    total_loss = 0
    for batch in loader:
        optimizer.zero_grad()
        outputs = model(**batch)
        loss = outputs.loss
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
    
    print(f"  Époque {epoch+1}/5 - Loss: {total_loss:.4f}")

# 6. Sauvegarder
print("\n💾 Sauvegarde...")

CHEMIN_SORTIE.mkdir(parents=True, exist_ok=True)
model.save_pretrained(CHEMIN_SORTIE)
tokenizer.save_pretrained(CHEMIN_SORTIE)

print(f"✅ Modèle sauvegardé dans {CHEMIN_SORTIE}")

# 7. Test rapide
print("\n🧪 Test rapide...")

model.eval()
prompt_test = "Génère une formation complète et détaillée sur Java niveau intermédiaire sur 7 jours.\nFORMATION:"

inputs = tokenizer(prompt_test, return_tensors="pt")
with torch.no_grad():
    outputs = model.generate(
        **inputs,
        max_new_tokens=500,
        temperature=0.7,
        do_sample=True,
        pad_token_id=tokenizer.eos_token_id
    )

reponse = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(f"\n📝 Résultat:")
print(reponse[:1000])  # Affiche les 1000 premiers caractères

print("\n" + "="*60)
print("✅ PRÉPARATION TERMINÉE!")
print(f"📁 Utilise maintenant: {CHEMIN_SORTIE} dans app.py")
print("="*60)