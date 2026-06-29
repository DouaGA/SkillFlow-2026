import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import warnings
warnings.filterwarnings('ignore')

class FormationGenerator:
    def __init__(self, model_path="models/tinyllama-formation-final"):
        print(f"🔄 Chargement du modèle depuis {model_path}...")
        
        # Charger avec des paramètres optimisés
        self.model = AutoModelForCausalLM.from_pretrained(
            model_path,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            device_map="auto",
            low_cpu_mem_usage=True
        )
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        
        # S'assurer que le tokenizer a un pad_token
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
            
        print("✅ Modèle chargé avec succès !")
        
    def generate_formation(self, sujet, niveau="débutant", duree="3 jours"):
        """Génère une formation complète"""
        
        prompt = f"""Tu es un expert en formation. Génère une formation complète.

Sujet: {sujet}
Niveau: {niveau}
Durée: {duree}

La formation doit inclure:
1. Objectifs pédagogiques
2. Programme détaillé par jour
3. Exercices pratiques
4. Évaluation finale

FORMATION:

"""
        
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
            inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=800,
                    temperature=0.8,
                    top_p=0.92,
                    top_k=60,
                    repetition_penalty=1.15,
                    do_sample=True,
                    pad_token_id=self.tokenizer.pad_token_id,
                    eos_token_id=self.tokenizer.eos_token_id
                )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            return response[len(prompt):].strip()
            
        except Exception as e:
            return f"❌ Erreur: {str(e)}"
    
    def interactive(self):
        """Mode interactif"""
        print("\n" + "="*50)
        print("🎯 GÉNÉRATEUR DE FORMATIONS - MODE INTERACTIF")
        print("="*50)
        print("Exemples: 'Génère une formation Python', 'Créer un cours Java', etc.")
        print("Tape 'quit' pour quitter\n")
        
        while True:
            user_input = input("\n📝 Vous: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Au revoir !")
                break
                
            if not user_input:
                continue
                
            print("\n🤖 Génération en cours...")
            response = self.generate_formation(user_input)
            print(f"\n📋 Réponse:\n{response}")
            print("\n" + "-"*50)

if __name__ == "__main__":
    generator = FormationGenerator()
    
    # Test rapide
    print("\n🔍 TEST RAPIDE")
    test = generator.generate_formation("Python pour débutants", "débutant", "2 jours")
    print(test[:500] + "...\n")
    
    # Mode interactif
    generator.interactive()