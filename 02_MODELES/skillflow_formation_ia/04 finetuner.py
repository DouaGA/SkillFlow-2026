#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════╗
║  SKILLFLOW — ÉTAPE 4 : FINE-TUNING DU MODÈLE                        ║
║                                                                      ║
║  Ce script REMPLACE votre finetune.py existant.                     ║
║  Compatible avec checkpoint-4 sur CPU.                               ║
║                                                                      ║
║  Usage :                                                             ║
║    python 04_finetuner.py                                            ║
║    python 04_finetuner.py --epochs 5 --batch_size 1 --lr 1e-5       ║
║    python 04_finetuner.py --resume  (reprendre depuis checkpoint)   ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import json
import argparse
import logging
import time
from pathlib import Path
from datetime import datetime, timedelta

import torch
from torch.utils.data import DataLoader
from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("finetuner")


# ══════════════════════════════════════════════════════════════════════
#  CHARGEMENT MODÈLE
# ══════════════════════════════════════════════════════════════════════

def charger_modele(model_path):
    """Charge le modèle et tokenizer. Gère les erreurs courantes."""
    from transformers import AutoModelForCausalLM, AutoTokenizer

    model_path = Path(model_path)
    if not model_path.exists():
        raise FileNotFoundError(f"Dossier modèle introuvable : {model_path}")
    if not (model_path / "config.json").exists():
        raise FileNotFoundError(f"config.json manquant dans {model_path}")

    log.info(f"Chargement du modèle : {model_path}")

    tokenizer = AutoTokenizer.from_pretrained(str(model_path))
    model = AutoModelForCausalLM.from_pretrained(
        str(model_path),
        torch_dtype=torch.float32,   # float32 pour CPU (float16 pour GPU)
        low_cpu_mem_usage=True,
    )

    # Assurer pad_token
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
        model.config.pad_token_id = model.config.eos_token_id

    nb_params = sum(p.numel() for p in model.parameters()) / 1e6
    nb_train  = sum(p.numel() for p in model.parameters() if p.requires_grad) / 1e6
    log.info(f"  Paramètres total     : {nb_params:.1f}M")
    log.info(f"  Paramètres entraîn. : {nb_train:.1f}M")

    return model, tokenizer


# ══════════════════════════════════════════════════════════════════════
#  ENTRAÎNEMENT
# ══════════════════════════════════════════════════════════════════════

def train_epoch(model, loader, optimizer, device, grad_accum, epoch, total_epochs):
    """Une époque d'entraînement avec gradient accumulation et progression."""
    model.train()
    total_loss = 0.0
    nb_steps   = 0
    optimizer.zero_grad()
    t_start = time.time()

    for i, batch in enumerate(loader):
        input_ids      = batch["input_ids"].to(device)
        attention_mask = batch["attention_mask"].to(device)
        labels         = batch["labels"].to(device)

        outputs = model(
            input_ids=input_ids,
            attention_mask=attention_mask,
            labels=labels,
        )
        loss = outputs.loss / grad_accum
        loss.backward()

        if (i + 1) % grad_accum == 0:
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            optimizer.zero_grad()
            nb_steps += 1

        total_loss += outputs.loss.item()

        # Log de progression toutes les 10 itérations
        if (i + 1) % 10 == 0:
            elapsed = time.time() - t_start
            vitesse = (i + 1) / elapsed
            restant = (len(loader) - i - 1) / max(vitesse, 0.001)
            log.info(
                f"  Époque {epoch}/{total_epochs} "
                f"| Batch {i+1}/{len(loader)} "
                f"| Loss : {outputs.loss.item():.4f} "
                f"| ETA : {timedelta(seconds=int(restant))}"
            )

    # Dernier step si pas multiple de grad_accum
    if len(loader) % grad_accum != 0:
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        optimizer.zero_grad()

    return total_loss / len(loader)


@torch.no_grad()
def eval_epoch(model, loader, device):
    """Évaluation sur le set de validation."""
    model.eval()
    total_loss = 0.0
    for batch in loader:
        input_ids      = batch["input_ids"].to(device)
        attention_mask = batch["attention_mask"].to(device)
        labels         = batch["labels"].to(device)
        outputs = model(
            input_ids=input_ids,
            attention_mask=attention_mask,
            labels=labels,
        )
        total_loss += outputs.loss.item()
    return total_loss / max(len(loader), 1)


@torch.no_grad()
def generer_exemple(model, tokenizer, device, max_new=80):
    """Génère un exemple rapide pour voir la progression."""
    model.eval()
    prompt = "Génère une formation Python niveau débutant :\n"
    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    try:
        output = model.generate(
            inputs["input_ids"],
            max_new_tokens=max_new,
            do_sample=True,
            temperature=0.8,
            top_p=0.9,
            repetition_penalty=1.2,
            pad_token_id=tokenizer.eos_token_id,
        )
        texte = tokenizer.decode(output[0], skip_special_tokens=True)
        return texte[len(prompt):].strip()[:200]
    except Exception:
        return "(génération impossible)"


# ══════════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Fine-tune le modèle SkillFlow")
    parser.add_argument("--model_path",   default="models/checkpoint-4",
                        help="Modèle de base à fine-tuner")
    parser.add_argument("--data_dir",     default="data/02_tokenized",
                        help="Dossier contenant train.pt et val.pt")
    parser.add_argument("--output_dir",   default="models/checkpoint-5",
                        help="Où sauvegarder le modèle entraîné")
    parser.add_argument("--epochs",       type=int,   default=3,
                        help="Nombre d'époques (3-5 recommandé)")
    parser.add_argument("--batch_size",   type=int,   default=1,
                        help="Taille du batch (1 pour CPU avec peu de RAM)")
    parser.add_argument("--lr",           type=float, default=1e-5,
                        help="Learning rate (1e-5 pour CPU, 2e-5 pour GPU)")
    parser.add_argument("--grad_accum",   type=int,   default=8,
                        help="Accumulation gradient (simule batch_size × grad_accum)")
    parser.add_argument("--save_best",    action="store_true", default=True,
                        help="Sauvegarder seulement le meilleur modèle (val_loss)")
    parser.add_argument("--resume",       action="store_true",
                        help="Reprendre depuis models/checkpoint-5 si existe")
    parser.add_argument("--sample_every", type=int,   default=1,
                        help="Générer un exemple tous les N époques")
    args = parser.parse_args()

    # ── Setup ────────────────────────────────────────────────────────────────
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    log.info(f"Device utilisé : {device}")
    if device.type == "cpu":
        log.info("  → Mode CPU : entraînement lent mais fonctionnel")
        log.info("  → Conseil : batch_size=1, grad_accum=8, max_length=256")

    # ── Charger le modèle ────────────────────────────────────────────────────
    model_source = args.output_dir if args.resume and Path(args.output_dir).exists() \
                   else args.model_path

    if args.resume and Path(args.output_dir).exists():
        log.info(f"REPRISE depuis {args.output_dir}")
    
    model, tokenizer = charger_modele(model_source)
    model = model.to(device)

    # ── Charger les datasets ─────────────────────────────────────────────────
    data_dir = Path(args.data_dir)
    train_pt = data_dir / "train.pt"
    val_pt   = data_dir / "val.pt"

    if not train_pt.exists():
        log.error(f"train.pt introuvable dans {data_dir}")
        log.error("Lancez d'abord : python 03_tokeniser_dataset.py --force_regen")
        return

    log.info(f"Chargement des datasets...")
    # weights_only=False requis pour les objets Dataset personnalisés
    train_ds = torch.load(train_pt, weights_only=False)
    val_ds   = torch.load(val_pt,   weights_only=False) if val_pt.exists() \
               else None

    log.info(f"  Train : {len(train_ds)} exemples")
    if val_ds:
        log.info(f"  Val   : {len(val_ds)} exemples")

    train_loader = DataLoader(
        train_ds,
        batch_size=args.batch_size,
        shuffle=True,
        drop_last=True,
        num_workers=0,   # 0 pour compatibilité Windows/CPU
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=0,
    ) if val_ds else None

    # Vérifier qu'il y a assez de données
    if len(train_loader) < args.grad_accum:
        log.warning(
            f"Seulement {len(train_loader)} batches mais grad_accum={args.grad_accum}. "
            f"Réduire grad_accum à {max(1, len(train_loader) // 2)}"
        )
        args.grad_accum = max(1, len(train_loader) // 2)

    # ── Optimizer & Scheduler ────────────────────────────────────────────────
    optimizer = AdamW(
        model.parameters(),
        lr=args.lr,
        weight_decay=0.01,
        eps=1e-8,
    )
    scheduler = CosineAnnealingLR(optimizer, T_max=args.epochs, eta_min=args.lr * 0.1)

    # ── Créer le dossier de sortie ───────────────────────────────────────────
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # ── Entraînement ─────────────────────────────────────────────────────────
    historique            = []
    meilleure_val_loss    = float("inf")
    nb_sans_amelioration  = 0
    t_total               = time.time()

    log.info(f"""
╔══════════════════════════════════════════════════════════╗
║  DÉMARRAGE DU FINE-TUNING SkillFlow                      ║
╠══════════════════════════════════════════════════════════╣
║  Modèle source   : {str(args.model_path):<40}║
║  Sortie          : {str(args.output_dir):<40}║
║  Époques         : {args.epochs:<40}║
║  Batch size      : {args.batch_size:<40}║
║  Grad accum      : {args.grad_accum:<40}║
║  Batch effectif  : {args.batch_size * args.grad_accum:<40}║
║  Learning rate   : {args.lr:<40}║
║  Device          : {str(device):<40}║
╚══════════════════════════════════════════════════════════╝
    """)

    for epoch in range(1, args.epochs + 1):
        log.info(f"\n{'='*55}")
        log.info(f"ÉPOQUE {epoch}/{args.epochs}")
        log.info(f"{'='*55}")

        t_epoch = time.time()
        train_loss = train_epoch(
            model, train_loader, optimizer, device,
            args.grad_accum, epoch, args.epochs
        )
        scheduler.step()

        # Validation
        if val_loader:
            val_loss = eval_epoch(model, val_loader, device)
        else:
            val_loss = train_loss  # Pas de validation

        duree = timedelta(seconds=int(time.time() - t_epoch))
        log.info(f"\n  ✅ Époque {epoch} terminée en {duree}")
        log.info(f"     Train Loss : {train_loss:.4f}")
        log.info(f"     Val   Loss : {val_loss:.4f}")

        historique.append({
            "epoch":      epoch,
            "train_loss": round(train_loss, 5),
            "val_loss":   round(val_loss, 5),
            "lr":         scheduler.get_last_lr()[0],
        })

        # Exemple de génération
        if epoch % args.sample_every == 0:
            exemple = generer_exemple(model, tokenizer, device)
            log.info(f"\n  📝 Exemple généré :\n  {exemple}\n")

        # Sauvegarder si meilleur modèle
        if val_loss < meilleure_val_loss:
            meilleure_val_loss   = val_loss
            nb_sans_amelioration = 0
            model.save_pretrained(output_dir)
            tokenizer.save_pretrained(output_dir)
            log.info(f"  💾 MEILLEUR MODÈLE sauvegardé (val_loss={val_loss:.4f})")
        else:
            nb_sans_amelioration += 1
            log.info(f"  ⚠️  Pas d'amélioration ({nb_sans_amelioration}/3)")
            if nb_sans_amelioration >= 3:
                log.info("  🛑 Early stopping (3 époques sans amélioration)")
                break

    # Toujours sauvegarder le dernier état aussi
    last_dir = output_dir / "last_checkpoint"
    last_dir.mkdir(exist_ok=True)
    model.save_pretrained(last_dir)
    tokenizer.save_pretrained(last_dir)

    # ── Rapport final ─────────────────────────────────────────────────────────
    duree_totale = timedelta(seconds=int(time.time() - t_total))

    rapport = {
        "date":                datetime.now().isoformat(),
        "duree_totale":        str(duree_totale),
        "model_source":        str(args.model_path),
        "output_dir":          str(output_dir),
        "meilleure_val_loss":  meilleure_val_loss,
        "historique":          historique,
        "config":              vars(args),
        "device":              str(device),
    }
    with open(output_dir / "training_history.json", "w", encoding="utf-8") as f:
        json.dump(rapport, f, indent=2, ensure_ascii=False)

    log.info(f"""
╔══════════════════════════════════════════════════════════╗
║  FINE-TUNING TERMINÉ ✅                                  ║
╠══════════════════════════════════════════════════════════╣
║  Durée totale      : {str(duree_totale):<35}║
║  Meilleure val loss: {meilleure_val_loss:.4f}                               ║
║  Modèle sauvegardé : {str(output_dir):<35}║
╚══════════════════════════════════════════════════════════╝

Prochaines étapes :
  1. Tester : python 05_tester_modele.py
  2. Mettre à jour app.py :
     DOSSIER_MODELE = Path('models/checkpoint-5')
  3. Lancer l'app :
     streamlit run app.py
    """)


if __name__ == "__main__":
    main()