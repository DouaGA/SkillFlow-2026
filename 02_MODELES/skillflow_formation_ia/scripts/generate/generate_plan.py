# Dans generate_plan.py, remplace la méthode generate par :

def generate(self, prompt, max_length=500):
    """Génère une réponse à partir du prompt"""
    try:
        inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        
        # Déplacer vers le même device que le modèle
        inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_length,
                do_sample=True,
                temperature=0.7,  # Contrôle la créativité
                top_p=0.9,         # Nucleus sampling
                top_k=50,           # Limite les tokens considérés
                repetition_penalty=1.1,  # Évite les répétitions
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                bad_words_ids=[[self.tokenizer.unk_token_id]]  # Évite les tokens inconnus
            )
        
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        # Enlever le prompt de la réponse
        response = response[len(prompt):].strip()
        return response
        
    except Exception as e:
        print(f"❌ Erreur de génération: {e}")
        return "Désolé, une erreur est survenue lors de la génération."