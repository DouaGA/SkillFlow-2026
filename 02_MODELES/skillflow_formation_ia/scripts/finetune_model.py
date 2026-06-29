# scripts/finetune_simple.py
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
from trl import SFTTrainer
from datasets import load_dataset

print("Chargement des données...")
dataset = load_dataset("json", data_files={
    "train": "data/01_processed/final_training_data.jsonl",
})

print("Chargement du modèle...")
model = AutoModelForCausalLM.from_pretrained("models/checkpoint-5")
tokenizer = AutoTokenizer.from_pretrained("models/checkpoint-5")
tokenizer.pad_token = tokenizer.eos_token

print("Configuration de l'entraînement...")
training_args = TrainingArguments(
    output_dir="models/skillflow-finetuned",
    num_train_epochs=1,
    per_device_train_batch_size=2,
    learning_rate=2e-4,
    logging_steps=10,
    save_steps=100,
    fp16=True,
)

print("Démarrage de l'entraînement...")
trainer = SFTTrainer(
    model=model,
    args=training_args,
    train_dataset=dataset["train"],
    tokenizer=tokenizer,
    max_seq_length=512,
)

trainer.train()
trainer.save_model("models/skillflow-finetuned")
print("✅ Terminé !")