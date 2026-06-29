import time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

DOSSIER_MODELE = "models/checkpoint-5"
print("Loading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(DOSSIER_MODELE)
print("Loading model...")
t0 = time.time()
modele = AutoModelForCausalLM.from_pretrained(
    DOSSIER_MODELE,
    device_map="cpu",
    torch_dtype=torch.float32,
    trust_remote_code=True
)
print(f"Model loaded in {time.time() - t0:.2f}s")

prompt = "Génère une formation structurée sur 'Python' pour niveau Débutant."
inputs = tokenizer(prompt, return_tensors="pt").to(modele.device)

print("Generating...")
t1 = time.time()
with torch.no_grad():
    out = modele.generate(**inputs, max_new_tokens=50, do_sample=False)
t2 = time.time()

print(f"Generation took {t2 - t1:.2f}s for 50 tokens.")
print(f"Speed: {50 / (t2 - t1):.2f} tokens/sec")
print("Output:")
print(tokenizer.decode(out[0], skip_special_tokens=True))
