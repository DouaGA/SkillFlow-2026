#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PIPELINE RAG (Retrieval-Augmented Generation)
Recherche dans les sources locales avant génération
"""

import json
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

class RAGPipeline:
    def __init__(self):
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        self.index = None
        self.sources = []
        self.charger_sources()
    
    def charger_sources(self):
        """Charge toutes les sources locales"""
        print("📚 Chargement des sources...")
        
        # Charger les formations existantes
        dossier_formations = Path("data/00_raw/formations_ia")
        if dossier_formations.exists():
            for fichier in dossier_formations.glob("*.json"):
                with open(fichier, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.sources.append({
                        "type": "formation",
                        "titre": data.get("titre", ""),
                        "contenu": json.dumps(data, ensure_ascii=False)[:2000],
                        "fichier": fichier.name
                    })
        
        print(f"   ✅ {len(self.sources)} sources chargées")
        
        # Créer l'index FAISS
        if self.sources:
            texts = [s["contenu"] for s in self.sources]
            embeddings = self.embedder.encode(texts)
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dimension)
            self.index.add(embeddings.astype('float32'))
    
    def rechercher(self, query, k=3):
        """Recherche les sources pertinentes"""
        if self.index is None or not self.sources:
            return []
        
        query_embedding = self.embedder.encode([query])
        distances, indices = self.index.search(query_embedding.astype('float32'), k)
        
        results = []
        for idx in indices[0]:
            if idx < len(self.sources):
                results.append(self.sources[idx])
        return results
    
    def enrichir_prompt(self, prompt, query):
        """Enrichit le prompt avec des sources pertinentes"""
        sources = self.rechercher(query, k=2)
        
        if sources:
            contexte = "\n\n**Sources de référence :**\n"
            for s in sources:
                contexte += f"- {s['titre']}\n"
            prompt = contexte + "\n\n" + prompt
        
        return prompt