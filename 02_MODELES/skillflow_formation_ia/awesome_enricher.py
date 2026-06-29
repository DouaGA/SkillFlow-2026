#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Integrateur de ressources AWESOME + SkillFlow Formation
Enrichit les formations de SkillFlow avec les ressources awesome-nodejs
"""

import re
import json
from pathlib import Path
from typing import Dict, List

class AwesomeEnricher:
    """Enrichit les formations SkillFlow avec ressources awesome"""
    
    def __init__(self):
        self.awesome_nodejs_path = Path("awesome/awesome-nodejs/README.md")
        self.formations_path = Path("data/01_processed") 
        self.output_path = Path("data/awesome_enriched_formations.json")
    
    def parse_awesome_nodejs(self) -> Dict:
        """Parse awesome-nodejs pour collecter les ressources"""
        resources = {"categories": {}}
        
        if not self.awesome_nodejs_path.exists():
            print(f"[WARNING] {self.awesome_nodejs_path} not found")
            return resources
        
        try:
            with open(self.awesome_nodejs_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Crée la structure par catégories
            current_category = None
            
            for line in content.split('\n'):
                # Détecte les entêtes (## Category)
                if line.startswith('## '):
                    current_category = line.replace('## ', '').strip()
                    resources["categories"][current_category] = []
                
                # Extrait les liens [Texte](URL)
                elif current_category and '](http' in line:
                    match = re.search(r'\[([^\]]+)\]\((https?://[^\)]+)\)', line)
                    if match:
                        title, url = match.groups()
                        desc = line.split('] - ')[-1].strip() if '] - ' in line else ''
                        
                        resources["categories"][current_category].append({
                            'title': title,
                            'url': url,
                            'description': desc[:100]
                        })
            
            return resources
        except Exception as e:
            print(f"[ERROR] Parsing awesome-nodejs: {e}")
            return resources
    
    def map_resources_to_formations(self, awesome_data: Dict) -> Dict:
        """Mappe les ressources awesome aux formations par domaine"""
        enriched = {
            "nodejs": {
                "description": "Node.js ressources from awesome-nodejs",
                "resources": awesome_data.get("categories", {})
            }
        }
        
        return enriched
    
    def save_enriched(self, enriched_data: Dict):
        """Sauvegarde les données enrichies"""
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.output_path, 'w', encoding='utf-8') as f:
            json.dump(enriched_data, f, indent=2, ensure_ascii=False)
        
        # Compte les ressources
        total = sum(len(v.get('resources', {}).values()) for v in enriched_data.values())
        print(f"[OK] Enriched formations saved: {self.output_path}")
        print(f"[INFO] Total resources: {total}")
        print(f"[INFO] Domains: {list(enriched_data.keys())}")
        
        return enriched_data


def main():
    enricher = AwesomeEnricher()
    
    # Parse awesome-nodejs
    awesome_data = enricher.parse_awesome_nodejs()
    print(f"[INFO] Awesome categories found: {len(awesome_data.get('categories', {}))}")
    for cat, items in list(awesome_data.get('categories', {}).items())[:5]:
        print(f"  - {cat}: {len(items)} resources")
    
    # Crée les données enrichies
    enriched = enricher.map_resources_to_formations(awesome_data)
    
    # Sauvegarde
    enricher.save_enriched(enriched)
    
    # Affiche un apercu
    print("\n[INFO] Sample resources from awesome-nodejs:")
    for cat, resources in list(awesome_data.get('categories', {}).items())[:3]:
        print(f"\n  {cat}:")
        for res in resources[:2]:
            print(f"    - {res['title']}: {res['url'][:50]}...")


if __name__ == "__main__":
    main()
