import re
import json
import os

def parse_books_from_md(md_file, output_json):
    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Regex pour capturer les livres [Titre] [[pdf]](url)
    # Exemple: - An Introduction to Machine Learning Interpretability [[pdf]](url)
    pattern = r'- (.*?) \[\[pdf\]\]\((.*?)\)'
    matches = re.findall(pattern, content)

    library = {}
    for title, url in matches:
        # Nettoyage sommaire
        title = title.strip()
        book_id = re.sub(r'[^a-z0-9]', '_', title.lower())
        
        # Deviner la catégorie (basé sur le path dans l'URL si possible)
        category = "General Tech"
        if "AI" in url or "Machine%20Learning" in url: category = "AI & ML"
        elif "Python" in url: category = "Python"
        elif "DevOps" in url: category = "DevOps"
        elif "Data" in url: category = "Data Science"
        elif "Software" in url: category = "Software Engineering"
        
        library[book_id] = {
            "titre": title,
            "auteur": "Various Authors",
            "url": url.replace("ahmadassaf/books-library", "HarshVadaliya/tech-books-library"), # Correction du repo source
            "categorie": category,
            "resume": f"Ouvrage de référence sur {title}."
        }

    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(library, f, indent=2, ensure_ascii=False)
    
    print(f"Index créé avec {len(library)} livres.")

if __name__ == "__main__":
    md_path = "C:/Users/ASUS1/.gemini/antigravity/brain/cd7b96de-4bc0-49a1-b84f-a100c9b73246/.system_generated/steps/188/content.md"
    output_path = "c:/Users/ASUS1/Desktop/PFE/SKILLFLOW_IA_2026/02_MODELES/skillflow_clean_v3/skillflow_clean/data/library_index.json"
    parse_books_from_md(md_path, output_path)
