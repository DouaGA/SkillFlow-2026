import os
import json
import re

class LibraryManager:
    """
    Gère la bibliothèque de ressources externes (Livres, Docs)
    Permet de référencer des livres de qualité issus de GitHub (tech-books-library)
    """
    
    def __init__(self, library_file=None):
        self.library_file = library_file or os.path.join(os.path.dirname(__file__), "..", "data", "library_index.json")
        self.books = self.load_index()

    def load_index(self):
        if os.path.exists(self.library_file):
            with open(self.library_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def search_books(self, query):
        """Recherche des livres par mot-clé dans le titre ou les catégories"""
        query = query.lower()
        results = []
        for book_id, info in self.books.items():
            if query in info['titre'].lower() or query in info.get('categorie', '').lower():
                results.append(info)
        return results

    def get_book_reference(self, topic):
        """Retourne une référence de livre pour un sujet donné"""
        books = self.search_books(topic)
        if books:
            return books[0] # Retourne le meilleur match
        return None

    def save_index(self, data):
        with open(self.library_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

# Singleton
LIBRARY = LibraryManager()
