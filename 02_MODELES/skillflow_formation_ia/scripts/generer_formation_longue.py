#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
GÉNÉRATEUR DE FORMATIONS LONGUES (30+ pages)
Pipeline multi-chapitres pour contourner la limite de 2048 tokens
"""

import json
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

def charger_modele():
    """Charge le modèle LLaMA local"""
    dossier_modele = Path("models/checkpoint-5")
    tokenizer = AutoTokenizer.from_pretrained(str(dossier_modele))
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    modele = AutoModelForCausalLM.from_pretrained(str(dossier_modele))
    modele.eval()
    return tokenizer, modele

def generer_chapitre(tokenizer, modele, chapitre_data, sujet):
    """Génère un chapitre complet avec le modèle"""
    
    prompt = f"""Tu es un expert pédagogique en {sujet}. 
Rédige un chapitre de formation professionnelle.

Titre du chapitre : {chapitre_data['titre']}

Sections à couvrir :
"""
    for section in chapitre_data['sections']:
        prompt += f"- {section['titre']}\n"
    
    prompt += f"""
Contenu à intégrer :
- Concepts clés : {', '.join(chapitre_data.get('concepts_cles', []))}
- Objectifs : {', '.join(chapitre_data.get('objectifs', []))}
- Exercices : {len(chapitre_data.get('exercices', []))} exercices

Rédige un chapitre complet, structuré, avec :
- Une introduction (3-5 phrases)
- Chaque section développée (5-10 phrases)
- Des exemples concrets
- Un résumé final
- Les exercices avec leurs solutions

Chapitre :
"""
    
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
    with torch.no_grad():
        outputs = modele.generate(
            **inputs,
            max_new_tokens=1500,
            temperature=0.7,
            do_sample=True,
            top_p=0.9,
            repetition_penalty=1.15,
            pad_token_id=tokenizer.pad_token_id,
        )
    return tokenizer.decode(outputs[0], skip_special_tokens=True)

def generer_formation_complete(sujet, template_path):
    """Génère une formation complète chapitre par chapitre"""
    
    # Charger le template
    with open(template_path, 'r', encoding='utf-8') as f:
        template = json.load(f)
    
    # Charger le modèle
    print("🔄 Chargement du modèle...")
    tokenizer, modele = charger_modele()
    
    # Générer chaque chapitre
    formation_complete = []
    for i, chapitre in enumerate(template['chapitres'], 1):
        print(f"📝 Génération du chapitre {i}...")
        chapitre_genere = generer_chapitre(tokenizer, modele, chapitre, sujet)
        formation_complete.append({
            "numero": i,
            "titre": chapitre['titre'],
            "contenu": chapitre_genere
        })
    
    # Sauvegarder
    output_path = Path(f"data/01_processed/formations_longues/{sujet}.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({
            "sujet": sujet,
            "titre": template['titre'],
            "description": template['description'],
            "chapitres": formation_complete,
            "quiz": template['quiz'],
            "plan_jours": template['plan_jours']
        }, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Formation sauvegardée: {output_path}")
    return formation_complete

if __name__ == "__main__":
    generer_formation_complete("boulangerie", "data/00_raw/formations_ia/boulangerie.json")