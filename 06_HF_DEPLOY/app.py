from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import chromadb
from chromadb.utils import embedding_functions
import json
import os

app = FastAPI(title="SkillFlow Production Vector Engine")

# Autoriser les requêtes depuis SharePoint (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Utilisation de la mémoire éphémère (HF Spaces gère la persistance différemment)
client = chromadb.Client()
model_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
collection = client.get_or_create_collection(name="skillflow_kb", embedding_function=model_ef)

# 2. Indexation au démarrage
@app.on_event("startup")
async def index_knowledge():
    try:
        # Le fichier JSON doit être au même niveau que app.py sur HF
        with open('skillflow_knowledge_base.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        documents = [item['answer'] for item in data]
        metadatas = [{"question": item['question'], "category": item['category']} for item in data]
        ids = [f"id_{i}" for i in range(len(data))]
        
        collection.add(documents=documents, metadatas=metadatas, ids=ids)
        print(f"✅ Indexation Production terminée : {len(documents)} documents.")
    except Exception as e:
        print(f"❌ Erreur Indexation : {e}")

@app.get("/")
async def root():
    return {"status": "SkillFlow Vector Engine is Online", "version": "v1.0-Production"}

@app.get("/search")
async def semantic_search(query: str = Query(..., description="La question")):
    try:
        results = collection.query(query_texts=[query], n_results=2)
        return {"results": results['documents'][0]}
    except Exception as e:
        return {"error": str(e), "results": []}

if __name__ == "__main__":
    import uvicorn
    # Hugging Face attend le port 7860
    uvicorn.run(app, host="0.0.0.0", port=7860)
