#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TEST SIMPLE DE PHI-3
"""

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

print("="*60)
print("🧪 TEST SIMPLE DE PHI-3")
print("="*60)

model_name = "microsoft/Phi-3-mini-4k-instruct"

print(f"\n🔄 Téléchargement de {model_name}...")

try:
    # Charger le tokenizer
    tokenizer = AutoTokenizer.from_pretrained(
        model_name, 
        trust_remote_code=True
    )
    print("✅ Tokenizer chargé")

    # Charger le modèle (sans quantization pour tester)
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.float32,
        device_map="auto",
        trust_remote_code=True,
        low_cpu_mem_usage=True
    )
    print("✅ Modèle chargé!")

    # Test simple
    prompt = "Génère un plan Python"
    inputs = tokenizer(prompt, return_tensors="pt")
    
    with torch.no_grad():
        outputs = model.generate(**inputs, max_new_tokens=50)
    
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    print(f"\n📝 Test: {prompt}")
    print(f"🤖 Réponse: {response}")

except Exception as e:
    print(f"❌ Erreur: {e}")