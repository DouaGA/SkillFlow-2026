#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Parser et filtreur de ressources AWESOME.RE
Extrait les listes awesome par catégories et filtre par sujet/domaine
"""

import re
from pathlib import Path
from typing import Dict, List, Tuple
import json

class AwesomeParser:
    """Parse les listes awesome et crée un catalogue filtré par domaine"""
    
    def __init__(self):
        self.awesome_dir = Path("awesome")
        self.domaines_skillflow = {
            "machine learning": ["awesome-machine-learning", "awesome-deep-learning", "awesome-nlp"],
            "web": ["awesome-javascript", "awesome-nodejs", "awesome-react", "awesome-django", "awesome-security"],
            "devops": ["awesome-docker"],
            "python": ["awesome-python"],
            "interview": ["awesome-interview-questions"],
        }
        # Crée aussi un mapping inverse pour chercher rapidement
        self.repo_to_domain = {}
        for domain, repos in self.domaines_skillflow.items():
            for repo in repos:
                self.repo_to_domain[repo] = domain
    
    def parse_readme(self, filepath: Path) -> List[Dict]:
        """Parse un README.md pour extraire les liens et catégories"""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            resources = []
            
            # Pattern pour les liens: [Texte](URL)
            pattern = r'\[([^\]]+)\]\((https?://[^\)]+)\)'
            matches = re.finditer(pattern, content)
            
            for match in matches:
                title, url = match.groups()
                
                # Récupère le contexte (la ligne ou les mots avant)
                match_start = match.start()
                line_start = content.rfind('\n', 0, match_start) + 1
                line_end = content.find('\n', match.end())
                line = content[line_start:line_end]
                
                # Extrait la description après le lien
                desc_match = re.search(r'\]\([^\)]+\)\s*-?\s*(.+?)(?:\n|$)', content[match.start():])
                description = desc_match.group(1).strip()[:150] if desc_match else ''
                
                resources.append({
                    'title': title.strip(),
                    'url': url.strip(),
                    'description': description.strip(),
                    'file': filepath.name
                })
            
            return resources
        except Exception as e:
            print(f"[ERROR] Parsing {filepath}: {e}")
            return []
    
    def filter_by_domain(self, domain: str) -> Dict:
        """Filtre les listes awesome par domaine SkillFlow"""
        results = {domain: []}
        
        repo_names = self.domaines_skillflow.get(domain.lower(), [])
        
        for repo_name in repo_names:
            # Cherche dans awesome/awesome-{repo}
            readme_path = self.awesome_dir / repo_name / "README.md"
            
            if readme_path.exists():
                resources = self.parse_readme(readme_path)
                results[domain].extend(resources)
            else:
                print(f"[WARNING] Not found: {readme_path}")
        
        return results
    
    def generate_catalog(self) -> Dict:
        """Génère un catalogue complet filtré par domaine SkillFlow"""
        catalog = {}
        
        for domain in self.domaines_skillflow.keys():
            catalog.update(self.filter_by_domain(domain))
        
        return catalog
    
    def save_catalog(self, output_file: str = "data/awesome_catalog.json"):
        """Sauvegarde le catalogue en JSON"""
        catalog = self.generate_catalog()
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(catalog, f, indent=2, ensure_ascii=False)
        
        print(f"[OK] Catalogue saved: {output_path}")
        print(f"[INFO] Resources found: {sum(len(v) for v in catalog.values())}")
        
        return catalog
    
    def filter_resources(self, domain: str, keywords: List[str] = None) -> List[Dict]:
        """Filtre les ressources par domaine et mots-clés"""
        resources = self.filter_by_domain(domain).get(domain, [])
        
        if not keywords:
            return resources
        
        filtered = []
        for res in resources:
            title_lower = res['title'].lower()
            desc_lower = res['description'].lower()
            
            if any(kw.lower() in title_lower or kw.lower() in desc_lower for kw in keywords):
                filtered.append(res)
        
        return filtered


if __name__ == "__main__":
    parser = AwesomeParser()
    
    # Génère le catalogue complet
    catalog = parser.save_catalog()
    
    # Exemples de filtrage
    print("\n[INFO] Machine Learning Resources:")
    ml_resources = parser.filter_resources("machine learning", ["tensorflow", "pytorch"])
    for res in ml_resources[:5]:
        print(f"  - {res['title']}: {res['url']}")
    
    print("\n[INFO] Web Resources:")
    web_resources = parser.filter_resources("web")
    print(f"  Total: {len(web_resources)} resources")
