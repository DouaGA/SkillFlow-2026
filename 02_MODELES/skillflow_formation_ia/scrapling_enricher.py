#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SCRAPLING ENRICHER — Enrichissement des formations via web scraping
Utilise Scrapling pour extraire du contenu réel depuis les URLs sources.
PAS de dépendance Ollama/externe — restructuration locale uniquement.

Usage:
    python scrapling_enricher.py                    # Enrichir un fichier test
    python scrapling_enricher.py --all              # Enrichir tous les domaines
    python scrapling_enricher.py --domain tech      # Enrichir un domaine spécifique
"""

import sys
import os
import json
import logging
import re
from glob import glob
from pathlib import Path

# Forcer l'encodage UTF-8 pour éviter les erreurs charmap sur Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Répertoire racine des formations JSON
FORMATIONS_DIR = Path("data/dataset_skillflow/formations_json")

# Tous les domaines disponibles
ALL_DOMAINS = ["tech", "ia_data", "business", "design", "langues", "sciences", "autres"]


def scrape_url(url: str) -> str:
    """Scrape une URL et retourne le texte extrait (paragraphes, headings, listes, code)."""
    try:
        from scrapling.fetchers import Fetcher
        page = Fetcher.get(url, timeout=15)
        
        parts = []
        
        # Extraire headings
        for tag in ['h1', 'h2', 'h3', 'h4']:
            for el in page.css(f'{tag}'):
                text = el.css('::text').get()
                if text and len(text.strip()) > 3:
                    parts.append(f"## {text.strip()}")
        
        # Extraire paragraphes
        for p in page.css('p'):
            text = ' '.join(p.css('::text').getall()).strip()
            if len(text) > 30:  # Ignorer les paragraphes trop courts
                parts.append(text)
        
        # Extraire listes
        for li in page.css('li'):
            text = ' '.join(li.css('::text').getall()).strip()
            if len(text) > 15:
                parts.append(f"• {text}")
        
        # Extraire blocs de code
        for pre in page.css('pre'):
            code = ' '.join(pre.css('::text').getall()).strip()
            if len(code) > 20:
                parts.append(f"```\n{code[:500]}\n```")
        
        return "\n\n".join(parts)
    
    except Exception as e:
        logging.warning(f"Erreur scraping {url}: {e}")
        return ""


def scrape_multi_url(urls: list) -> str:
    """Essaie plusieurs URLs jusqu'à obtenir du contenu suffisant."""
    for url in urls:
        logging.info(f"  → Scraping: {url}")
        texte = scrape_url(url)
        if len(texte) > 200:
            logging.info(f"  ✅ {len(texte)} caractères récupérés")
            return texte
        logging.info(f"  ⚠️ Trop peu de contenu ({len(texte)} chars), essai URL suivante...")
    
    logging.warning("  ❌ Aucune URL n'a retourné assez de contenu")
    return ""


def split_into_paragraphs(texte: str, max_paragraphs: int = 4) -> str:
    """
    Restructure du texte brut en max N paragraphes denses.
    Filtre le bruit, fusionne les phrases courtes, limite la longueur.
    """
    # Nettoyer le texte
    texte = re.sub(r'\n{3,}', '\n\n', texte)
    texte = re.sub(r'[ \t]+', ' ', texte)
    
    # Séparer en blocs
    blocks = [b.strip() for b in texte.split('\n\n') if b.strip()]
    
    # Filtrer les blocs trop courts ou de bruit (menus, navigation, etc.)
    noise_patterns = [
        r'^(menu|navigation|footer|header|cookie|copyright|©)',
        r'^(skip to|jump to|go to|toggle)',
        r'^\d+$',  # Juste un nombre
        r'^(close|open|click|tap)',
    ]
    
    clean_blocks = []
    for block in blocks:
        if len(block) < 30:
            continue
        if any(re.match(p, block.lower()) for p in noise_patterns):
            continue
        # Ignorer les blocs de code dans cette phase
        if block.startswith('```'):
            continue
        clean_blocks.append(block)
    
    # Fusionner les blocs courts en paragraphes denses
    paragraphs = []
    current = ""
    
    for block in clean_blocks:
        if len(current) + len(block) < 600:
            current += " " + block if current else block
        else:
            if current:
                paragraphs.append(current)
            current = block
    
    if current:
        paragraphs.append(current)
    
    # Limiter au nombre max de paragraphes
    paragraphs = paragraphs[:max_paragraphs]
    
    # Tronquer chaque paragraphe si trop long
    result = []
    for p in paragraphs:
        if len(p) > 800:
            # Couper à la dernière phrase complète avant 800 chars
            cut = p[:800].rfind('.')
            if cut > 200:
                p = p[:cut+1]
        result.append(p)
    
    return "\n\n".join(result)


def is_generic_content(text: str) -> bool:
    """Détecte si le contenu est générique, répétitif ou du 'bruit' de web scraping (ex: Amazon)."""
    if not text or len(text) < 100:
        return True
    
    # Bruit de scraping (Amazon, Menus, etc.)
    noise_words = [
        "best sellers", "under $50", "arrivals", "kitchen appliances", 
        "travel essentials", "clothing, shoes", "add to cart", "customer reviews",
        "skip to main", "sign in", "all rights reserved"
    ]
    if any(word in text.lower() for word in noise_words):
        return True

    # Patterns de base de l'ancien dataset
    generic_phrases = [
        "Contenu detaille sur",
        "dans le cadre de la formation",
        "Ce contenu couvre les aspects theoriques",
        "Appliquez les concepts",
        "Mettez en pratique",
    ]
    for phrase in generic_phrases:
        if text.count(phrase) > 2: # Répété plus de 2 fois = louche
            return True
            
    # Détection de répétition de phrases
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
    if len(sentences) > 4:
        # Si une phrase est répétée plus de 30% du temps
        for s in set(sentences):
            if sentences.count(s) > len(sentences) * 0.3:
                return True
                
    return False


def generate_content_with_ai(sujet: str, section: str) -> str:
    """Utilise l'API locale (port 8001) pour générer du contenu de qualité sans recharger le modèle en RAM."""
    import requests
    try:
        url = "http://localhost:8001/api/v1/chat"
        prompt = f"Rédige 3 paragraphes éducatifs et détaillés sur le sujet '{section}' dans le cadre d'une formation sur '{sujet}'. Utilise un ton professionnel et donne des informations concrètes."
        
        payload = {"message": prompt, "contexte": f"Formation: {sujet}"}
        response = requests.post(url, json=payload, timeout=60)
        
        if response.status_code == 200:
            return response.json().get("reponse", "")
        else:
            logging.error(f"Erreur API (Code {response.status_code}): {response.text}")
            return ""
    except Exception as e:
        logging.error(f"Impossible de contacter l'API (Est-elle lancée ?): {e}")
        # Fallback local extrême si l'API est éteinte (Attention à la RAM !)
        try:
            from modules.ai import AIEngine
            ai = AIEngine()
            if not ai.modele: ai.load_model()
            contenu = ""
            for chunk in ai.repondre(prompt, stream=True):
                contenu += chunk
            return contenu
        except:
            return ""


def enrich_formation(filepath: str, dry_run: bool = False) -> dict:
    """
    Enrichit une formation JSON:
    1. Scrape les URLs sources
    2. Identifie les sections avec contenu < 4 paragraphes ou contenu générique
    3. Remplace par du contenu enrichi (max 4 paragraphes denses)
    
    Returns: dict avec stats de l'enrichissement
    """
    filename = os.path.basename(filepath)
    logging.info(f"📄 Traitement de {filename}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    urls = data.get("urls_sources", [])
    if not urls:
        # Fallback: chercher dans ressources
        for res in data.get("ressources", []):
            url = res.get("url")
            if url and "http" in url and "official.io" not in url and "youtube.com" not in url and "google.com" not in url:
                urls.append(url)
    
    if not urls:
        logging.warning(f"  ⚠️ Aucune URL source valable dans {filename}")
        return {"file": filename, "status": "no_urls", "enriched": 0}
    
    # Scraper avec fallback multi-URL
    texte_scrape = scrape_multi_url(urls)
    if not texte_scrape:
        return {"file": filename, "status": "scrape_failed", "enriched": 0}
    
    # Patterns de contenu générique à remplacer
    GENERIC_PATTERNS = [
        "Appliquez les concepts",
        "Mettez en pratique",
        "La solution utilise les techniques",
        "Les concepts sont complémentaires",
        "Contenu detaille sur",
        "dans le cadre de la formation",
        "Ce contenu couvre les aspects theoriques",
    ]
    
    enriched_count = 0
    
    for chapitre in data.get("chapitres", []):
        for section in chapitre.get("sections", []):
            contenu = section.get("contenu", "")
            
            # Vérifier si le contenu est pauvre (vide, trop court ou générique/répétitif/bruit)
            if not contenu or len(contenu) < 400 or is_generic_content(contenu):
                # Enrichir cette section
                titre_section = section.get("titre", "")
                titre_formation = data.get("titre", data.get("sujet", "Formation"))
                
                # Étape 1: Essayer d'extraire du scraping (si non-bruit)
                enriched = ""
                if texte_scrape and not is_generic_content(texte_scrape):
                    keywords = [w.lower() for w in titre_section.split() if len(w) > 3]
                    relevant_text = texte_scrape
                    if keywords:
                        scored_blocks = []
                        for block in texte_scrape.split('\n\n'):
                            score = sum(1 for kw in keywords if kw in block.lower())
                            scored_blocks.append((score, block))
                        scored_blocks.sort(key=lambda x: -x[0])
                        relevant_text = "\n\n".join(b for _, b in scored_blocks[:20])
                    enriched = split_into_paragraphs(relevant_text, max_paragraphs=4)
                
                # Étape 2: Si le scraping est nul ou du bruit, utiliser l'IA LOCALE
                if not enriched or len(enriched) < 150 or is_generic_content(enriched):
                    logging.info(f"  🤖 Utilisation de l'IA locale pour '{titre_section}' (Scraping rejeté)")
                    enriched = generate_content_with_ai(titre_formation, titre_section)
                    source_label = "SkillFlow AI (TinyLlama 1.1B)"
                else:
                    source_label = "Scrapling (web scraping)"
                
                # Remplacer si nouveau contenu est valable
                if len(enriched) > 100:
                    if not dry_run:
                        section["contenu"] = enriched
                        section["source_enrichissement"] = source_label
                    enriched_count += 1
                    logging.info(f"  ✅ Section '{titre_section}' enrichie par {source_label}")
    
    # Sauvegarder
    if enriched_count > 0 and not dry_run:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logging.info(f"  💾 {filename} sauvegardé ({enriched_count} sections enrichies)")
    
    return {"file": filename, "status": "ok", "enriched": enriched_count}


def enrich_domain(domain: str, dry_run: bool = False) -> list:
    """Enrichit toutes les formations d'un domaine."""
    domain_path = FORMATIONS_DIR / domain
    if not domain_path.exists():
        logging.warning(f"Domaine introuvable: {domain}")
        return []
    
    results = []
    for filepath in sorted(domain_path.glob("*.json")):
        result = enrich_formation(str(filepath), dry_run=dry_run)
        results.append(result)
    
    return results


def enrich_all(dry_run: bool = False) -> list:
    """Enrichit toutes les formations de tous les domaines."""
    all_results = []
    for domain in ALL_DOMAINS:
        logging.info(f"\n{'='*60}")
        logging.info(f"📂 Domaine: {domain}")
        logging.info(f"{'='*60}")
        results = enrich_domain(domain, dry_run=dry_run)
        all_results.extend(results)
    
    # Résumé
    total = len(all_results)
    enriched = sum(1 for r in all_results if r["enriched"] > 0)
    sections = sum(r["enriched"] for r in all_results)
    failed = sum(1 for r in all_results if r["status"] == "scrape_failed")
    
    logging.info(f"\n{'='*60}")
    logging.info(f"📊 RÉSUMÉ: {total} formations traitées, {enriched} enrichies, {sections} sections améliorées, {failed} échecs")
    logging.info(f"{'='*60}")
    
    return all_results


if __name__ == "__main__":
    if "--all" in sys.argv:
        enrich_all()
    elif "--domain" in sys.argv:
        idx = sys.argv.index("--domain")
        if idx + 1 < len(sys.argv):
            enrich_domain(sys.argv[idx + 1])
        else:
            print("Usage: python scrapling_enricher.py --domain tech")
    elif "--test" in sys.argv:
        # Test sur un seul fichier (dry run)
        test_file = FORMATIONS_DIR / "tech" / "formation_docker.json"
        if test_file.exists():
            result = enrich_formation(str(test_file), dry_run=True)
            print(f"Test result: {result}")
        else:
            print(f"Fichier test introuvable: {test_file}")
    else:
        # Par défaut: test sur docker
        test_file = FORMATIONS_DIR / "tech" / "formation_docker.json"
        if test_file.exists():
            enrich_formation(str(test_file))
        else:
            print("Usage: python scrapling_enricher.py [--all | --domain <name> | --test]")
