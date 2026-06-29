# Datasets Kaggle pour fine-tuner ton modèle de formation

## Meilleurs datasets à télécharger MAINTENANT

### 1. WikiHow (le meilleur pour toi)
URL: https://www.kaggle.com/datasets/m7alpha/wikihow-dataset
Format: CSV avec colonnes "title", "headline", "text"
Taille: ~230k articles "Comment faire..."
Pourquoi parfait: chaque article est une "formation" naturelle avec étapes
Commande:
```bash
kaggle datasets download -d m7alpha/wikihow-dataset
```

### 2. Course-like text dataset (formations en ligne)
URL: https://www.kaggle.com/datasets/lazinessgroup/online-course-dataset
Format: CSV avec titre + contenu de cours
Taille: ~50k entrées
Pourquoi: directement des données de "cours en ligne"

### 3. Educational Q&A
URL: https://www.kaggle.com/datasets/snap/amazon-fine-food-reviews
Alternatif: https://huggingface.co/datasets/yahma/alpaca-cleaned
Taille: 52k exemples format Alpaca (instruction/input/output)
Note: c'est LE dataset standard pour instruction fine-tuning !

### 4. French Educational Dataset
URL: https://huggingface.co/datasets/bofenghuang/instruct-questions-fr
Format: Alpaca en français
Taille: 52k exemples
Commande HuggingFace:
```python
from datasets import load_dataset
ds = load_dataset("bofenghuang/instruct-questions-fr")
```

### 5. FrenchWiki / French Alpaca
URL: https://huggingface.co/datasets/jpacifico/French-Alpaca-dataset-Instruct-110K
Taille: 110k exemples en français !
Format: {"instruction": "...", "input": "...", "output": "..."}

## Comment télécharger sans Kaggle CLI

1. Va sur le lien Kaggle
2. Cliquer "Download" (nécessite un compte Kaggle gratuit)
3. Extraire le ZIP dans: data/01_processed/

## Format attendu par le script de fine-tuning

Chaque exemple doit être:
```json
{
  "instruction": "Explique les bases de Python pour débutants",
  "input": "",
  "output": "Python est un langage de programmation..."
}
```

Le script merge_datasets.py ci-dessous convertit automatiquement tous les formats.