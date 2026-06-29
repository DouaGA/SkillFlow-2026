#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TEST RAPIDE POUR L'ASSISTANT DE FORMATION
Test simple sans unittest
"""

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from pathlib import Path
import time

def test_quick():
    """Test rapide du modèle"""
    
    print("\n" + "="*60)
    print("🚀 TEST RAPIDE - ASSISTANT FORMATION")
    print("="*60)
    
    # 1. Vérifier le modèle
    model_path = Path.cwd() / "models" / "tinyllama-formation-final"
    print(f"\n📁 Modèle: {model_path}")
    
    if not model_path.exists():
        print("❌ Modèle non trouvé!")
        return False
    
    # 2. Charger le modèle
    print("\n🔄 Chargement du modèle...")
    try:
        tokenizer = AutoTokenizer.from_pretrained(str(model_path))
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        
        model = AutoModelForCausalLM.from_pretrained(
            str(model_path),
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            device_map="auto"
        )
        model.eval()
        print("✅ Modèle chargé avec succès!")
        
    except Exception as e:
        print(f"❌ Erreur chargement: {e}")
        return False
    
    # 3. Informations système
    print(f"\n💻 Device: {model.device}")
    print(f"🎮 CUDA disponible: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
        print(f"   Mémoire: {torch.cuda.memory_allocated()/1024**3:.2f} GB")
    
    # 4. Tester quelques prompts
    test_prompts = [
        "Génère un objectif de formation Python",
        "Crée un exercice simple sur les variables",
        "Quels sont les prérequis pour Java ?"
    ]
    
    print("\n📝 TESTS DE GÉNÉRATION:")
    
    for i, prompt in enumerate(test_prompts, 1):
        print(f"\n  Test {i}: '{prompt}'")
        
        try:
            # Tokeniser
            inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=128)
            inputs = {k: v.to(model.device) for k, v in inputs.items()}
            
            # Générer
            start_time = time.time()
            
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=50,
                    temperature=0.7,
                    do_sample=True,
                    top_p=0.9,
                    pad_token_id=tokenizer.pad_token_id
                )
            
            end_time = time.time()
            
            # Décoder
            response = tokenizer.decode(outputs[0], skip_special_tokens=True)
            response = response[len(prompt):].strip()
            
            print(f"  ✅ Réponse ({end_time-start_time:.2f}s)")
            print(f"  📝 Extrait: {response[:100]}...")
            
        except Exception as e:
            print(f"  ❌ Erreur: {e}")
    
    # 5. Test de température
    print("\n🌡️ TEST DE TEMPÉRATURE:")
    prompt = "Génère un exercice Python"
    
    for temp in [0.3, 0.7, 1.2]:
        print(f"\n  Température = {temp}")
        
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=128)
        inputs = {k: v.to(model.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=30,
                temperature=temp,
                do_sample=True,
                pad_token_id=tokenizer.pad_token_id
            )
        
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        response = response[len(prompt):].strip()
        print(f"  📝 {response[:80]}...")
    
    print("\n" + "="*60)
    print("✅ TEST RAPIDE TERMINÉ")
    print("="*60)
    
    return True

if __name__ == "__main__":
    test_quick()