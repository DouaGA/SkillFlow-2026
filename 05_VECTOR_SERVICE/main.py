from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse
import chromadb
from chromadb.utils import embedding_functions
import json
import os
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="SkillFlow Semantic Vector Engine")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# 1. Dossier de stockage pour ChromaDB (Persistance locale)
DB_PATH = "./chroma_data"
if not os.path.exists(DB_PATH):
    os.makedirs(DB_PATH)

# 2. Modèle d'embeddings : all-MiniLM-L6-v2 (Rapide et précis pour CPU)
# Ce modèle transforme le texte en un vecteur de 384 dimensions
model_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

# 3. Initialisation de ChromaDB
client = chromadb.PersistentClient(path=DB_PATH)
collection = client.get_or_create_collection(name="skillflow_kb", embedding_function=model_ef)

# 4. Chargement et Indexation des données au démarrage
@app.on_event("startup")
async def index_knowledge():
    try:
        # Chemin relatif vers votre base de connaissance JSON
        kb_path = "../04_SPFx/src/shared/services/chatbot_dataset/skillflow_knowledge_base.json"
        
        with open(kb_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        # Préparation des données pour ChromaDB
        documents = [item['answer'] for item in data]
        metadatas = [{"question": item['question'], "category": item['category']} for item in data]
        ids = [f"id_{i}" for i in range(len(data))]
        
        # Ajout à la collection (ChromaDB gère les doublons automatiquement par ID)
        collection.add(documents=documents, metadatas=metadatas, ids=ids)
        print(f"✅ [VectorService] {len(documents)} documents indexés avec succès.")
    except Exception as e:
        print(f"❌ [VectorService] Erreur d'indexation : {e}")

# 5. Point d'entrée de recherche sémantique
@app.get("/search")
@limiter.limit("30/minute")
async def semantic_search(request: Request, query: str = Query(..., description="La question de l'utilisateur")):
    try:
        # Recherche des 2 meilleurs matchs par similarité cosinus
        results = collection.query(
            query_texts=[query],
            n_results=2
        )
        
        # Extraction des résultats
        found_docs = results['documents'][0] if results['documents'] else []
        
        return {
            "query": query,
            "count": len(found_docs),
            "results": found_docs,
            "engine": "ChromaDB Vector Search"
        }
    except Exception as e:
        return {"error": str(e), "results": []}

@app.get("/health")
async def health():
    return {"status": "healthy", "engine": "ChromaDB", "vectors": collection.count()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)
