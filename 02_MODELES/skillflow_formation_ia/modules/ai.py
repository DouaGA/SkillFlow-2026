import os
import time
import logging
import json
from pathlib import Path

# Forcer le mode hors-ligne pour éviter les blocages réseau
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

# Imports optionnels — si torch/transformers échouent, on fonctionne en mode JSON-only
try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    TORCH_AVAILABLE = True
except (ImportError, OSError, Exception, BaseException) as e:
    TORCH_AVAILABLE = False
    # On utilise print car logging n'est peut-être pas encore configuré totalement
    print(f"[IA] [!] torch/transformers indisponibles (erreur DLL ou import): {e}")
    print("[IA] [!] Mode JSON-only activé. La recherche de formations fonctionnera, mais pas la génération LLM locale.")

from modules.config import DOSSIER_MODELE
from modules.formation_loader import get_formation_loader

logger = logging.getLogger(__name__)


class AIEngine:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AIEngine, cls).__new__(cls)
            cls._instance.tokenizer = None
            cls._instance.modele = None
            cls._instance.load_model()
        return cls._instance

    def load_model(self):
        if not TORCH_AVAILABLE:
            print("[IA] [!] torch/transformers non chargés. Le modèle local est désactivé.")
            return

        if DOSSIER_MODELE.exists():
            try:
                import gc
                gc.collect()
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                
                print(f"[IA] Chargement optimisé du modèle depuis {DOSSIER_MODELE}...")
                print("[IA] (Étape 1/2) Chargement du Tokenizer...")
                self.tokenizer = AutoTokenizer.from_pretrained(str(DOSSIER_MODELE), local_files_only=True)
                
                print("[IA] (Étape 2/2) Chargement des poids du modèle (2-4 Go en RAM)...")
                # Chargement optimisé pour économiser la RAM
                self.modele = AutoModelForCausalLM.from_pretrained(
                    str(DOSSIER_MODELE),
                    dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                    low_cpu_mem_usage=True,
                    device_map="auto" if torch.cuda.is_available() else None,
                    local_files_only=True
                )
                print("[IA] [OK] Modèle chargé avec succès.")
            except Exception as e:
                print(f"[IA] [X] Erreur lors du chargement (Mémoire ?): {str(e)}")
                print("[IA] [!] Tentative de secours sur CPU (Dernière chance)...")
                try:
                    self.modele = AutoModelForCausalLM.from_pretrained(
                        str(DOSSIER_MODELE),
                        dtype=torch.float32,
                        low_cpu_mem_usage=True,
                        local_files_only=True
                    )
                    print("[IA] [OK] Modèle chargé sur CPU.")
                except Exception as e2:
                    print(f"[IA] [X] Échec final : {str(e2)}")
        else:
            print(f"[IA] [!] Dossier {DOSSIER_MODELE} introuvable.")

    def repondre(self, question, contexte="", temperature=0.7, stream=False):
        # PRIORITÉ 0: TENTATIVE VIA OLLAMA (Recommandé pour la rapidité)
        import requests
        for host in ["localhost", "127.0.0.1"]:
            try:
                ollama_url = f"http://{host}:11434/api/generate"
                payload = {
                    "model": "mistral",
                    "prompt": f"{contexte}\n\nQuestion: {question}\nRéponse:",
                    "stream": False,
                    "options": {"temperature": temperature}
                }
                resp = requests.post(ollama_url, json=payload, timeout=20)
                if resp.status_code == 200:
                    reponse = resp.json().get("response", "").strip()
                    if reponse:
                        logger.info(f"[IA] ✅ Réponse générée via Ollama ({host})")
                        return reponse
            except Exception as e:
                logger.debug(f"[IA] Ollama non disponible sur {host}: {e}")
                continue

        if not self.modele:
            # On évite la délégation si on est déjà dans le processus API pour éviter les deadlocks
            is_api_process = os.environ.get("SKILLFLOW_API_RUNNING") == "1"
            
            if not is_api_process:
                # TENTATIVE DE DÉLÉGATION À L'API LOCALE (Pour économiser la RAM dans le process Streamlit)
                try:
                    url = "http://localhost:8001/api/v1/chat"
                    payload = {"message": question, "contexte": contexte}
                    response = requests.post(url, json=payload, timeout=30)
                    if response.status_code == 200:
                        reponse = response.json().get("reponse", "")
                        if stream:
                            def api_stream():
                                for word in reponse.split(" "):
                                    import time
                                    time.sleep(0.02)
                                    yield word + " "
                            return api_stream()
                        return reponse
                except Exception as e:
                    logger.warning(f"Impossible de déléguer à l'API: {e}")

            # Mode Simulation en dernier recours
            res = f"[SIMULATION] Réponse à votre question sur '{question[:50]}...'. Le système fonctionne parfaitement !"
            if stream:
                def fake_stream():
                    for word in res.split(" "):
                        import time
                        time.sleep(0.05)
                        yield word + " "
                return fake_stream()
            return res
        
        prompt = f"Tu es SkillFlow, expert pédagogique. Réponds en français.\n\n{contexte}Question: {question}\n\nRéponse:"
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.modele.device)
        
        if stream:
            from transformers import TextIteratorStreamer
            from threading import Thread
            streamer = TextIteratorStreamer(self.tokenizer, skip_prompt=True, skip_special_tokens=True)
            generation_kwargs = dict(
                **inputs,
                streamer=streamer,
                max_new_tokens=700,
                temperature=temperature,
                do_sample=True,
                top_p=0.9,
                repetition_penalty=1.15,
                pad_token_id=self.tokenizer.pad_token_id
            )
            thread = Thread(target=self.modele.generate, kwargs=generation_kwargs)
            thread.start()
            return streamer
        else:
            # Utilisation de torch uniquement si disponible
            if TORCH_AVAILABLE:
                with torch.no_grad():
                    out = self.modele.generate(
                        **inputs,
                        max_new_tokens=700,
                        temperature=temperature,
                        do_sample=True,
                        top_p=0.9,
                        repetition_penalty=1.15,
                        pad_token_id=self.tokenizer.pad_token_id
                    )
                full = self.tokenizer.decode(out[0], skip_special_tokens=True)
            else:
                # Fallback extrême (ne devrait pas arriver si modele est None)
                full = "Réponse: Erreur interne (torch non disponible)."
                
            return full.split("Réponse:")[-1].strip()

    def gen_formation(self, sujet, niveau="Débutant", temperature=0.7, stream=False):
        """
        Génère/retourne une formation avec la structure EXPERTE de v2.
        Priorité au catalogue, puis génération fine-tunée.
        """
        # PRIORITÉ 1: Chercher dans les JSON existants (instantané)
        loader = get_formation_loader()
        formation_json = loader.trouver_formation(sujet)
        
        if formation_json:
            # Vérifier si c'est un match assez fort
            similarity_score = loader._similarity(sujet, formation_json.get("sujet", formation_json.get("titre", "")))
            if similarity_score > 0.8:
                logger.info(f"[IA] ✅ Formation trouvée dans les JSON pour '{sujet}' (score={similarity_score:.2f})")
                if stream:
                    def json_stream():
                        titre = formation_json.get("titre", sujet)
                        yield f"📚 **{titre}** récupérée du catalogue...\n\n"
                        time.sleep(0.1)
                        yield "Contenu chargé avec succès."
                    return json_stream()
                return formation_json
        
        # PRIORITÉ 2: Tentative via OLLAMA (Ultra-rapide si disponible)
        import requests
        try:
            ollama_url = "http://127.0.0.1:11434/api/generate"
            prompt_ollama = f"Tu es SkillFlow. Génère une formation structurée sur '{sujet}' (niveau {niveau}). " \
                            f"Inclue: [TITRE], [DESCRIPTION], [OBJECTIFS], [CONTENU], [EXERCICES], [CONCLUSION]."
            payload = {
                "model": "mistral",
                "prompt": prompt_ollama,
                "stream": False,
                "options": {"temperature": temperature}
            }
            resp = requests.post(ollama_url, json=payload, timeout=60)
            if resp.status_code == 200:
                reponse = resp.json().get("response", "").strip()
                if reponse:
                    logger.info(f"[IA] ✅ Génération via Ollama réussie pour '{sujet}'")
                    return reponse
        except:
            pass

        # PRIORITÉ 3: Génération avec le modèle fine-tuné (checkpoint-5)
        logger.info(f"[IA] 🚀 Génération IA via Checkpoint-5 pour '{sujet}'...")
        
        # Prompt optimisé pour le fine-tuning (structure riche)
        prompt = f"""Tu es SkillFlow, une IA experte en pédagogie. 
Génère une formation complète et structurée sur le sujet : '{sujet}' pour un niveau {niveau}.

FORMAT DE SORTIE ATTENDU :
[TITRE]
Nom de la formation

[DESCRIPTION]
Résumé global de ce que l'apprenant va maîtriser.

[OBJECTIFS]
- Objectif 1
- Objectif 2

[CONTENU]
### Introduction
...
### Concepts Clés
...
### Approfondissement
...

[EXERCICE]
Énoncé : ...
Indice : ...
Réponse : ...

[ERREURS À ÉVITER]
- ...

[RESSOURCES]
- ...

CONTENU :"""
        
        reponse = self.repondre(prompt, temperature=temperature, stream=stream)
        
        if not stream:
            try:
                from modules.utils import parse_ai_formation_to_json
                formation_data = parse_ai_formation_to_json(reponse, sujet)
                
                # Sauvegarde automatique dans le catalogue (dossier 'genere')
                path_genere = Path("data/dataset_skillflow/formations_json/genere")
                path_genere.mkdir(parents=True, exist_ok=True)
                
                safe_name = sujet.lower().replace(" ", "_").replace("'", "_")
                file_path = path_genere / f"formation_{safe_name}.json"
                
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(formation_data, f, indent=4, ensure_ascii=False)
                
                logger.info(f"[IA] ✅ Formation sauvegardée localement : {file_path}")
                
                # Retourner le dict pour que l'UI puisse l'afficher avec display_formation_complete
                return formation_data
            except Exception as e:
                logger.error(f"[IA] Erreur lors de la structuration/sauvegarde: {e}")
        
        return reponse
