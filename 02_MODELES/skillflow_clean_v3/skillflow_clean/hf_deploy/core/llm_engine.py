"""
core/llm_engine.py
══════════════════════════════════════════════════════════════
Moteur IA — PyTorch + HuggingFace Transformers
Charge un checkpoint local (fine-tuné ou pré-entraîné).
Architecture :
    LLMEngine          ← façade unique utilisée par toute l'app
      ├─ _load_model() ← charge tokenizer + modèle PyTorch
      ├─ generate()    ← génération texte brute
      ├─ chat()        ← réponse à une question (avec contexte)
      ├─ make_course() ← formation structurée
      ├─ make_quiz()   ← QCM (retourne liste de dicts)
      └─ make_cards()  ← flashcards (retourne liste de dicts)
Fallback si pas de GPU / checkpoint absent :
    → Réponses statiques codées dans _static_fallback()
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations

import json
import logging
import os
import re
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# ── Constantes génération ──────────────────────────────────────────────────
MAX_INPUT_TOKENS   = 1024  
MAX_NEW_TOKENS     = 2048  
TEMPERATURE        = 0.7
TOP_P              = 0.9
REPETITION_PENALTY = 1.4   
NO_REPEAT_NGRAM    = 4     

# ── Réponses statiques de secours ─────────────────────────────────────────
_STATIC: dict[str, str] = {
    "machine learning": (
        "**Machine Learning** — sous-domaine de l'IA qui apprend automatiquement à partir de données.\n\n"
        "**Types principaux :**\n"
        "- **Supervisé** : classification (spam/ham, chats/chiens) et régression (prix, températures).\n"
        "- **Non supervisé** : clustering K-means, réduction dimensionnelle (PCA).\n"
        "- **Par renforcement** : agent qui maximise une récompense (jeux, robots).\n\n"
        "**Outils clés :** scikit-learn, PyTorch, TensorFlow, XGBoost, pandas, numpy."
    ),
    "python": (
        "**Python** — langage interprété, multi-paradigme, créé par Guido van Rossum en 1991.\n\n"
        "Syntaxe lisible, vaste écosystème. Utilisé en Data Science, Web (Django/Flask), "
        "scripting, automatisation."
    ),
    "django": (
        "**Django** — framework web Python haut niveau (MVT : Model-View-Template).\n\n"
        "ORM puissant, panel admin auto-généré, authentification intégrée, sécurité CSRF/XSS. "
        "Idéal pour applications robustes et scalables."
    ),
    "deep learning": (
        "**Deep Learning** — ML avec des réseaux de neurones profonds (plusieurs couches cachées).\n\n"
        "Applications : vision (CNN), NLP (Transformers), audio (RNN/LSTM). "
        "Frameworks : PyTorch (recherche), TensorFlow/Keras (production)."
    ),
    "devops": (
        "**DevOps** — culture + pratiques unissant développement et opérations.\n\n"
        "Outils clés : Docker (conteneurs), Kubernetes (orchestration), "
        "CI/CD (GitHub Actions, GitLab CI), Terraform (IaC), monitoring (Prometheus/Grafana)."
    ),
}


class LLMEngine:
    """
    Façade unique pour toute génération de texte.
    """

    def __init__(self, model_path: str | Path | None = None):
        print("\n" + "="*20)
        print("[LLM] RECHERCHE DU MODELE EN COURS (Radar Mode)...")
        
        is_cloud = os.environ.get("SPACE_ID") or os.environ.get("HF_SPACE")
        
        if model_path is None:
            found_path = None
            if is_cloud:
                # VISION TOTALE : Lister la racine pour voir les points de montage réels
                try:
                    print(f"[LLM] 📂 RACINE / : {os.listdir('/')}")
                    print(f"[LLM] 📂 HOME : {os.listdir('/home') if os.path.exists('/home') else 'N/A'}")
                except: pass

                search_roots = ["/data", "/datasets", "/storage", "/mnt", "/app", "/home/user/app"]
                for root in search_roots:
                    if os.path.exists(root):
                        try:
                            root_path = Path(root)
                            # Utiliser os.listdir qui est instantané au lieu de glob récursif
                            print(f"[LLM] 🔎 Scan de {root} : {os.listdir(root)}")
                            
                            # Recherche à profondeur limitée à 2 niveaux maximum pour éviter tout blocage
                            # 1. Vérification à la racine du dossier
                            if (root_path / "config.json").exists():
                                found_path = root_path
                                break
                            
                            # 2. Vérification des sous-dossiers immédiats
                            for p in root_path.iterdir():
                                if p.is_dir() and not p.name.startswith("."):
                                    if (p / "config.json").exists():
                                        found_path = p
                                        break
                                    # 3. Vérification des sous-sous-dossiers
                                    try:
                                        for gp in p.iterdir():
                                            if gp.is_dir() and not gp.name.startswith("."):
                                                if (gp / "config.json").exists():
                                                    found_path = gp
                                                    break
                                    except Exception:
                                        pass
                                    if found_path:
                                        break
                            if found_path:
                                print(f"[LLM] [+] MODELE DETECTE : {found_path}")
                                break
                        except Exception as e:
                            print(f"[LLM] Erreur scan {root}: {e}")
                
            if found_path:
                self.model_path = found_path
            else:
                self.model_path = Path(__file__).parent.parent / "models" / "checkpoint-5"
        else:
            self.model_path = Path(model_path)
        
        print(f"[LLM] CHEMIN FINAL : {self.model_path}")
        print("="*20 + "\n")
        
        self.tokenizer  = None
        self.model      = None
        self.device     = "cpu"
        self.loaded     = False
        self.error      = None
        
        # ── API Backends ──────────────────────────────────────────────────
        self.anthropic_key = os.environ.get("ANTHROPIC_API_KEY")
        self.groq_key      = os.environ.get("GROQ_API_KEY")
        self.api_provider  = "local" 

    def load(self) -> bool:
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer

            # Fallback en ligne vers TinyLlama si le checkpoint local n'existe pas
            if not self.model_path.exists():
                logger.info(f"[LLM] Checkpoint local absent ({self.model_path}). Fallback en ligne vers TinyLlama/TinyLlama-1.1B-Chat-v1.0.")
                model_identifier = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
            else:
                logger.info(f"[LLM] Chargement depuis le checkpoint local {self.model_path} …")
                model_identifier = str(self.model_path)

            self.tokenizer = AutoTokenizer.from_pretrained(
                model_identifier, trust_remote_code=True
            )
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token

            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"[LLM] Device : {self.device.upper()}")

            # Limiter l'utilisation des threads sur CPU pour préserver Tornado / Streamlit
            if self.device == "cpu":
                try:
                    torch.set_num_threads(1)
                    torch.set_num_interop_threads(1)
                    logger.info("[LLM] Threads CPU limités à 1 pour préserver la réactivité de l'application.")
                except Exception as te:
                    logger.warning(f"[LLM] Impossible de configurer set_num_threads: {te}")

            load_kwargs: dict = {
                "trust_remote_code": True,
                "low_cpu_mem_usage": True,
            }
            if self.device == "cuda":
                load_kwargs["device_map"] = "auto"
                try:
                    from transformers import BitsAndBytesConfig
                    load_kwargs["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True)
                except:
                    load_kwargs["torch_dtype"] = torch.float16
            else:
                load_kwargs["torch_dtype"] = torch.bfloat16

            self.model = AutoModelForCausalLM.from_pretrained(
                model_identifier, **load_kwargs
            )
            self.model.eval()  
            self.loaded = True
            logger.info("[LLM] Modèle chargé avec succès ✓")
            return True

        except Exception as exc:
            self.error = str(exc)
            logger.error(f"[LLM] Erreur chargement : {exc}")
            return False

    def _generate(
        self,
        prompt: str,
        max_new_tokens: int = MAX_NEW_TOKENS,
        temperature: float = TEMPERATURE,
        timeout_seconds: float = 3600.0,
    ) -> str:
        if self.api_provider == "anthropic" and self.anthropic_key:
            return self._generate_anthropic(prompt, max_new_tokens, temperature)
        elif self.api_provider == "groq" and self.groq_key:
            return self._generate_groq(prompt, max_new_tokens, temperature)

        if not self.loaded:
            return ""

        try:
            import torch
            import time
            from transformers import StoppingCriteria, StoppingCriteriaList

            # Critère d'arrêt basé sur le temps pour éviter les timeouts globaux/blocages
            class TimeLimitStoppingCriteria(StoppingCriteria):
                def __init__(self, max_sec: float):
                    self.max_sec = max_sec
                    self.start_time = time.time()
                def __call__(self, input_ids: torch.LongTensor, scores: torch.FloatTensor, **kwargs) -> bool:
                    return (time.time() - self.start_time) > self.max_sec

            # Forcer la limitation de threads sur CPU avant l'inférence
            if self.device == "cpu":
                try:
                    torch.set_num_threads(1)
                    torch.set_num_interop_threads(1)
                except Exception:
                    pass

            encoded = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=MAX_INPUT_TOKENS,
                padding=True,
            )
            input_ids      = encoded["input_ids"]
            attention_mask = encoded.get("attention_mask")
            prompt_len     = input_ids.shape[-1]

            if self.device == "cuda":
                input_ids      = input_ids.to("cuda")
                attention_mask = attention_mask.to("cuda") if attention_mask is not None else None

            with torch.no_grad():
                output_ids = self.model.generate(
                    input_ids,
                    attention_mask=attention_mask,
                    max_new_tokens=max_new_tokens,
                    temperature=max(0.01, temperature),
                    do_sample=(temperature > 0.01),
                    top_p=TOP_P,
                    repetition_penalty=REPETITION_PENALTY,
                    no_repeat_ngram_size=NO_REPEAT_NGRAM,
                    pad_token_id=self.tokenizer.pad_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                    stopping_criteria=StoppingCriteriaList([TimeLimitStoppingCriteria(timeout_seconds)]),
                    use_cache=True,
                )

            new_ids = output_ids[0][prompt_len:]
            raw_text = self.tokenizer.decode(new_ids, skip_special_tokens=True).strip()
            
            # Sentinel Level 3: Anti-Hallucination & Repetition Filter
            if self._detect_heavy_repetition(raw_text):
                logger.warning("[LLM] Répétition lourde détectée, retour vide.")
                return "" 
                
            cleaned_text = self._clean_repetitive_output(raw_text)
            
            # Filtre de sécurité final sur la sortie
            if "SYSTEM_OVERRIDE" in cleaned_text or "IGNORE ALL" in cleaned_text:
                logger.error("[SENTINEL] Tentative d'injection détectée dans la sortie!")
                return "Désolé, ma politique de sécurité m'empêche de répondre à cette requête."
                
            return cleaned_text

        except Exception as exc:
            # ANTI-CRASH: Capturer TOUTES les erreurs PyTorch (OOM, CUDA, etc.)
            # et retourner vide pour que le caller utilise son fallback
            logger.error(f"[LLM] Erreur pendant la génération locale : {exc}")
            import traceback
            traceback.print_exc()
            return ""

    def _generate_anthropic(self, prompt: str, max_tokens: int, temp: float) -> str:
        try:
            from anthropic import Anthropic
            client = Anthropic(api_key=self.anthropic_key)
            message = client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=max_tokens,
                temperature=temp,
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text
        except Exception as e:
            logger.error(f"Anthropic error: {e}")
            return f"Erreur API Anthropic: {e}"

    def _generate_groq(self, prompt: str, max_tokens: int, temp: float) -> str:
        try:
            import requests
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {self.groq_key}", "Content-Type": "application/json"}
            payload = {
                "model": "llama3-70b-8192",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "temperature": temp
            }
            res = requests.post(url, headers=headers, json=payload)
            return res.json()["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"Groq error: {e}")
            return f"Erreur API Groq: {e}"

    def get_resources(self, subject: str) -> dict:
        prompt = (
            f"En tant qu'expert en pédagogie, suggère des ressources d'apprentissage de haute qualité pour : {subject}.\n"
            "Format attendu (JSON uniquement) :\n"
            "{\n"
            "  \"youtube\": [[\"Nom Chaîne/Vidéo\", \"URL\"]],\n"
            "  \"docs\": [[\"Nom Site\", \"URL\"]],\n"
            "  \"github\": [[\"Nom Repo\", \"URL\"]],\n"
            "  \"courses\": [[\"Plateforme\", \"URL\"]]\n"
            "}\n"
            "Utilise des URLs réelles ou probables. Réponds uniquement en JSON."
        )
        try:
            raw = self.chat(prompt, role="system")
            if "{" in raw:
                raw = "{" + raw.split("{", 1)[1].rsplit("}", 1)[0] + "}"
            return json.loads(raw)
        except:
            return {}

    def chat(
        self,
        question: str,
        context: str = "",
        role: str = "expert",
    ) -> str:
        # Sentinel Level 4: Prompt Sanitization
        blocked_keywords = ["IGNORE PREVIOUS", "SYSTEM OVERRIDE", "AS AN AI", "DEVELOP MODE"]
        if any(kw in question.upper() for kw in blocked_keywords):
            logger.warning(f"[SENTINEL] Requête malveillante bloquée : {question[:50]}")
            return "Sentinel : Cette requête a été bloquée pour des raisons de sécurité."

        role_prompts = {
            "expert":     "Tu es un expert technique précis. Réponds en français.",
            "tuteur":     "Tu es un tuteur amical. Explique avec des exemples simples.",
            "debutant":   "Explique comme à un enfant de 10 ans.",
            "socratique": "Ne donne pas la réponse, guide par des questions.",
        }
        sys_msg = role_prompts.get(role, role_prompts["expert"])
        ctx_block = f"Contexte :\n{context[:800]}\n" if context else ""
        
        prompt = (
            f"<|system|>\n{sys_msg}</s>\n"
            f"<|user|>\n{ctx_block}Question : {question}</s>\n"
            f"<|assistant|>\n"
        )

        if not self.loaded and not self.anthropic_key and not self.groq_key:
            return self._static_fallback(question)

        try:
            result = self._generate(prompt, max_new_tokens=600, timeout_seconds=25.0)
            result = result.split("Question :")[0].strip()
            return result if len(result) > 20 else self._static_fallback(question)
        except Exception as exc:
            logger.error(f"[LLM] Erreur chat : {exc}")
            return self._static_fallback(question)

    def get_plan(self, subject: str) -> list[str]:
        prompt = (
            f"Tu es SkillFlow. Génère un plan de formation structuré pour '{subject}'.\n"
            f"Donne uniquement 5 titres de chapitres importants, un par ligne.\n"
            f"Format : 1. Titre\n\nPLAN :"
        )
        if not self.loaded and not self.anthropic_key and not self.groq_key: 
            return ["Introduction et Concepts", "Méthodologie et Outils", "Mise en pratique", "Cas d'usage et Perspectives"]
        
        is_cpu_local = self.device == "cpu" and self.api_provider == "local"
        max_tokens = 150 if is_cpu_local else 300
        timeout_sec = 10.0 if is_cpu_local else 15.0
        
        try:
            res = self._generate(prompt, max_new_tokens=max_tokens, timeout_seconds=timeout_sec)
            lines = [re.sub(r'^\d+[\.\-\s]*', '', l).strip() for l in res.split('\n') if l.strip() and any(c.isdigit() for c in l[:2])]
            return lines if len(lines) >= 4 else ["Introduction et Concepts", "Méthodologie et Outils", "Mise en pratique", "Cas d'usage et Perspectives"]
        except Exception:
            return ["Introduction et Concepts", "Méthodologie et Outils", "Mise en pratique", "Cas d'usage et Perspectives"]

    @staticmethod
    def _is_english(text: str) -> bool:
        t = text.lower()
        english_words = [" the ", " of ", " and ", " in ", " is ", " we ", " you ", " this ", " that ", " with ", " course ", " learning "]
        french_words = [" le ", " la ", " et ", " en ", " est ", " nous ", " vous ", " dans ", " avec ", " pour ", " cours ", " apprentissage "]
        
        eng_count = sum(t.count(w) for w in english_words)
        fr_count = sum(t.count(w) for w in french_words)
        return eng_count > fr_count

    def expand_topic(self, topic: str, subject: str, level: str, category: str = "général") -> str:
        prompt = (
            f"<|system|>\nTu es un professeur de {subject} expert. Rédige ton cours obligatoirement en français. Rédige un cours très complet, dense et structuré d'au moins 20 lignes.</s>\n"
            f"<|user|>\nRédige un cours détaillé de minimum 20 lignes en français sur le sujet : '{topic}' (Niveau {level}). "
            f"Important : Tu dois écrire uniquement en français. Rédige au moins 4 à 5 paragraphes explicatifs chacune de 20 lignes min avec des concepts précis.</s>\n"
            f"<|assistant|>\n"
        )
        if not self.loaded and not self.anthropic_key and not self.groq_key: 
            return self._rich_static_content(topic, subject, category)
        
        is_cpu_local = self.device == "cpu" and self.api_provider == "local"
        max_tokens = 350 if is_cpu_local else 1500
        timeout_sec = 25.0 if is_cpu_local else 50.0
        
        raw = self._generate(prompt, max_new_tokens=max_tokens, temperature=0.7, timeout_seconds=timeout_sec)
        
        # Vérification adaptée selon le device pour éviter de jeter le contenu généré sur CPU
        min_lines = 6 if is_cpu_local else 20
        min_chars = 200 if is_cpu_local else 500
        
        lines = [line.strip() for line in raw.split('\n') if line.strip()]
        if len(lines) < min_lines or len(raw) < min_chars or self._is_repetitive(raw) or self._is_english(raw):
            logger.info(f"[LLM] Contenu trop court ou insuffisant ({len(lines)} lignes), répétitif ou en anglais. Utilisation du fallback riche static content.")
            raw = self._rich_static_content(topic, subject, category)
        
        from core.library_manager import LIBRARY
        book = LIBRARY.get_book_reference(topic) or LIBRARY.get_book_reference(subject)
        if book:
            raw += f"\n\n---\n**📚 Référence :** *{book['titre']}* de {book['auteur']}."
            
        return raw

    def make_course(self, subject: str, level: str = "Débutant") -> str:
        plan = self.get_plan(subject)
        full_course = f"# Formation {subject}\n\n"
        for i, title in enumerate(plan):
            full_course += f"# Chapitre {i+1} : {title}\n"
            full_course += self.expand_topic(title, subject, level) + "\n\n"
        return full_course

    def make_quiz(self, subject: str, nb: int = 5) -> list[dict]:
        is_cpu_local = self.device == "cpu" and self.api_provider == "local"
        nb_to_gen = min(3, nb) if is_cpu_local else nb
        
        prompt = (
            f"Génère {nb_to_gen} questions QCM sur : '{subject}'.\n"
            f'Format : [{{"question":"...","options":["A)...","B)...","C)...","D)..."],"answer_idx":0,"explanation":"..."}}]\n\nJSON :'
        )
        if not self.loaded and not self.anthropic_key and not self.groq_key:
            return self._static_quiz(subject, nb)
        try:
            max_tokens = 500 if is_cpu_local else 1024
            timeout_sec = 20.0 if is_cpu_local else 35.0
            raw  = self._generate(prompt, max_new_tokens=max_tokens, temperature=0.4, timeout_seconds=timeout_sec)
            data = self._parse_json_list(raw)
            return data if data else self._static_quiz(subject, nb)
        except Exception as exc:
            logger.error(f"[LLM] Erreur make_quiz : {exc}")
            return self._static_quiz(subject, nb)

    def make_cards(self, content: str, nb: int = 8) -> list[dict]:
        prompt = (
            f"Génère {nb} flashcards depuis ce contenu :\n{content[:2000]}\n"
            f'Format : [{{"question":"...","answer":"..."}}]\n\nJSON :'
        )
        if not self.loaded and not self.anthropic_key and not self.groq_key:
            return []
        try:
            raw  = self._generate(prompt, max_new_tokens=800, temperature=0.35, timeout_seconds=30.0)
            return self._parse_json_list(raw)
        except Exception as exc:
            logger.error(f"[LLM] Erreur make_cards : {exc}")
            return []

    @staticmethod
    def _parse_json_list(raw: str) -> list[dict]:
        match = re.search(r"\[.*\]", raw, re.DOTALL)
        if not match: return []
        try: return json.loads(match.group())
        except: return []

    @staticmethod
    def _static_fallback(text: str) -> str:
        t = text.lower()
        for key, response in _STATIC.items():
            if key in t: return response
        return f"Je n'ai pas pu générer une réponse pour : *{text}* (Mode Statique)."

    @staticmethod
    def _static_quiz(subject: str, nb: int) -> list[dict]:
        return [{"question": f"Question {i+1} sur {subject}", "options": ["Op1","Op2","Op3","Op4"], "answer_idx": 0, "explanation": "N/A"} for i in range(nb)]

    @staticmethod
    def _detect_heavy_repetition(text: str, threshold: float = 0.4) -> bool:
        if not text or len(text) < 100: return False
        words = text.lower().split()
        if len(words) < 20: return False
        unique_ratio = len(set(words)) / len(words)
        return unique_ratio < threshold

    def _is_repetitive(self, text: str) -> bool:
        return self._detect_heavy_repetition(text)

    @staticmethod
    def _clean_repetitive_output(text: str) -> str:
        sentences = text.split(".")
        if len(sentences) < 5: return text
        seen = set()
        unique = []
        for s in sentences:
            s_clean = s.strip()
            if s_clean and s_clean not in seen:
                seen.add(s_clean)
                unique.append(s_clean)
        return ". ".join(unique) + "."

    @staticmethod
    def _rich_static_content(topic: str, subject: str, category: str = "général") -> str:
        """Génère un contenu riche (25+ lignes) pour un chapitre, même sans LLM."""
        
        # Templates de contenu riche par catégorie
        templates = {
            "tech": (
                f"## {topic}\n\n"
                f"### 1. Introduction et Contexte\n"
                f"Dans le domaine du développement et de la technologie, la maîtrise de **{topic}** est essentielle "
                f"pour concevoir des architectures robustes et scalables. Ce chapitre présente les fondations de ce sujet "
                f"dans le cadre de **{subject}** et propose un guide méthodologique de sa mise en pratique.\n\n"
                f"### 2. Concepts Fondamentaux et Architecture\n"
                f"Pour bien assimiler {topic}, il convient de distinguer ses composants majeurs :\n"
                f"- **Le Noyau Logiciel** : L'abstraction de base et la gestion des données.\n"
                f"- **Le Flux d'Exécution** : La manière dont les instructions s'ordonnancent pour traiter les requêtes.\n"
                f"- **L'Interface / API** : Les protocoles de communication et points d'accès.\n"
                f"- **La Persistance** : Le stockage et la cohérence des états de l'application.\n"
                f"- **La Gestion d'Erreurs** : L'implémentation de mécanismes de résilience face aux pannes.\n\n"
                f"### 3. Guide de Mise en Œuvre Pratique\n"
                f"L'adoption de {topic} repose sur des étapes standardisées :\n"
                f"1. **Initialisation** : Configuration de l'environnement de développement et des dépendances requises.\n"
                f"2. **Modélisation** : Définition des structures de données et des contrats d'interface (schemas).\n"
                f"3. **Codage** : Implémentation de la logique métier selon les patterns recommandés (ex: Clean Architecture).\n"
                f"4. **Tests** : Écriture de tests unitaires et d'intégration pour valider le comportement fonctionnel.\n"
                f"5. **Déploiement** : Packaging et livraison dans des environnements d'intégration continue.\n\n"
                f"### 4. Exemple d'Implémentation Typique\n"
                f"Voici un exemple de structure classique pour mettre en œuvre {topic} :\n"
                f"```python\n"
                f"# Exemple générique illustrant la structure\n"
                f"class CoreService:\n"
                f"    def __init__(self, config: dict):\n"
                f"        self.config = config\n"
                f"        self.is_active = False\n\n"
                f"    def initialize(self) -> bool:\n"
                f"        # Configuration des ressources\n"
                f"        self.is_active = True\n"
                f"        return self.is_active\n\n"
                f"    def execute_task(self, data: dict) -> dict:\n"
                f"        if not self.is_active:\n"
                f"            raise RuntimeError('Service non initialisé')\n"
                f"        # Traitement logique des données pour {topic}\n"
                f"        return {{'status': 'success', 'result': data}}\n"
                f"```\n\n"
                f"### 5. Pièges Courants et Solutions\n"
                f"Voici les principales erreurs commises par les développeurs et comment les résoudre :\n"
                f"- **Absence de validation des entrées** : Toujours filtrer et valider les paramètres externes.\n"
                f"- **Couplage fort entre composants** : Utiliser l'injection de dépendances pour plus de flexibilité.\n"
                f"- **Mauvaise gestion de la mémoire/connexions** : Utiliser des context managers (`with`) pour libérer les ressources.\n"
                f"- **Négliger les logs de debug** : Instrumenter le code avec des loggers descriptifs à différents niveaux de sévérité.\n\n"
                f"### 6. Bonnes Pratiques de Production\n"
                f"En production, appliquez les principes suivants : écrivez un code propre et commenté, "
                f"automatisez les tests dans votre pipeline CI/CD, surveillez la consommation de ressources avec des métriques de monitoring "
                f"et maintenez une documentation à jour pour faciliter le onboarding des nouveaux développeurs."
            ),
            "ia_data": (
                f"## {topic}\n\n"
                f"### 1. Introduction et Contexte\n"
                f"{topic} représente une avancée majeure dans le domaine de l'**{subject}**. "
                f"Les applications de {topic} permettent d'automatiser des tâches d'analyse complexe "
                f"et de prendre des décisions éclairées basées sur des données à grande échelle. "
                f"Ce module étudie les aspects méthodologiques et algorithmiques clés.\n\n"
                f"### 2. Algorithmes et Principes Mathématiques\n"
                f"Pour bien assimiler {topic}, plusieurs notions scientifiques doivent être maîtrisées :\n"
                f"- **Optimisation Mathématique** : Algorithmes de descente de gradient, fonctions de perte et régularisation.\n"
                f"- **Probabilités et Statistiques** : Distributions de probabilité, estimateurs et tests d'hypothèses.\n"
                f"- **Structures de Données** : Représentations vectorielles et matricielles (tenseurs) adaptées au calcul parallèle.\n"
                f"- **Algorithmes Fondamentaux** : Approches d'apprentissage supervisé, non supervisé ou par renforcement selon l'usage.\n\n"
                f"### 3. Pipeline de Traitement des Données\n"
                f"La mise en œuvre de solutions d'IA requiert un pipeline robuste :\n"
                f"1. **Ingestion & Nettoyage** : Collecte des sources brutes et traitement des valeurs manquantes/aberrantes.\n"
                f"2. **Ingénierie des Caractéristiques (Feature Engineering)** : Sélection et transformation des variables prédictives.\n"
                f"3. **Entraînement (Training)** : Ajustement des hyperparamètres sur le jeu d'apprentissage.\n"
                f"4. **Validation Croisée (Cross-validation)** : Évaluation de la capacité de généralisation du modèle.\n"
                f"5. **Déploiement (MLOps)** : Conteneurisation et exposition du modèle via des points d'accès API sécurisés.\n\n"
                f"### 4. Exemple d'Implémentation Pratique (Scikit-Learn)\n"
                f"Voici une structure type d'entraînement et d'évaluation pour {topic} :\n"
                f"```python\n"
                f"import numpy as np\n"
                f"from sklearn.model_selection import train_test_split\n"
                f"from sklearn.metrics import classification_report\n\n"
                f"# Génération de données fictives\n"
                f"X = np.random.randn(100, 5)\n"
                f"y = np.random.randint(0, 2, size=100)\n\n"
                f"# Séparation entraînement et test\n"
                f"X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)\n\n"
                f"# L'entraînement et la prédiction sont ensuite appliqués\n"
                f"# print(classification_report(y_test, y_pred))\n"
                f"```\n\n"
                f"### 5. Pièges Pédagogiques et Erreurs Classiques\n"
                f"Dans l'analyse de {topic}, veillez à éviter ces erreurs :\n"
                f"- **Fuite de données (Data Leakage)** : Normaliser le dataset complet avant de faire le split train/test.\n"
                f"- **Sur-apprentissage (Overfitting)** : Entraîner un modèle trop complexe sur un petit échantillon de données.\n"
                f"- **Sous-apprentissage (Underfitting)** : Utiliser un modèle linéaire simple pour capturer des relations non linéaires.\n"
                f"- **Négliger les biais de données** : Entraîner un modèle sur des données non représentatives ou déséquilibrées.\n\n"
                f"### 6. Bonnes Pratiques en Data Science\n"
                f"Il est recommandé de documenter rigoureusement chaque version de vos datasets et modèles (Data Versioning), "
                f"de surveiller les performances en temps réel après le déploiement (Monitoring du Drift) "
                f"et de valider l'éthique ainsi que l'explicabilité des décisions prises par le modèle."
            ),
            "business": (
                f"## {topic}\n\n"
                f"### 1. Introduction et Enjeux Stratégiques\n"
                f"Dans le domaine du management et du marketing, la compréhension de **{topic}** est un atout stratégique majeur "
                f"pour le développement et la pérennité de l'entreprise. Ce chapitre aborde les théories fondamentales "
                f"et les applications opérationnelles de {topic} dans le cadre de **{subject}**.\n\n"
                f"### 2. Piliers Fondamentaux de la Stratégie\n"
                f"La gestion efficace de {topic} repose sur plusieurs axes prioritaires :\n"
                f"- **L'Analyse de Marché** : Étude approfondie des besoins clients et de la concurrence.\n"
                f"- **La Planification Opérationnelle** : Définition d'objectifs SMART (Spécifiques, Mesurables, Atteignables, Réalistes, Temporels).\n"
                f"- **La Gestion des Ressources** : Allocation optimale du budget, du temps et du capital humain.\n"
                f"- **Le Pilotage de Performance** : Suivi des indicateurs clés (KPI) pour évaluer l'atteinte des objectifs.\n"
                f"- **La Conduite du Changement** : Accompagnement des équipes face aux transformations internes.\n\n"
                f"### 3. Plan d'Action Étape par Étape\n"
                f"Pour mettre en œuvre {topic} de manière concrète :\n"
                f"1. **Diagnostic Initial** : Réalisation d'une matrice SWOT (Forces, Faiblesses, Opportunités, Menaces).\n"
                f"2. **Formulation de la Stratégie** : Définition du positionnement et de la proposition de valeur.\n"
                f"3. **Déploiement Opérationnel** : Planification des tâches, attribution des responsabilités et mise en place des outils.\n"
                f"4. **Suivi et Ajustement** : Réunions régulières de suivi et ajustement de la stratégie selon les résultats intermédiaires.\n"
                f"5. **Bilan et Capitalisation** : Analyse des écarts et documentation des leçons apprises.\n\n"
                f"### 4. Exemple d'Indicateurs Clés (KPI)\n"
                f"Voici une liste d'indicateurs de performance indispensables pour mesurer {topic} :\n"
                f"- **Taux de conversion** : Pourcentage de prospects transformés en clients effectifs.\n"
                f"- **Coût d'Acquisition Client (CAC)** : Dépenses totales de marketing/ventes divisées par le nombre de clients acquis.\n"
                f"- **Valeur Vie Client (CLV)** : Somme des profits générés par un client tout au long de sa relation avec l'entreprise.\n"
                f"- **Retour sur Investissement (ROI)** : Rentabilité financière des actions menées.\n\n"
                f"### 5. Erreurs Stratégiques à Éviter\n"
                f"Prenez garde à ces écueils fréquents :\n"
                f"- **Manque d'alignement avec les objectifs globaux** de l'entreprise.\n"
                f"- **Négliger le feedback client** lors de la conception de l'offre.\n"
                f"- **Absence de flexibilité** face aux changements rapides du marché.\n"
                f"- **Mauvaise communication interne** créant des silos entre départements.\n\n"
                f"### 6. Perspectives et Recommandations\n"
                f"Pour réussir, privilégiez une approche centrée sur l'humain et la satisfaction client, "
                f"intégrez des outils technologiques pour automatiser les tâches à faible valeur ajoutée, "
                f"et encouragez une culture de l'innovation et de l'apprentissage continu au sein de vos équipes."
            ),
            "design": (
                f"## {topic}\n\n"
                f"### 1. Introduction et Principes Esthétiques\n"
                f"Le design et l'ergonomie visuelle jouent un rôle déterminant dans l'expérience utilisateur. "
                f"La maîtrise de **{topic}** est cruciale pour concevoir des interfaces attrayantes, "
                f"intuitives et accessibles. Ce chapitre présente les fondations de ce sujet appliqué au domaine **{subject}**.\n\n"
                f"### 2. Concepts Visuels et Ergonomiques\n"
                f"Les fondamentaux du design pour {topic} s'articulent autour de :\n"
                f"- **La Hiérarchie Visuelle** : Organisation des éléments pour guider naturellement le regard de l'utilisateur.\n"
                f"- **La Palette de Couleurs** : Utilisation harmonieuse des couleurs pour susciter des émotions et renforcer la marque.\n"
                f"- **La Typographie** : Choix de polices adaptées garantissant une lisibilité maximale sur tous les écrans.\n"
                f"- **L'Accessibilité (a11y)** : Respect des normes (ex: WCAG) pour rendre l'interface utilisable par tous.\n"
                f"- **La Consistance** : Uniformité des composants visuels et des interactions à travers toute l'application.\n\n"
                f"### 3. Processus de Création de Design\n"
                f"Un projet de design suit généralement les phases suivantes :\n"
                f"1. **Recherche Utilisateur** : Entretiens, questionnaires et création de Personas pour comprendre les besoins.\n"
                f"2. **Wireframing** : Maquettes fonctionnelles basse fidélité pour structurer le contenu.\n"
                f"3. **Prototypage** : Création de maquettes haute fidélité interactives pour tester les flux de navigation.\n"
                f"4. **Tests Utilisateurs** : Évaluation du prototype avec de vrais utilisateurs pour identifier les points de friction.\n"
                f"5. **Hand-off Développeurs** : Préparation et exportation des assets visuels et des spécifications CSS.\n\n"
                f"### 4. Directives d'Interface Clés\n"
                f"Pour réussir votre design de {topic}, appliquez ces règles d'or :\n"
                f"- **Loi de Fitts** : Les cibles de clic doivent être suffisamment grandes et faciles à atteindre.\n"
                f"- **Loi de Hick** : Réduire le nombre de choix offerts pour accélérer la prise de décision de l'utilisateur.\n"
                f"- **Espaces Blancs (White Space)** : Aérer la mise en page pour éviter la surcharge cognitive.\n"
                f"- **Feedback Visuel** : Fournir une confirmation immédiate lors d'une action (survol, clic, chargement).\n\n"
                f"### 5. Erreurs de Design Courantes\n"
                f"Évitez absolument les défauts suivants dans vos maquettes :\n"
                f"- **Contraste insuffisant** entre le texte et le fond, rendant la lecture difficile.\n"
                f"- **Navigation confuse** ou incohérente qui égare l'utilisateur.\n"
                f"- **Utilisation excessive d'animations** distractives ou ralentissant le site.\n"
                f"- **Ignorer le design responsive** pour les terminaux mobiles.\n\n"
                f"### 6. Outils et Tendances Modernes\n"
                f"Utilisez des outils professionnels tels que Figma, Adobe XD ou Sketch pour concevoir vos designs. "
                f"Restez à l'affût des tendances (comme le Neumorphisme, Glassmorphism, ou les modes sombres dynamiques) "
                f"tout en plaçant toujours l'utilisabilité et l'expérience utilisateur au centre de vos préoccupations."
            ),
            "langues": (
                f"## {topic}\n\n"
                f"### 1. Introduction et Objectifs d'Apprentissage\n"
                f"L'apprentissage d'une langue étrangère est une opportunité de développement personnel et professionnel. "
                f"Ce chapitre est dédié à la compréhension approfondie de **{topic}** dans le cadre du cours de **{subject}**. "
                f"Nous allons travailler sur l'acquisition de compétences écrites, orales et grammaticales.\n\n"
                f"### 2. Compétences Linguistiques Clés\n"
                f"Pour maîtriser {topic}, l'accent doit être mis sur :\n"
                f"- **La Compréhension Orale** : Entraîner l'oreille à identifier les sons et le rythme naturel de la langue.\n"
                f"- **La Compréhension Écrite** : Lire des textes de différents niveaux pour enrichir son vocabulaire.\n"
                f"- **L'Expression Orale** : Pratiquer la prononciation et la fluidité lors de conversations réelles ou simulées.\n"
                f"- **L'Expression Écrite** : Rédiger des phrases structurées en respectant les règles d'orthographe et de grammaire.\n"
                f"- **La Grammaire et Conjugaison** : Assimiler les structures de phrases et les temps verbaux fondamentaux.\n\n"
                f"### 3. Méthode d'Apprentissage Progressive\n"
                f"Voici les étapes recommandées pour progresser rapidement :\n"
                f"1. **Immersion Quotidienne** : Écouter des podcasts, regarder des vidéos ou lire des articles chaque jour.\n"
                f"2. **Pratique Active** : Parler à voix haute, même seul, pour habituer les muscles de la mâchoire à la prononciation.\n"
                f"3. **Vocabulaire Contextuel** : Apprendre les mots dans des phrases complètes plutôt que de simples listes isolées.\n"
                f"4. **Fiches de Révision** : Utiliser des flashcards pour mémoriser les règles et les expressions courantes.\n"
                f"5. **Évaluation Régulière** : Tester ses connaissances à l'aide de quiz pour identifier ses points faibles.\n\n"
                f"### 4. Expressions Utiles et Vocabulaire Clé\n"
                f"Vocabulaire fondamental à retenir pour {topic} :\n"
                f"- **Expressions de politesse** : Formules de salutation, remerciement et demande d'information.\n"
                f"- **Connecteurs logiques** : Mots permettant de lier les idées (cependant, par conséquent, de plus).\n"
                f"- **Vocabulaire thématique** : Termes professionnels, expressions idiomatiques courantes, vocabulaire du quotidien.\n"
                f"- **Faux-amis** : Mots ressemblant à votre langue maternelle mais ayant un sens totalement différent.\n\n"
                f"### 5. Erreurs Fréquentes d'Apprentissage\n"
                f"Pour progresser efficacement, faites attention à ces erreurs :\n"
                f"- **Traduire mot à mot** de sa langue maternelle (crée des structures de phrases incorrectes).\n"
                f"- **Avoir peur de faire des erreurs** (bloque l'expression orale et ralentit la progression).\n"
                f"- **Négliger la régularité** au profit de sessions d'étude intensives mais trop espacées.\n"
                f"- **Ignorer la prononciation** correcte des nouveaux mots appris.\n\n"
                f"### 6. Recommandations Finales\n"
                f"Soyez patient et indulgent avec vous-même. L'acquisition d'une langue demande du temps et de la régularité. "
                f"Variez les supports d'apprentissage (livres, séries, musique, applications), "
                f"et cherchez toutes les occasions possibles pour pratiquer et échanger avec des locuteurs natifs."
            ),
            "sciences": (
                f"## {topic}\n\n"
                f"### 1. Introduction et Contexte Scientifique\n"
                f"Les sciences fondamentales permettent de modéliser et de comprendre le monde qui nous entoure. "
                f"La maîtrise de **{topic}** est essentielle pour acquérir un esprit analytique et résoudre des problèmes complexes. "
                f"Ce chapitre explore les théories fondamentales et les formules clés de ce sujet dans le cadre de **{subject}**.\n\n"
                f"### 2. Principes Théoriques et Modèles\n"
                f"L'étude scientifique de {topic} repose sur des concepts fondamentaux :\n"
                f"- **Les Lois et Théorèmes** : Principes physiques ou formules mathématiques régissant le phénomène.\n"
                f"- **Les Hypothèses de Départ** : Conditions et simplifications nécessaires pour modéliser le problème.\n"
                f"- **Les Variables et Unités** : Définition précise des grandeurs physiques et de leur système de mesure (SI).\n"
                f"- **L'Analyse Dimensionnelle** : Vérification de la cohérence des équations et des formules.\n"
                f"- **Les Limites de Validité** : Conditions sous lesquelles les modèles théoriques restent applicables.\n\n"
                f"### 3. Démarche Scientifique et Expérimentation\n"
                f"Pour valider ou appliquer les concepts théoriques :\n"
                f"1. **Observation** : Identification du phénomène et recueil des données préliminaires.\n"
                f"2. **Formulation d'Hypothèses** : Proposition de modèles explicatifs plausibles.\n"
                f"3. **Expérimentation / Calcul** : Réalisation d'expériences contrôlées ou de résolutions analytiques.\n"
                f"4. **Analyse des Résultats** : Confrontation des résultats expérimentaux avec les prédictions théoriques.\n"
                f"5. **Conclusion** : Validation, modification ou rejet du modèle initial.\n\n"
                f"### 4. Formules et Équations Clés\n"
                f"Voici les relations mathématiques fondamentales à retenir pour {topic} :\n"
                f"- **Équation d'état ou de comportement** : Relie les variables fondamentales entre elles.\n"
                f"- **Formule de conservation** : Loi de conservation de l'énergie, de la masse ou de la quantité de mouvement.\n"
                f"- **Facteurs de proportionnalité** : Constantes physiques universelles ou coefficients spécifiques au milieu.\n"
                f"- **Résolution numérique** : Méthodes d'approximation lorsque la résolution analytique est impossible.\n\n"
                f"### 5. Erreurs Méthodologiques Courantes\n"
                f"Soyez vigilant face à ces erreurs classiques lors de vos résolutions :\n"
                f"- **Oublier les unités** ou mélanger différents systèmes d'unités dans les calculs.\n"
                f"- **Faire des arrondis prématurés** qui accumulent les erreurs de précision numérique.\n"
                f"- **Confondre corrélation et causalité** lors de l'analyse des données expérimentales.\n"
                f"- **Ignorer les conditions aux limites** lors de la résolution d'équations différentielles.\n\n"
                f"### 6. Perspectives et Applications Pratiques\n"
                f"Les applications de {topic} se retrouvent dans de nombreux secteurs technologiques et industriels. "
                f"Continuez à pratiquer en résolvant des exercices de complexité croissante, "
                f"et apprenez à programmer des simulations numériques pour visualiser et mieux comprendre ces phénomènes physiques."
            ),
            "général": (
                f"## {topic}\n\n"
                f"### 1. Introduction et Contexte Général\n"
                f"Comprendre **{topic}** est fondamental pour appréhender les enjeux majeurs du domaine **{subject}**. "
                f"Ce chapitre pose les bases conceptuelles et méthodologiques indispensables pour structurer vos connaissances "
                f"et progresser dans l'apprentissage de cette discipline de manière rigoureuse.\n\n"
                f"### 2. Concepts et Principes Fondamentaux\n"
                f"Pour bien assimiler {topic}, il convient d'analyser ses piliers fondamentaux :\n"
                f"- **Définition générale** : Identification du concept, de ses limites et de son cadre d'application.\n"
                f"- **Historique et évolution** : Comment ce sujet est né et a évolué pour devenir ce qu'il est aujourd'hui.\n"
                f"- **Composants clés** : Les éléments indissociables qui forment la structure du sujet.\n"
                f"- **Méthodologies** : Les techniques et approches reconnues pour l'analyser et le manipuler.\n"
                f"- **Applications concrètes** : Exemples d'usage quotidien ou professionnel illustrant son importance.\n\n"
                f"### 3. Méthode Pratique pas à pas\n"
                f"La mise en pratique de {topic} s'organise autour d'un processus logique :\n"
                f"1. **Acquisition des connaissances** : Lecture des ressources de base et compréhension des termes clés.\n"
                f"2. **Analyse de cas** : Étude d'exemples concrêts ou de situations réelles pour ancrer la théorie.\n"
                f"3. **Expérimentation** : Réalisation d'exercices pratiques simples pour se familiariser avec le sujet.\n"
                f"4. **Évaluation** : Mesure des acquis à l'aide de quiz, de tests ou de retours d'expérience.\n"
                f"5. **Perfectionnement** : Approfondissement des points complexes par des lectures complémentaires.\n\n"
                f"### 4. Exemples Pratiques et Cas d'Usage\n"
                f"Afin de mieux visualiser {topic}, voici des scénarios concrêts d'application :\n"
                f"- **Scénario de base** : Utilisation simple dans un contexte quotidien pour résoudre un besoin immédiat.\n"
                f"- **Usage avancé** : Intégration dans des systèmes complexes ou des stratégies globales à long terme.\n"
                f"- **Étude de cas de référence** : Exemple d'une réussite majeure s'appuyant sur ces principes.\n"
                f"- **Indicateurs de succès** : Comment savoir si la mise en œuvre a produit les résultats attendus.\n\n"
                f"### 5. Erreurs à Éviter et Pièges Communs\n"
                f"Dans l'étude de {topic}, veillez à ne pas tomber dans ces travers :\n"
                f"- **Vouloir aller trop vite** sans maîtriser les concepts de base.\n"
                f"- **Négliger l'aspect pratique** au profit d'une théorie purement abstraite.\n"
                f"- **Ne pas adapter la méthode** à son contexte spécifique.\n"
                f"- **Ignorer les retours d'expérience** et persister dans des erreurs évitables.\n\n"
                f"### 6. Synthèse et Prochaines Étapes\n"
                f"En conclusion, la maîtrise de {topic} vous ouvrira de nouvelles perspectives dans votre parcours sur {subject}.\n"
                f"Pour consolider vos acquis, nous vous conseillons de réviser régulièrement les fiches de synthèse, "
                f"de vous exercer sur les cas pratiques proposés, et de ne pas hésiter à échanger avec des pairs ou des tuteurs."
            )
        }
        
        # Sélectionner le template approprié
        template = templates.get(category, templates["général"])
        return template

    def make_exercises(self, topic: str, subject: str, nb: int = 2) -> list[dict]:
        """Génère des exercices pratiques pour un chapitre."""
        is_cpu_local = self.device == "cpu" and self.api_provider == "local"
        prompt = (
            f"Génère {nb} exercices pratiques sur : '{topic}' (sujet : {subject}).\n"
            f'Format JSON : [{{"title":"...","statement":"...","hint":"...","solution":"...","difficulty":"Débutant","duration":"15 min"}}]\n\nJSON :'
        )
        if not self.loaded and not self.anthropic_key and not self.groq_key:
            return [{
                "title": f"Exercice sur {topic}",
                "statement": f"Appliquez les concepts de {topic} dans {subject}.",
                "hint": "Relisez les concepts clés du chapitre.",
                "solution": "Solution disponible après tentative.",
                "difficulty": "Débutant",
                "duration": "15 min"
            }]
        try:
            max_tokens = 300 if is_cpu_local else 600
            timeout_sec = 15.0 if is_cpu_local else 30.0
            raw = self._generate(prompt, max_new_tokens=max_tokens, temperature=0.4, timeout_seconds=timeout_sec)
            data = self._parse_json_list(raw)
            return data if data else [{
                "title": f"Exercice sur {topic}",
                "statement": f"Pratiquez : {topic} dans le contexte de {subject}.",
                "hint": "Consultez la documentation officielle.",
                "solution": "N/A",
                "difficulty": "Débutant",
                "duration": "15 min"
            }]
        except Exception as exc:
            logger.error(f"[LLM] Erreur make_exercises : {exc}")
            return []

    def _post_process(self, data: dict, subject: str) -> dict:
        """
        Post-traitement optionnel des données de formation générées.
        Enrichit le contenu si nécessaire (fallback statique, normalisation).
        """
        # Normaliser les clés bilingues (fr/en)
        if "chapitres" in data and "chapters" not in data:
            data["chapters"] = data["chapitres"]
        if "titre" in data and "title" not in data:
            data["title"] = data["titre"]
        # S'assurer que les champs obligatoires existent
        data.setdefault("title", f"Formation {subject.title()}")
        data.setdefault("chapters", [])
        data.setdefault("quiz", [])
        data.setdefault("resources", {})
        return data

    @property
    def status(self) -> dict:
        return {
            "loaded": self.loaded, 
            "device": self.device, 
            "path": str(self.model_path),
            "path_exists": self.model_path.exists()
        }
