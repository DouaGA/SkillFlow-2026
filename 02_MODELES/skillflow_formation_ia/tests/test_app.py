#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SCRIPT DE TEST POUR L'APPLICATION DE FORMATION
Teste toutes les fonctionnalités de l'assistant
"""

import os
import sys
import unittest
import tempfile
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import streamlit as st

class TestFormationAssistant(unittest.TestCase):
    """Tests unitaires pour l'assistant de formation"""
    
    @classmethod
    def setUpClass(cls):
        """Configuration avant tous les tests"""
        print("\n" + "="*60)
        print("🧪 DÉBUT DES TESTS - ASSISTANT FORMATION")
        print("="*60)
        
        # Vérifier le modèle
        cls.model_path = Path.cwd() / "models" / "tinyllama-formation-final"
        if not cls.model_path.exists():
            print(f"⚠️ Modèle non trouvé dans {cls.model_path}")
            cls.model_available = False
        else:
            cls.model_available = True
            
        # Vérifier CUDA
        cls.cuda_available = torch.cuda.is_available()
        print(f"✅ CUDA disponible: {cls.cuda_available}")
    
    def test_01_environment(self):
        """Test 1: Vérification de l'environnement"""
        print("\n📋 Test 1: Environnement")
        
        # Vérifier Python
        self.assertTrue(sys.version_info.major >= 3)
        print("  ✅ Python 3+")
        
        # Vérifier PyTorch
        self.assertTrue(hasattr(torch, '__version__'))
        print(f"  ✅ PyTorch {torch.__version__}")
        
        # Vérifier les dossiers
        required_dirs = ['models', 'tests', 'data']
        for dir_name in required_dirs:
            dir_path = Path.cwd() / dir_name
            self.assertTrue(dir_path.exists() or dir_path.is_dir())
            print(f"  ✅ Dossier {dir_name}")
    
    def test_02_model_loading(self):
        """Test 2: Chargement du modèle"""
        print("\n📋 Test 2: Chargement du modèle")
        
        if not self.model_available:
            self.skipTest("Modèle non disponible")
        
        try:
            # Charger tokenizer
            tokenizer = AutoTokenizer.from_pretrained(str(self.model_path))
            self.assertIsNotNone(tokenizer)
            print("  ✅ Tokenizer chargé")
            
            # Configurer pad_token
            if tokenizer.pad_token is None:
                tokenizer.pad_token = tokenizer.eos_token
            print("  ✅ Tokenizer configuré")
            
            # Charger modèle
            model = AutoModelForCausalLM.from_pretrained(
                str(self.model_path),
                torch_dtype=torch.float16 if self.cuda_available else torch.float32,
                device_map="auto",
                low_cpu_mem_usage=True
            )
            self.assertIsNotNone(model)
            print("  ✅ Modèle chargé")
            
            # Vérifier le mode évaluation
            model.eval()
            self.assertFalse(model.training)
            print("  ✅ Mode évaluation")
            
        except Exception as e:
            self.fail(f"Erreur chargement: {e}")
    
    def test_03_tokenization(self):
        """Test 3: Tokenisation basique"""
        print("\n📋 Test 3: Tokenisation")
        
        if not self.model_available:
            self.skipTest("Modèle non disponible")
        
        tokenizer = AutoTokenizer.from_pretrained(str(self.model_path))
        
        test_prompts = [
            "Génère une formation Python",
            "Crée un exercice sur les boucles",
            "Objectifs d'une formation Java"
        ]
        
        for prompt in test_prompts:
            inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
            self.assertIn('input_ids', inputs)
            self.assertIn('attention_mask', inputs)
            print(f"  ✅ Tokenisation OK: '{prompt[:20]}...'")
    
    def test_04_generation_safety(self):
        """Test 4: Sécurité de génération"""
        print("\n📋 Test 4: Sécurité de génération")
        
        if not self.model_available:
            self.skipTest("Modèle non disponible")
        
        model = AutoModelForCausalLM.from_pretrained(
            str(self.model_path),
            device_map="auto"
        )
        tokenizer = AutoTokenizer.from_pretrained(str(self.model_path))
        
        # Test avec différents paramètres
        test_params = [
            (0.3, 50),   # Temp basse, court
            (0.7, 100),  # Temp moyenne, moyen
            (1.2, 150),  # Temp haute, long
        ]
        
        for temp, max_len in test_params:
            try:
                prompt = "Test de génération"
                inputs = tokenizer(prompt, return_tensors="pt")
                inputs = {k: v.to(model.device) for k, v in inputs.items()}
                
                with torch.no_grad():
                    outputs = model.generate(
                        **inputs,
                        max_new_tokens=max_len,
                        temperature=temp,
                        do_sample=True,
                        top_p=0.9,
                        top_k=50,
                        pad_token_id=tokenizer.pad_token_id or tokenizer.eos_token_id
                    )
                
                self.assertIsNotNone(outputs)
                print(f"  ✅ Génération OK (temp={temp}, max={max_len})")
                
            except Exception as e:
                self.fail(f"Erreur génération: {e}")
    
    def test_05_prompt_formats(self):
        """Test 5: Formats de prompts"""
        print("\n📋 Test 5: Formats de prompts")
        
        if not self.model_available:
            self.skipTest("Modèle non disponible")
        
        prompts = [
            "Génère un plan de formation Python sur 3 jours",
            "Crée des exercices sur les boucles avec solutions",
            "Évaluation pour formation Java niveau débutant",
            "Objectifs pédagogiques pour cours SQL",
            "Structure de formation React avec projets"
        ]
        
        tokenizer = AutoTokenizer.from_pretrained(str(self.model_path))
        
        for i, prompt in enumerate(prompts, 1):
            inputs = tokenizer(prompt, return_tensors="pt")
            token_count = inputs['input_ids'].shape[1]
            self.assertGreater(token_count, 0)
            print(f"  ✅ Prompt {i}: {token_count} tokens")
    
    def test_06_error_handling(self):
        """Test 6: Gestion des erreurs"""
        print("\n📋 Test 6: Gestion des erreurs")
        
        if not self.model_available:
            self.skipTest("Modèle non disponible")
        
        tokenizer = AutoTokenizer.from_pretrained(str(self.model_path))
        
        # Test avec prompts vides
        with self.assertRaises(Exception):
            inputs = tokenizer("", return_tensors="pt")
        
        print("  ✅ Détection prompt vide")
        
        # Test avec prompts très longs
        long_prompt = "Test " * 1000
        inputs = tokenizer(long_prompt, return_tensors="pt", truncation=True, max_length=512)
        self.assertLessEqual(inputs['input_ids'].shape[1], 512)
        print("  ✅ Truncation fonctionnelle")
    
    def test_07_memory_usage(self):
        """Test 7: Utilisation mémoire"""
        print("\n📋 Test 7: Utilisation mémoire")
        
        if not self.model_available:
            self.skipTest("Modèle non disponible")
        
        if self.cuda_available:
            memory_allocated = torch.cuda.memory_allocated() / 1024**3
            memory_reserved = torch.cuda.memory_reserved() / 1024**3
            
            print(f"  📊 Mémoire GPU allouée: {memory_allocated:.2f} GB")
            print(f"  📊 Mémoire GPU réservée: {memory_reserved:.2f} GB")
            
            self.assertLess(memory_allocated, 8)  # Moins de 8GB
            print("  ✅ Mémoire OK")
        else:
            print("  ⚠️ Mode CPU - pas de métrique mémoire")
    
    def test_08_output_quality(self):
        """Test 8: Qualité basique des sorties"""
        print("\n📋 Test 8: Qualité des sorties")
        
        if not self.model_available:
            self.skipTest("Modèle non disponible")
        
        model = AutoModelForCausalLM.from_pretrained(
            str(self.model_path),
            device_map="auto"
        )
        tokenizer = AutoTokenizer.from_pretrained(str(self.model_path))
        
        prompt = "Génère un objectif de formation Python"
        inputs = tokenizer(prompt, return_tensors="pt")
        inputs = {k: v.to(model.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=100,
                temperature=0.7,
                do_sample=True
            )
        
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        response = response[len(prompt):].strip()
        
        # Vérifications basiques
        self.assertIsInstance(response, str)
        self.assertGreater(len(response), 0)
        print(f"  ✅ Réponse générée ({len(response)} caractères)")
        print(f"  📝 Extrait: {response[:100]}...")

def run_all_tests():
    """Lance tous les tests"""
    # Créer la suite de tests
    suite = unittest.TestLoader().loadTestsFromTestCase(TestFormationAssistant)
    
    # Lancer les tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Afficher le résumé
    print("\n" + "="*60)
    print("📊 RÉSUMÉ DES TESTS")
    print("="*60)
    print(f"Tests réussis: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Échecs: {len(result.failures)}")
    print(f"Erreurs: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n✅ TOUS LES TESTS RÉUSSIS !")
    else:
        print("\n❌ DES TESTS ONT ÉCHOUÉ")
    
    return result

if __name__ == "__main__":
    run_all_tests()