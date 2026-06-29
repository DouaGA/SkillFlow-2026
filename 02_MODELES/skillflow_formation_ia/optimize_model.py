import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from pathlib import Path

def optimize_my_model():
    """Optimise ton modèle pour qu'il charge plus vite"""
    
    model_path = Path("models/tinyllama-formation-final")
    
    print("🔧 Optimisation du modèle...")
    
    # 1. Charge le modèle
    print("📥 Chargement...")
    model = AutoModelForCausalLM.from_pretrained(
        str(model_path),
        torch_dtype=torch.float16,  # Demi-précision
        low_cpu_mem_usage=True
    )
    
    tokenizer = AutoTokenizer.from_pretrained(str(model_path))
    
    # 2. Sauvegarde optimisée
    print("💾 Sauvegarde optimisée...")
    model.save_pretrained(str(model_path), safe_serialization=True)
    tokenizer.save_pretrained(str(model_path))
    
    # 3. Info
    size = (model_path / "model.safetensors").stat().st_size / (1024**3)
    print(f"✅ Modèle optimisé: {size:.2f} GB")
    
    return model, tokenizer

if __name__ == "__main__":
    optimize_my_model()