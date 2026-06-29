#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW — PIPELINE D'EXTRACTION & PRÉPARATION FINE-TUNING
============================================================
Étape 1 : Extrait le contenu de vos fichiers existants (PDF, DOCX, PPTX)
Étape 2 : Structure les données en paires prompt/completion pour fine-tuning
Étape 3 : Génère training_data.json et training_data.jsonl prêts à l'emploi

Usage :
    python pipeline_extraction.py --data_dir data/00_raw --output_dir data/01_processed

Structure attendue dans data/00_raw :
    evaluations/   → qcm_formation.pdf
    exercices/     → corrections.pdf, exercices_java.docx, exercices_python.docx
    formations_entreprise/ → formation_java_5j.*, formation_python_*.*, template_plan.pptx
"""

import os
import re
import json
import argparse
import logging
from pathlib import Path
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("skillflow-pipeline")


# ==============================================================================
# EXTRACTEURS
# ==============================================================================

def extraire_pdf(chemin: Path) -> str:
    """Extrait le texte d'un PDF avec pdfplumber (meilleur pour layout)."""
    try:
        import pdfplumber
        texte = []
        with pdfplumber.open(str(chemin)) as pdf:
            for i, page in enumerate(pdf.pages):
                t = page.extract_text()
                if t:
                    texte.append(f"[PAGE {i+1}]\n{t}")
        result = "\n\n".join(texte)
        log.info(f"✅ PDF extrait : {chemin.name} ({len(result)} caractères)")
        return result
    except Exception as e:
        log.warning(f"⚠️  pdfplumber échoué pour {chemin.name}, essai pypdf : {e}")
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(chemin))
            texte = "\n".join(p.extract_text() or "" for p in reader.pages)
            log.info(f"✅ PDF extrait via pypdf : {chemin.name}")
            return texte
        except Exception as e2:
            log.error(f"❌ Impossible d'extraire {chemin.name} : {e2}")
            return ""


def extraire_docx(chemin: Path) -> str:
    """Extrait le texte d'un fichier Word (.docx)."""
    try:
        from docx import Document
        doc = Document(str(chemin))
        paragraphes = [p.text for p in doc.paragraphs if p.text.strip()]
        # Inclut aussi les tableaux
        for table in doc.tables:
            for row in table.rows:
                ligne = " | ".join(c.text.strip() for c in row.cells if c.text.strip())
                if ligne:
                    paragraphes.append(ligne)
        result = "\n".join(paragraphes)
        log.info(f"✅ DOCX extrait : {chemin.name} ({len(result)} caractères)")
        return result
    except Exception as e:
        log.error(f"❌ Impossible d'extraire {chemin.name} : {e}")
        return ""


def extraire_pptx(chemin: Path) -> dict:
    """
    Extrait texte et structure d'un fichier PowerPoint.
    Retourne un dict avec slides et métadonnées.
    """
    try:
        from pptx import Presentation
        prs = Presentation(str(chemin))
        slides_data = []
        for i, slide in enumerate(prs.slides):
            contenu_slide = {"numero": i + 1, "titre": "", "corps": []}
            for shape in slide.shapes:
                if not shape.has_text_frame:
                    continue
                texte = shape.text_frame.text.strip()
                if not texte:
                    continue
                # Le premier shape avec texte = titre probable
                if not contenu_slide["titre"] and shape.shape_type in (13, 14, 15, 1):
                    contenu_slide["titre"] = texte
                else:
                    contenu_slide["corps"].append(texte)
            slides_data.append(contenu_slide)
        log.info(f"✅ PPTX extrait : {chemin.name} ({len(slides_data)} slides)")
        return {"fichier": chemin.name, "slides": slides_data}
    except Exception as e:
        log.error(f"❌ Impossible d'extraire {chemin.name} : {e}")
        return {}


# ==============================================================================
# PARSERS SPÉCIALISÉS (structure métier SkillFlow)
# ==============================================================================

def parser_qcm(texte: str) -> list[dict]:
    """
    Transforme un QCM extrait en paires prompt/completion pour fine-tuning.
    Format attendu : questions numérotées avec options A/B/C/D et réponse.
    """
    exemples = []
    # Découpe par question (numérotée)
    questions = re.split(r'\n(?=\d+[\.\)]\s)', texte)
    for bloc in questions:
        bloc = bloc.strip()
        if len(bloc) < 20:
            continue
        # Cherche une réponse explicite
        match_rep = re.search(
            r'[Rr]éponse\s*:?\s*([A-D][\.\)]?\s*.{0,80})', bloc
        )
        if match_rep:
            prompt = bloc[:match_rep.start()].strip()
            completion = match_rep.group(0).strip()
        else:
            prompt = bloc
            completion = "Voir correction."

        if len(prompt) > 30:
            exemples.append({
                "prompt": f"Question de QCM formation :\n{prompt}\nRéponse :",
                "completion": f" {completion}",
                "source": "qcm_formation",
                "type": "qcm"
            })
    log.info(f"  → {len(exemples)} exemples QCM générés")
    return exemples


def parser_exercices(texte: str, sujet: str = "programmation") -> list[dict]:
    """
    Transforme des exercices + corrections en paires prompt/completion.
    """
    exemples = []
    # Découpe par exercice
    blocs = re.split(r'\n(?=[Ee]xercice\s+\d+|##\s+[Ee]xercice)', texte)
    for bloc in blocs:
        bloc = bloc.strip()
        if len(bloc) < 50:
            continue
        # Cherche la correction dans le bloc
        match_cor = re.search(
            r'(?:[Cc]orrection|[Ss]olution|[Rr]éponse)\s*:?\s*([\s\S]+)', bloc
        )
        if match_cor:
            enonce = bloc[:match_cor.start()].strip()
            correction = match_cor.group(1).strip()[:600]
        else:
            enonce = bloc
            correction = "Solution à développer selon les concepts vus en cours."

        if len(enonce) > 40:
            exemples.append({
                "prompt": (
                    f"Exercice de {sujet} :\n{enonce}\n\n"
                    "Fournis une solution complète avec explications :"
                ),
                "completion": f" {correction}",
                "source": f"exercices_{sujet}",
                "type": "exercice"
            })
    log.info(f"  → {len(exemples)} exemples exercices ({sujet}) générés")
    return exemples


def parser_formation(texte: str, sujet: str, duree: int = 5) -> list[dict]:
    """
    Transforme une formation complète en paires prompt/completion.
    Crée un exemple par section détectée.
    """
    exemples = []

    # Exemple 1 : formation complète
    exemples.append({
        "prompt": (
            f"Génère une formation complète sur {sujet} "
            f"pour niveau intermédiaire sur {duree} jours.\n"
            f"FORMATION {sujet.upper()} :"
        ),
        "completion": f" {texte[:1500]}",
        "source": f"formation_{sujet}",
        "type": "formation_complete"
    })

    # Exemple 2 : sections individuelles
    sections = re.split(r'\n(?=#{1,3}\s|\d+\.\s+[A-ZÉÈÊÀÙ])', texte)
    for section in sections[1:]:  # Skip première section (souvent titre)
        section = section.strip()
        if len(section) < 100:
            continue
        # Titre de section
        titre_match = re.match(r'(#{1,3}\s+.+|\d+\.\s+.+)', section)
        titre = titre_match.group(1).strip() if titre_match else f"Section de {sujet}"
        corps = section[len(titre_match.group(0)):].strip() if titre_match else section

        if len(corps) > 80:
            exemples.append({
                "prompt": (
                    f"Dans une formation {sujet}, développe la section : {titre}\n"
                    "Contenu détaillé :"
                ),
                "completion": f" {corps[:800]}",
                "source": f"formation_{sujet}",
                "type": "section_formation"
            })

    log.info(f"  → {len(exemples)} exemples formation ({sujet}) générés")
    return exemples


def parser_template_pptx(data_pptx: dict) -> list[dict]:
    """
    Extrait la structure du template PPTX pour guider la génération.
    """
    exemples = []
    if not data_pptx or "slides" not in data_pptx:
        return exemples

    slides = data_pptx["slides"]
    structure = "\n".join(
        f"Slide {s['numero']} — {s['titre']}: {'; '.join(s['corps'][:2])}"
        for s in slides if s['titre']
    )

    exemples.append({
        "prompt": (
            "Donne la structure d'une formation professionnelle en slides :\n"
            "Structure de présentation :"
        ),
        "completion": f" {structure}",
        "source": "template_plan",
        "type": "structure_pptx"
    })
    log.info(f"  → {len(exemples)} exemples template PPTX générés")
    return exemples


# ==============================================================================
# PIPELINE PRINCIPAL
# ==============================================================================

def detecter_sujet(nom_fichier: str) -> str:
    """Infère le sujet depuis le nom du fichier."""
    nom = nom_fichier.lower()
    for sujet in ["python", "java", "react", "javascript", "sql", "machine_learning", "ml"]:
        if sujet in nom:
            return sujet.replace("_", " ")
    return "programmation"


def detecter_duree(nom_fichier: str) -> int:
    """Infère la durée depuis le nom du fichier (ex: formation_java_5j → 5)."""
    match = re.search(r'(\d+)j', nom_fichier.lower())
    return int(match.group(1)) if match else 5


def scanner_et_extraire(data_dir: Path) -> list[dict]:
    """
    Scanne récursivement data_dir, extrait et structure tous les fichiers.
    """
    tous_exemples = []
    stats = {"pdf": 0, "docx": 0, "pptx": 0, "skipped": 0}

    fichiers = list(data_dir.rglob("*"))
    log.info(f"📂 Scan de {data_dir} : {len(fichiers)} fichiers trouvés")

    for fichier in fichiers:
        if not fichier.is_file():
            continue

        ext = fichier.suffix.lower()
        nom = fichier.stem.lower()
        sujet = detecter_sujet(fichier.name)
        duree = detecter_duree(fichier.name)

        # ── PDF ──────────────────────────────────────────────────────────────
        if ext == ".pdf":
            texte = extraire_pdf(fichier)
            if not texte:
                stats["skipped"] += 1
                continue
            stats["pdf"] += 1

            if "qcm" in nom or "evaluation" in nom:
                tous_exemples.extend(parser_qcm(texte))
            elif "correction" in nom or "exercice" in nom:
                tous_exemples.extend(parser_exercices(texte, sujet))
            else:
                tous_exemples.extend(parser_formation(texte, sujet, duree))

        # ── DOCX ─────────────────────────────────────────────────────────────
        elif ext == ".docx":
            texte = extraire_docx(fichier)
            if not texte:
                stats["skipped"] += 1
                continue
            stats["docx"] += 1

            if "exercice" in nom or "correction" in nom:
                tous_exemples.extend(parser_exercices(texte, sujet))
            else:
                tous_exemples.extend(parser_formation(texte, sujet, duree))

        # ── PPTX ─────────────────────────────────────────────────────────────
        elif ext == ".pptx":
            data = extraire_pptx(fichier)
            if not data:
                stats["skipped"] += 1
                continue
            stats["pptx"] += 1
            tous_exemples.extend(parser_template_pptx(data))

        else:
            stats["skipped"] += 1

    log.info(
        f"\n📊 RÉSUMÉ EXTRACTION :\n"
        f"   PDF traités     : {stats['pdf']}\n"
        f"   DOCX traités    : {stats['docx']}\n"
        f"   PPTX traités    : {stats['pptx']}\n"
        f"   Ignorés         : {stats['skipped']}\n"
        f"   Total exemples  : {len(tous_exemples)}"
    )
    return tous_exemples


def sauvegarder_datasets(exemples: list[dict], output_dir: Path) -> None:
    """
    Sauvegarde les données en 3 formats :
    - training_data_new.json     → format lisible
    - training_data_new.jsonl    → format HuggingFace Trainer
    - training_stats.json        → statistiques du dataset
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    # Séparation train/val (90/10)
    split = int(len(exemples) * 0.9)
    train = exemples[:split]
    val   = exemples[split:]

    # JSON lisible
    with open(output_dir / "training_data_new.json", "w", encoding="utf-8") as f:
        json.dump({"train": train, "validation": val}, f, ensure_ascii=False, indent=2)

    # JSONL pour HuggingFace
    with open(output_dir / "training_data_new.jsonl", "w", encoding="utf-8") as f:
        for ex in train:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")

    # Stats
    types = {}
    sources = {}
    for ex in exemples:
        types[ex.get("type", "?")] = types.get(ex.get("type", "?"), 0) + 1
        sources[ex.get("source", "?")] = sources.get(ex.get("source", "?"), 0) + 1

    stats = {
        "date_generation": datetime.now().isoformat(),
        "total_exemples": len(exemples),
        "train": len(train),
        "validation": len(val),
        "repartition_types": types,
        "repartition_sources": sources,
        "longueur_moyenne_prompt": int(
            sum(len(e["prompt"]) for e in exemples) / max(len(exemples), 1)
        ),
        "longueur_moyenne_completion": int(
            sum(len(e["completion"]) for e in exemples) / max(len(exemples), 1)
        ),
    }

    with open(output_dir / "training_stats.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    log.info(f"\n✅ DATASETS SAUVEGARDÉS dans {output_dir} :")
    log.info(f"   training_data_new.json   → {len(exemples)} exemples")
    log.info(f"   training_data_new.jsonl  → {len(train)} exemples train")
    log.info(f"   training_stats.json      → statistiques complètes")
    log.info(f"\n   Types : {types}")
    log.info(f"   Sources : {sources}")


# ==============================================================================
# SCRIPT DE TOKENISATION (prêt pour HuggingFace Trainer)
# ==============================================================================

SCRIPT_TOKENISATION = '''#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW — TOKENISATION POUR FINE-TUNING
==========================================
À lancer APRÈS pipeline_extraction.py.
Produit train.pt et val.pt dans data/02_tokenized/.

Usage:
    python tokenize_dataset.py \\
        --model_path models/checkpoint-4 \\
        --data_path data/01_processed/training_data_new.jsonl \\
        --output_dir data/02_tokenized \\
        --max_length 512
"""

import json
import torch
import argparse
from pathlib import Path
from transformers import AutoTokenizer

def tokeniser(model_path, data_path, output_dir, max_length=512):
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    data_path = Path(data_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    exemples = []
    with open(data_path, "r", encoding="utf-8") as f:
        for ligne in f:
            ex = json.loads(ligne.strip())
            texte = ex["prompt"] + ex["completion"]
            exemples.append(texte)

    print(f"Tokenisation de {len(exemples)} exemples...")
    encodings = tokenizer(
        exemples,
        truncation=True,
        max_length=max_length,
        padding="max_length",
        return_tensors="pt"
    )

    split = int(len(exemples) * 0.9)
    torch.save(
        {"input_ids": encodings["input_ids"][:split],
         "attention_mask": encodings["attention_mask"][:split]},
        output_dir / "train.pt"
    )
    torch.save(
        {"input_ids": encodings["input_ids"][split:],
         "attention_mask": encodings["attention_mask"][split:]},
        output_dir / "val.pt"
    )
    print(f"✅ train.pt ({split} ex.) et val.pt ({len(exemples)-split} ex.) sauvegardés.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_path",  default="models/checkpoint-4")
    parser.add_argument("--data_path",   default="data/01_processed/training_data_new.jsonl")
    parser.add_argument("--output_dir",  default="data/02_tokenized")
    parser.add_argument("--max_length",  type=int, default=512)
    args = parser.parse_args()
    tokeniser(args.model_path, args.data_path, args.output_dir, args.max_length)
'''

SCRIPT_FINETUNING = '''#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW — FINE-TUNING SUR VOS DONNÉES
========================================
Lance le fine-tuning de checkpoint-4 sur vos formations extraites.

Usage:
    python finetune.py \\
        --model_path models/checkpoint-4 \\
        --train_data data/02_tokenized/train.pt \\
        --val_data   data/02_tokenized/val.pt \\
        --output_dir models/checkpoint-5 \\
        --epochs 3 --batch_size 2 --lr 2e-5

Conseils:
    - epochs=3  suffit pour un petit dataset (<1000 exemples)
    - batch_size=2 avec gradient_accumulation=4 = batch effectif de 8
    - Sauvegardes automatiques toutes les 50 steps dans output_dir/
"""

import torch
import argparse
from pathlib import Path
from transformers import (
    AutoModelForCausalLM, AutoTokenizer,
    TrainingArguments, Trainer, DataCollatorForLanguageModeling
)
from torch.utils.data import Dataset


class FormationDataset(Dataset):
    def __init__(self, path):
        data = torch.load(path)
        self.input_ids      = data["input_ids"]
        self.attention_mask = data["attention_mask"]

    def __len__(self):
        return len(self.input_ids)

    def __getitem__(self, idx):
        return {
            "input_ids":      self.input_ids[idx],
            "attention_mask": self.attention_mask[idx],
            "labels":         self.input_ids[idx].clone(),
        }


def finetune(args):
    print(f"Chargement du modèle depuis {args.model_path}...")
    tokenizer = AutoTokenizer.from_pretrained(args.model_path)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        args.model_path,
        torch_dtype=torch.float32,
        low_cpu_mem_usage=True,
    )

    train_dataset = FormationDataset(args.train_data)
    val_dataset   = FormationDataset(args.val_data)
    print(f"Dataset train: {len(train_dataset)} ex. | val: {len(val_dataset)} ex.")

    training_args = TrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=4,
        learning_rate=args.lr,
        weight_decay=0.01,
        warmup_steps=50,
        logging_steps=10,
        save_steps=50,
        eval_steps=50,
        evaluation_strategy="steps",
        save_total_limit=3,
        load_best_model_at_end=True,
        fp16=False,  # CPU — désactiver fp16
        report_to="none",
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False),
    )

    print("Démarrage du fine-tuning...")
    trainer.train()
    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    print(f"✅ Modèle fine-tuné sauvegardé dans {args.output_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_path",  default="models/checkpoint-4")
    parser.add_argument("--train_data",  default="data/02_tokenized/train.pt")
    parser.add_argument("--val_data",    default="data/02_tokenized/val.pt")
    parser.add_argument("--output_dir",  default="models/checkpoint-5")
    parser.add_argument("--epochs",      type=int,   default=3)
    parser.add_argument("--batch_size",  type=int,   default=2)
    parser.add_argument("--lr",          type=float, default=2e-5)
    args = parser.parse_args()
    finetune(args)
'''


def generer_scripts_annexes(output_dir: Path) -> None:
    """Génère les scripts de tokenisation et fine-tuning."""
    (output_dir / "tokenize_dataset.py").write_text(SCRIPT_TOKENISATION, encoding="utf-8")
    (output_dir / "finetune.py").write_text(SCRIPT_FINETUNING, encoding="utf-8")
    log.info("✅ Scripts annexes générés : tokenize_dataset.py, finetune.py")


# ==============================================================================
# MAIN
# ==============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="SkillFlow — Pipeline extraction & préparation fine-tuning"
    )
    parser.add_argument(
        "--data_dir",
        default="data/00_raw",
        help="Dossier contenant vos fichiers source (PDF, DOCX, PPTX)"
    )
    parser.add_argument(
        "--output_dir",
        default="data/01_processed",
        help="Dossier de sortie pour les données structurées"
    )
    parser.add_argument(
        "--scripts_dir",
        default=".",
        help="Dossier où placer les scripts tokenize et finetune"
    )
    args = parser.parse_args()

    data_dir   = Path(args.data_dir)
    output_dir = Path(args.output_dir)
    scripts_dir = Path(args.scripts_dir)

    log.info("=" * 60)
    log.info("  SKILLFLOW — Pipeline Extraction & Fine-Tuning")
    log.info("=" * 60)

    if not data_dir.exists():
        log.error(f"❌ Dossier source introuvable : {data_dir}")
        log.info(f"   Créez le dossier et placez-y vos PDF, DOCX, PPTX.")
        return

    # Étape 1 : extraction
    log.info(f"\n📂 ÉTAPE 1 — Extraction depuis {data_dir}")
    exemples = scanner_et_extraire(data_dir)

    if not exemples:
        log.warning("⚠️  Aucun exemple extrait. Vérifiez vos fichiers source.")
        return

    # Étape 2 : sauvegarde datasets
    log.info(f"\n💾 ÉTAPE 2 — Sauvegarde des datasets dans {output_dir}")
    sauvegarder_datasets(exemples, output_dir)

    # Étape 3 : génération scripts
    log.info(f"\n⚙️  ÉTAPE 3 — Génération des scripts dans {scripts_dir}")
    generer_scripts_annexes(scripts_dir)

    log.info("\n" + "=" * 60)
    log.info("  🎉 PIPELINE TERMINÉ — Prochaines étapes :")
    log.info("=" * 60)
    log.info(f"""
  1. VÉRIFIER les données extraites :
       cat {output_dir}/training_stats.json

  2. TOKENISER pour HuggingFace :
       python tokenize_dataset.py \\
           --model_path models/checkpoint-4 \\
           --data_path  {output_dir}/training_data_new.jsonl

  3. LANCER le fine-tuning :
       python finetune.py \\
           --model_path models/checkpoint-4 \\
           --output_dir models/checkpoint-5

  4. METTRE À JOUR app.py :
       Changer DOSSIER_MODELE = Path("models/checkpoint-5")
    """)


if __name__ == "__main__":
    main()