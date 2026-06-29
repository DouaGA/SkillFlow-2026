#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKILLFLOW - MERGE & PREPARE TRAINING DATA
==========================================
Fusionne plusieurs sources de donnees en un seul fichier
pret pour le fine-tuning LoRA de ton modele.

Usage:
    python 2_merge_datasets.py

Produit:
    data/01_processed/final_training_data.jsonl  (pret pour fine-tuning)
    data/01_processed/final_training_data_stats.json  (statistiques)
"""

import json
import csv
import random
import os
from pathlib import Path

random.seed(42)
OUTPUT_DIR = Path("data/01_processed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ===========================================================================
# DONNEES HAUTE QUALITE INTEGREES (pas besoin de Kaggle pour demarrer)
# ===========================================================================

CORE_EXAMPLES = [
    {
        "instruction": "Explique les fondamentaux de Python pour un debutant absolu.",
        "input": "",
        "output": """# Python pour debutants

Python est le langage ideal pour commencer a programmer.
Simple a lire, puissant pour tout faire.

## Variables et types

```python
# Les types essentiels
nom = "Alice"          # str : texte
age = 30               # int : entier
taille = 1.75          # float : decimal
actif = True           # bool : vrai/faux
notes = [15, 18, 12]   # list : liste
profil = {"nom": "Alice", "age": 30}  # dict : dictionnaire
```

## Les conditions

```python
if age >= 18:
    print("Majeur")
elif age >= 13:
    print("Adolescent")
else:
    print("Enfant")
```

## Les boucles

```python
# Repeter 5 fois
for i in range(5):
    print(f"Tour {i}")

# Parcourir une liste
fruits = ["pomme", "banane", "kiwi"]
for fruit in fruits:
    print(fruit)
```

## Les fonctions

```python
def calculer_moyenne(notes):
    return sum(notes) / len(notes)

moyenne = calculer_moyenne([12, 15, 18, 10])
print(f"Moyenne : {moyenne}")  # 13.75
```

## Exercice pratique

Cree un programme qui demande le prenom d'un utilisateur
et affiche "Bonjour [prenom] !"

```python
prenom = input("Votre prenom : ")
print(f"Bonjour {prenom} !")
```"""
    },
    {
        "instruction": "Comment apprendre les mathematiques quand on a des lacunes ?",
        "input": "",
        "output": """# Rattraper les maths : methode progressive

## Etape 1 - Diagnostiquer ses lacunes

Commence par identifier exactement ou tu bloque :
- Fractions et operations de base ?
- Equations du 1er degre ?
- Trigonometrie ?
- Derivees et integrales ?

Fais un test de niveau en ligne (Khan Academy, Brilliant).

## Etape 2 - Les bases absolues a maitriser

### Priorite absolue 1 : Les fractions
Addition : 1/3 + 1/4 = 4/12 + 3/12 = 7/12
Multiplication : 2/3 x 3/4 = 6/12 = 1/2
Division : 2/3 / 4/5 = 2/3 x 5/4 = 10/12 = 5/6

### Priorite 2 : Les equations
Regle d'or : ce qu'on fait d'un cote, on le fait de l'autre.
2x + 5 = 13 → 2x = 8 → x = 4

### Priorite 3 : Les puissances
x^2 x x^3 = x^5
(x^2)^3 = x^6
x^0 = 1 toujours

## Etape 3 - Ressources gratuites

1. Khan Academy (khan.org) : cours video + exercices + progression
2. YouTube : "Maths avec Luc", "Le Bon Prof"
3. Wolfram Alpha : pour verifier tes calculs
4. GeoGebra : pour visualiser les fonctions

## Etape 4 - Methode de travail efficace

- 30 minutes par jour vaut mieux que 3h le weekend
- Refaire les exercices qu'on a ratos 2 jours plus tard
- Ecrire les formules a la main (pas les taper)
- Expliquer un concept a voix haute = le meilleur test"""
    },
    {
        "instruction": "Cree une formation complete sur le SQL pour analyste debutant.",
        "input": "",
        "output": """# SQL pour analyste de donnees - Formation complete

## Module 1 : Comprendre les bases de donnees

Une base de donnees = plusieurs tables liees entre elles.
Exemple : une boutique en ligne a des tables CLIENTS, COMMANDES, PRODUITS.

## Module 2 : La requete SELECT

```sql
-- Syntaxe de base
SELECT colonne1, colonne2
FROM ma_table
WHERE condition
ORDER BY colonne DESC
LIMIT 10;

-- Exemple concret
SELECT prenom, nom, email
FROM clients
WHERE pays = 'France'
ORDER BY nom ASC
LIMIT 100;
```

## Module 3 : Les agregations

```sql
-- Compter, sommer, calculer des moyennes
SELECT
    departement,
    COUNT(*) AS nb_employes,
    AVG(salaire) AS salaire_moyen,
    MAX(salaire) AS salaire_max
FROM employes
GROUP BY departement
HAVING COUNT(*) > 5
ORDER BY salaire_moyen DESC;
```

## Module 4 : Les jointures (le plus important !)

```sql
-- INNER JOIN : seulement les lignes qui correspondent
SELECT c.nom, o.date_commande, o.montant
FROM clients c
INNER JOIN commandes o ON c.id = o.client_id;

-- LEFT JOIN : tous les clients, meme sans commande
SELECT c.nom, COUNT(o.id) AS nb_commandes
FROM clients c
LEFT JOIN commandes o ON c.id = o.client_id
GROUP BY c.id, c.nom;
```

## Module 5 : Exercices pratiques

**Exercice 1** : Trouver les 10 meilleurs clients par CA total
```sql
SELECT c.nom, SUM(o.montant) AS ca_total
FROM clients c
JOIN commandes o ON c.id = o.client_id
GROUP BY c.id, c.nom
ORDER BY ca_total DESC
LIMIT 10;
```

**Exercice 2** : Clients sans commande
```sql
SELECT c.nom
FROM clients c
LEFT JOIN commandes o ON c.id = o.client_id
WHERE o.id IS NULL;
```"""
    },
    {
        "instruction": "Explique comment fonctionne le machine learning de facon simple.",
        "input": "",
        "output": """# Machine Learning explique simplement

## C'est quoi le machine learning ?

Au lieu de programmer des regles a la main, on donne des exemples
au programme et il apprend tout seul les regles.

Exemple classique :
- Methode classique : programmer "si email contient 'gagner de l'argent' ET 'cliquez ici' → spam"
- ML : donner 10 000 emails labellises spam/non-spam → le modele apprend seul les patterns

## Les 3 types d'apprentissage

**1. Supervise** (le plus courant)
On donne des exemples avec les reponses correctes.
X (features) → Y (label)
Ex : surface + nb_pieces + ville → prix du bien

**2. Non-supervise**
Pas de reponses. Le modele trouve lui-meme des groupes.
Ex : clustering clients par comportement d'achat.

**3. Par renforcement**
L'agent apprend en essayant, recoit des recompenses/punitions.
Ex : un robot qui apprend a marcher.

## Workflow type en Python

```python
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# 1. Charger les donnees
df = pd.read_csv('donnees.csv')

# 2. Preparer X et y
X = df.drop('target', axis=1)
y = df['target']

# 3. Split train/test (important : eviter le data leakage !)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 4. Entrainer le modele
modele = RandomForestClassifier(n_estimators=100)
modele.fit(X_train, y_train)

# 5. Evaluer
predictions = modele.predict(X_test)
print(f"Precision : {accuracy_score(y_test, predictions):.2%}")
```

## Les erreurs a eviter

1. **Overfitting** : le modele apprend par coeur le train, rate le test
   → Solution : regularisation, plus de donnees, validation croisee

2. **Data leakage** : information du futur dans le train
   → Solution : toujours splitter AVANT de transformer

3. **Classe desequilibree** : 99% classe A, 1% classe B
   → Solution : SMOTE, class_weight='balanced'"""
    },
    {
        "instruction": "Cree un cours sur l'arabe pour debutant francophone.",
        "input": "",
        "output": """# Arabe pour francophones - Debutant

## L'alphabet arabe - Les bases

L'arabe se lit de droite a gauche. 28 lettres, toutes consonnes.
Les voyelles courtes sont des signes au-dessus/dessous des lettres.

### Les premieres lettres a connaitre

Ba  = ب = son "b"
Ta  = ت = son "t"
Jim = ج = son "dj"
Dal = د = son "d"
Ra  = ر = son "r"
Sin = س = son "s"
Ain = ع = son guttural unique a l'arabe
Fa  = ف = son "f"
Kaf = ك = son "k"
Mim = م = son "m"
Nun = ن = son "n"
Waw = و = son "w" ou voyelle longue "ou"
Ya  = ي = son "y" ou voyelle longue "i"
Alif= ا = voyelle longue "a"

### Les voyelles courtes (harakat)

Fatha  = ـَ = son "a" court    Ex : بَ = "ba"
Kasra  = ـِ = son "i" court    Ex : بِ = "bi"
Damma  = ـُ = son "ou" court   Ex : بُ = "bu"
Sukun  = ـْ = pas de voyelle   Ex : بْ = "b" seul

## Premiers mots essentiels

مرحبا   = marhaban    = bonjour
السلام عليكم = salam 3alaykum = bonjour (formel)
شكرا    = shukran     = merci
نعم     = na3am       = oui
لا      = la          = non
من فضلك = min fadlak  = s'il vous plait
اسمي    = ismi        = mon nom est...
كيف حالك = kayfa haluk = comment vas-tu ?

## Premier dialogue

A : السلام عليكم  (bonjour)
B : وعليكم السلام  (et sur toi la paix)
A : ما اسمك ؟ (quel est ton nom ?)
B : اسمي احمد  (mon nom est Ahmed)
A : تشرفنا  (enchante)

## Plan de travail 30 jours

Semaine 1 : Alphabet et sons (5-10 lettres/jour)
Semaine 2 : Chiffres, jours, couleurs
Semaine 3 : Phrases de base, grammaire simple
Semaine 4 : Dialogues et lecture de mots courants

Ressources : Duolingo Arabic, YouTube "Arabic with Sam" """
    },
    {
        "instruction": "Comment creer une boutique e-commerce rentable ?",
        "input": "",
        "output": """# E-Commerce : guide pour creer une boutique rentable

## Etape 1 : Choisir son marche (niche)

Evite les marches trop larges ("vetements", "electronique").
Vise une niche specifique :
- Accessoires pour chiens de grande race
- Materiel de yoga pour seniors
- Outils de jardinage urbain

Test de viabilite :
- Volume de recherche Google (Google Keyword Planner)
- Concurrence sur Amazon/Etsy
- Marge possible : (prix vente - cout produit) / prix vente > 40% ?

## Etape 2 : Choisir sa plateforme

**Shopify** : 32€/mois, facile, parfait pour debutants
**WooCommerce** : gratuit (hebergement ~10€/mois), plus flexible
**PrestaShop** : gratuit, fort en Europe, necessite un developpeur

## Etape 3 : Calcul de rentabilite

Exemple pour un produit a 49€ :
Prix de vente       =  49€
- Cout produit      = -15€
- Livraison         =  -5€
- Emballage         =  -1€
- Frais Stripe (2%) =  -1€
= Marge brute       =  27€ (55%)

Budget pub admissible : max 27/3 = 9€ par commande (CAC max)
Si ROAS Google Ads = 3x → 49/3 = 16€ budget pour 1 commande → OK

## Etape 4 : Premiers clients

1. Google Shopping : catalogue produit synchronise
2. Meta Ads : ciblage interets precis
3. Contenu organique : blog SEO + Pinterest
4. Avis clients : demander systematiquement

## Metriques a suivre chaque semaine

- Taux de conversion (objectif : > 1.5%)
- CAC (cout acquisition client)
- ROAS (return on ad spend, objectif > 3x)
- Taux d'abandon panier (moyen : 70%)
- Valeur vie client (LTV)"""
    },
    {
        "instruction": "Explique la cybersecurite a quelqu'un qui n'y connait rien.",
        "input": "",
        "output": """# Cybersecurite - Les bases pour tout le monde

## C'est quoi la cybersecurite ?

Proteger les ordinateurs, reseaux et donnees contre les attaques.
Comme la securite physique mais pour le monde numerique.

## Les 3 principes fondamentaux (CIA)

**Confidentialite** : seules les personnes autorisees voient les donnees
Ex : ton mot de passe n'est visible que par toi

**Integrite** : les donnees ne sont pas modifiees sans autorisation
Ex : un virement bancaire ne doit pas changer de montant

**Disponibilite** : les systemes sont accessibles quand on en a besoin
Ex : le site de ta banque doit etre accessible 24h/24

## Les attaques les plus courantes

### 1. Phishing (hameconnage)
Un faux email pretend etre ta banque/Netflix/Amazon.
Il te demande de cliquer sur un lien et saisir ton mot de passe.
Protection : verifier l'expediteur, ne jamais cliquer sans verifier.

### 2. Mot de passe faible
"123456", "motdepasse", ton prenom : attaque en quelques secondes.
Protection : mots de passe longs + aleatoires + gestionnaire (Bitwarden).

### 3. Logiciel malveillant (malware)
Programme installe sans ton accord. Peut voler tes donnees.
Protection : ne telecharger que depuis des sources officielles.

### 4. Ransomware
Chiffre tous tes fichiers. Demande une rancon.
Protection : sauvegardes regulieres, mises a jour OS.

## Les 5 habitudes qui protegent 95%

1. Mot de passe different pour chaque site
2. Double authentification (2FA) partout ou c'est possible
3. Mises a jour systeme faites sans attendre
4. Sauvegardes regulieres (regle 3-2-1)
5. Ne pas cliquer sur les liens des emails suspects

## Outils gratuits recommandes

- Bitwarden : gestionnaire de mots de passe
- Have I Been Pwned : verifier si ton email a fuite
- VirusTotal : analyser un fichier suspect
- Privacy Badger : bloquer le tracking web"""
    },
    {
        "instruction": "Apprends-moi JavaScript moderne (ES6+) en partant de zero.",
        "input": "",
        "output": """# JavaScript moderne - De zero a operationnel

## Les variables modernes

```javascript
// const : ne change pas (privilegier)
const PI = 3.14159;
const utilisateur = { nom: "Alice", age: 30 };

// let : peut changer
let compteur = 0;
compteur++;

// Ne JAMAIS utiliser var (comportement impredictible)
```

## Les fonctions fleche (arrow functions)

```javascript
// Ancienne syntaxe
function ajouter(a, b) { return a + b; }

// Syntaxe moderne
const ajouter = (a, b) => a + b;

// Avec plusieurs lignes
const traiterUtilisateur = (user) => {
    const nom = user.nom.toUpperCase();
    return { ...user, nom };
};
```

## La destructuration

```javascript
// Objet
const { nom, age, ville = "Paris" } = utilisateur;

// Tableau
const [premier, deuxieme, ...reste] = [1, 2, 3, 4, 5];

// Dans les parametres de fonction
const afficher = ({ nom, age }) => `${nom} a ${age} ans`;
```

## Le spread operator

```javascript
// Fusionner des tableaux
const arr3 = [...arr1, ...arr2, 6, 7];

// Copier/modifier un objet
const userMis = { ...utilisateur, age: 31 };
```

## L'asynchrone moderne (async/await)

```javascript
// Ancienne methode (callback hell)
fetch('/api/users')
    .then(r => r.json())
    .then(users => console.log(users))
    .catch(err => console.error(err));

// Methode moderne
async function chargerUtilisateurs() {
    try {
        const reponse = await fetch('/api/users');
        if (!reponse.ok) throw new Error(`Erreur ${reponse.status}`);
        const users = await reponse.json();
        return users;
    } catch (erreur) {
        console.error('Echec:', erreur);
        throw erreur;
    }
}

// Requetes en parallele
async function chargerDashboard(userId) {
    const [user, commandes, stats] = await Promise.all([
        fetch(`/api/users/${userId}`).then(r => r.json()),
        fetch(`/api/orders?user=${userId}`).then(r => r.json()),
        fetch(`/api/stats/${userId}`).then(r => r.json()),
    ]);
    return { user, commandes, stats };
}
```"""
    },
    {
        "instruction": "Comment gerer les ressources humaines dans une PME ?",
        "input": "",
        "output": """# Gestion RH en PME - Guide pratique

## Les 4 piliers RH d'une PME

### 1. Recrutement
Processus en 6 etapes :
- Fiche de poste claire (missions + competences + salaire)
- Sourcing : LinkedIn, Indeed, Pole Emploi, cooptation
- Preselectionnez sur CV (max 30 secondes par CV)
- Entretiens : phone screen (20 min) → entretien RH → manager
- Tests pratiques si pertinent
- Offre et onboarding

**Technique d'entretien STAR** :
Situation, Tache, Action, Resultat
Exemple : "Decrivez une situation ou vous avez gere un conflit"

### 2. Administration du personnel

Documents obligatoires :
- Contrat de travail signe avant prise de poste
- Registre du personnel
- Bulletins de paie
- Declarations sociales (DSN mensuelle)
- Visites medicales

Outils recommandes :
- Lucca ou Factorial : gestion absences/conges
- PayFit : paie simplifiee
- Google Workspace : communication

### 3. Management et motivation

Les 3 leviers qui fidelisent sans augmenter les salaires :
1. Autonomie : donner la liberte de choisir comment atteindre les objectifs
2. Maitrise : formations, evolution, responsabilites progressives
3. Sens : expliquer le pourquoi, inclure dans les decisions

Entretiens annuels : pas seulement l'evaluation.
Discuter projets, freins, ambitions, formation voulue.

### 4. Droit du travail - les points cles

CDI : periode d'essai 2 mois (ouvriers), 3 mois (AM), 4 mois (cadres)
Licenciement : cause reelle et serieuse obligatoire + procedure stricte
Rupture conventionnelle : accord mutuel, plus simple, droit au chomage

**Conseil PME** : avoir un avocat RH ou un conseil social pour les cas complexes.
Le droit du travail en France est tres strict sur la forme."""
    },
    {
        "instruction": "Apprends-moi les bases de la finance d'entreprise.",
        "input": "",
        "output": """# Finance d'entreprise - Bases essentielles

## Les 3 etats financiers

### 1. Le Bilan (photo a un instant T)
Actif = Passif (toujours !)

ACTIF (ce qu'on possede)        PASSIF (comment c'est finance)
Immobilisations (machines)       Capitaux propres
Stocks                           Dettes long terme (emprunts)
Creances clients                 Dettes court terme (fournisseurs)
Tresorerie                       

### 2. Le Compte de Resultat (flux sur une periode)
Chiffre d'affaires
- Couts des ventes
= Marge brute
- Frais generaux
= EBITDA (benefice avant amortissements et impots)
- Amortissements
= EBIT (resultat operationnel)
- Charges financieres
= EBT
- Impot sur les societes (25% en France)
= Resultat net

### 3. Le Tableau de Flux de Tresorerie
Montre les mouvements reels d'argent.
Resultat net + ajustements = Cash Flow operationnel.
Investissements = Cash Flow d'investissement.
Emprunts/dividendes = Cash Flow de financement.

## Les ratios cles

Marge brute = (CA - cout ventes) / CA  → objectif > 40% en services
Marge nette = Resultat net / CA         → > 5% = saine, > 15% = excellente
ROE = Resultat net / Capitaux propres  → > 15% = bien
Ratio endettement = Dettes / EBITDA    → < 3x = rassurant

## La VAN - Valeur Actuelle Nette

Valeur aujourd'hui d'un projet qui genere des flux futurs.
VAN = somme des cash flows / (1+taux)^annee - investissement

Si VAN > 0 : le projet cree de la valeur → accepter
Si VAN < 0 : le projet detruit de la valeur → refuser

Exemple : investir 100k€ pour recevoir 40k€/an pendant 3 ans (taux 10%)
VAN = 40/(1.1)^1 + 40/(1.1)^2 + 40/(1.1)^3 - 100 = -0.5k€ ≈ seuil"""
    },
]


def load_local_csv_dataset(filepath, instruction_col, output_col, max_rows=5000):
    """
    Charge un dataset CSV local (Kaggle telechargé).
    Adapte les noms de colonnes selon le dataset.
    """
    examples = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                if i >= max_rows:
                    break
                instruction = row.get(instruction_col, '').strip()
                output = row.get(output_col, '').strip()
                if len(instruction) > 20 and len(output) > 100:
                    examples.append({
                        "instruction": instruction,
                        "input": "",
                        "output": output
                    })
        print(f"Charge {len(examples)} exemples depuis {filepath}")
    except FileNotFoundError:
        print(f"Fichier non trouve : {filepath} (normal si pas encore telechargé)")
    return examples


def load_huggingface_dataset(dataset_name, split="train", max_rows=5000):
    """
    Charge un dataset HuggingFace (optionnel, necessite pip install datasets).
    """
    examples = []
    try:
        from datasets import load_dataset
        ds = load_dataset(dataset_name, split=split)
        for i, row in enumerate(ds):
            if i >= max_rows:
                break
            instruction = row.get('instruction', row.get('prompt', '')).strip()
            output = row.get('output', row.get('response', '')).strip()
            if len(instruction) > 20 and len(output) > 100:
                examples.append({
                    "instruction": instruction,
                    "input": row.get('input', ''),
                    "output": output
                })
        print(f"Charge {len(examples)} exemples depuis HuggingFace : {dataset_name}")
    except ImportError:
        print("pip install datasets  (pour charger depuis HuggingFace)")
    except Exception as e:
        print(f"Erreur HuggingFace ({dataset_name}): {e}")
    return examples


def convert_to_text_format(example):
    """
    Convertit un exemple au format texte pour entrainement causal LM.
    Le modele apprend a generer l'output apres le prompt.
    """
    instruction = example['instruction']
    context = example.get('input', '')
    output = example['output']

    if context:
        prompt = f"### Instruction:\n{instruction}\n\n### Context:\n{context}\n\n### Response:\n"
    else:
        prompt = f"### Instruction:\n{instruction}\n\n### Response:\n"

    return {
        "instruction": instruction,
        "input": context,
        "output": output,
        "text": prompt + output
    }


def build_final_dataset():
    all_examples = []

    # 1. Donnees haute qualite integrees
    print(f"\nChargement donnees core : {len(CORE_EXAMPLES)} exemples")
    all_examples.extend(CORE_EXAMPLES)

    # 2. Chercher des datasets CSV Kaggle locaux
    kaggle_sources = [
        ("data/01_processed/wikihow.csv", "title", "text"),
        ("data/01_processed/courses.csv", "title", "description"),
        ("data/01_processed/alpaca_data.csv", "instruction", "output"),
    ]
    for filepath, inst_col, out_col in kaggle_sources:
        kaggle_examples = load_local_csv_dataset(filepath, inst_col, out_col)
        all_examples.extend(kaggle_examples)

    # 3. HuggingFace datasets (commenter si pas de connexion)
    # Decommenter selon besoin :
    # hf_examples = load_huggingface_dataset("yahma/alpaca-cleaned")
    # all_examples.extend(hf_examples)

    # hf_fr = load_huggingface_dataset("jpacifico/French-Alpaca-dataset-Instruct-110K")
    # all_examples.extend(hf_fr)

    # 4. Convertir et deduplication
    seen = set()
    unique_examples = []
    for ex in all_examples:
        key = ex['instruction'][:100]
        if key not in seen:
            seen.add(key)
            unique_examples.append(convert_to_text_format(ex))

    # 5. Shuffle
    random.shuffle(unique_examples)

    # 6. Split train/validation (90/10)
    split = int(len(unique_examples) * 0.9)
    train_data = unique_examples[:split]
    val_data = unique_examples[split:]

    # 7. Sauvegarder en JSONL (format HuggingFace Trainer)
    train_path = OUTPUT_DIR / "final_training_data.jsonl"
    val_path = OUTPUT_DIR / "final_validation_data.jsonl"

    with open(train_path, 'w', encoding='utf-8') as f:
        for ex in train_data:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')

    with open(val_path, 'w', encoding='utf-8') as f:
        for ex in val_data:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')

    # 8. Stats
    total_tokens_est = sum(len(ex['text'].split()) * 1.3 for ex in unique_examples)
    stats = {
        "total_examples": len(unique_examples),
        "train_examples": len(train_data),
        "val_examples": len(val_data),
        "estimated_tokens": int(total_tokens_est),
        "avg_output_length": int(sum(len(ex['output']) for ex in unique_examples) / len(unique_examples)),
    }

    with open(OUTPUT_DIR / "dataset_stats.json", 'w') as f:
        json.dump(stats, f, indent=2)

    print(f"\n{'='*50}")
    print(f"Dataset final pret !")
    print(f"  Train   : {stats['train_examples']} exemples → {train_path}")
    print(f"  Val     : {stats['val_examples']} exemples → {val_path}")
    print(f"  Tokens  : ~{stats['estimated_tokens']:,}")
    print(f"  Sortie moy: {stats['avg_output_length']} chars")
    print(f"\nProchaine etape : lancer 3_finetune_lora.py")

    return stats


if __name__ == "__main__":
    print("SKILLFLOW - Preparation du dataset d'entrainement")
    print("="*50)
    build_final_dataset()