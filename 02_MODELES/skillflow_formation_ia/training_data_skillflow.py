#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW — DONNÉES D'ENTRAÎNEMENT POUR FINE-TUNING
====================================================
Ce fichier génère training_data.json pour fine-tuner le modèle
local afin qu'il génère du VRAI contenu de formation.

COMMENT ÇA MARCHE :
- Le modèle reçoit : "Formation sur X pour niveau Y\n\nCONTENU:"
- Il doit générer : un vrai contenu de cours (pas print('Hello X'))

Format : {"prompt": "...", "completion": "..."}
"""

import json
from pathlib import Path

TRAINING_EXAMPLES = [
    # ====== MATHÉMATIQUES ======
    {
        "prompt": "Formation sur mathématiques pour niveau débutant.\n\nCONTENU:",
        "completion": (
            "MATHÉMATIQUES — Fondements essentiels\n\n"
            "## Chapitre 1 : Les nombres et opérations\n\n"
            "Les mathématiques partent des nombres naturels ℕ = {0,1,2,3...}\n"
            "puis s'étendent aux entiers ℤ (négatifs), rationnels ℚ (fractions), réels ℝ.\n\n"
            "**Priorité des opérations (PEMDAS)** :\n"
            "1. Parenthèses | 2. Puissances | 3. × ÷ | 4. + -\n"
            "Exemple : 3 + 2 × 4 = 11 (pas 20)\n\n"
            "**Fractions** : a/b + c/d = (ad+bc)/bd\n"
            "Exemple : 1/3 + 1/4 = 7/12\n\n"
            "## Chapitre 2 : Algèbre et équations\n\n"
            "Équation du 2e degré : ax²+bx+c=0\n"
            "Discriminant Δ = b²-4ac\n"
            "Solutions : x = (-b ± √Δ) / 2a\n"
        )
    },
    {
        "prompt": "Formation sur équations mathématiques pour niveau intermédiaire.\n\nCONTENU:",
        "completion": (
            "ALGÈBRE — Équations et systèmes\n\n"
            "## Équations du 2e degré\n\n"
            "Pour ax²+bx+c=0, calculer Δ = b²-4ac :\n"
            "• Δ > 0 → deux solutions distinctes\n"
            "• Δ = 0 → une solution double x = -b/2a\n"
            "• Δ < 0 → aucune solution réelle\n\n"
            "**Exemple** : x²-5x+6=0\n"
            "Δ = 25-24 = 1, x₁=3, x₂=2\n\n"
            "## Systèmes de 2 équations\n\n"
            "Méthode par substitution :\n"
            "{ 2x+y=7 et { x-y=2\n"
            "→ y=x-2 → 2x+(x-2)=7 → x=3, y=1\n"
        )
    },
    # ====== LANGAGE ARABE ======
    {
        "prompt": "Formation sur arabe pour niveau débutant.\n\nCONTENU:",
        "completion": (
            "ARABE — Apprendre la langue arabe\n\n"
            "## L'alphabet arabe (الأبجدية)\n\n"
            "L'arabe se lit de droite à gauche.\n"
            "L'alphabet compte 28 lettres, toutes consonnes.\n\n"
            "**Lettres de base** :\n"
            "ب (Ba) = b | ت (Ta) = t | ث (Tha) = th\n"
            "ج (Jeem) = j | ح (Ha) = h guttural\n\n"
            "Chaque lettre a 4 formes selon sa position.\n\n"
            "## Salutations essentielles\n\n"
            "السلام عليكم = Bonjour (la paix soit sur vous)\n"
            "مرحبا = Salut | شكراً = Merci\n"
            "اسمي... = Je m'appelle... | أنا من = Je viens de\n"
        )
    },
    # ====== E-COMMERCE ======
    {
        "prompt": "Formation sur ecommerce pour niveau débutant.\n\nCONTENU:",
        "completion": (
            "E-COMMERCE — Créer sa boutique en ligne\n\n"
            "## Choisir sa plateforme\n\n"
            "**Shopify** : solution clé en main, 29€/mois, idéal débutants\n"
            "**WooCommerce** : plugin WordPress gratuit, plus flexible\n"
            "**PrestaShop** : open-source, fort en Europe\n\n"
            "## Calcul de rentabilité\n\n"
            "Marge brute = Prix vente - Coût produit - Livraison\n"
            "CAC (Coût Acquisition Client) = Budget pub / Nb clients\n"
            "LTV = Panier moyen × Fréquence × Durée relation\n"
            "Règle : CAC < LTV/3\n\n"
            "## Tunnel d'achat\n\n"
            "Taux conversion moyen e-commerce : 1-3%\n"
            "Principale cause d'abandon : frais de livraison découverts trop tard (48%)\n"
        )
    },
    # ====== JAVASCRIPT ======
    {
        "prompt": "Formation sur javascript pour niveau débutant.\n\nCONTENU:",
        "completion": (
            "JAVASCRIPT — Le langage du web\n\n"
            "## Variables et types\n\n"
            "```javascript\n"
            "const PI = 3.14;        // constante\n"
            "let count = 0;          // variable\n"
            "const user = { name: 'Alice', age: 30 };  // objet\n"
            "```\n\n"
            "## Fonctions modernes (ES6+)\n\n"
            "```javascript\n"
            "const add = (a, b) => a + b;  // arrow function\n"
            "const { name, age } = user;   // déstructuration\n"
            "const arr2 = [...arr1, 4, 5]; // spread operator\n"
            "```\n\n"
            "## Asynchrone\n\n"
            "```javascript\n"
            "async function getData(url) {\n"
            "  const response = await fetch(url);\n"
            "  if (!response.ok) throw new Error('Erreur');\n"
            "  return response.json();\n"
            "}\n"
            "```\n"
        )
    },
    # ====== SQL ======
    {
        "prompt": "Formation sur sql pour niveau débutant.\n\nCONTENU:",
        "completion": (
            "SQL — Les bases de données\n\n"
            "## Requête SELECT\n\n"
            "```sql\n"
            "SELECT prenom, nom, salaire\n"
            "FROM employes\n"
            "WHERE departement = 'Marketing'\n"
            "ORDER BY salaire DESC\n"
            "LIMIT 10;\n"
            "```\n\n"
            "## Jointures\n\n"
            "```sql\n"
            "-- Tous les clients avec leurs commandes\n"
            "SELECT c.nom, o.date_commande, o.montant\n"
            "FROM clients c\n"
            "INNER JOIN commandes o ON c.id = o.client_id;\n\n"
            "-- Clients SANS commande (LEFT JOIN)\n"
            "SELECT c.nom FROM clients c\n"
            "LEFT JOIN commandes o ON c.id = o.client_id\n"
            "WHERE o.id IS NULL;\n"
            "```\n\n"
            "## Agrégations\n\n"
            "```sql\n"
            "SELECT departement, COUNT(*) as nb, AVG(salaire) as moy\n"
            "FROM employes GROUP BY departement\n"
            "HAVING COUNT(*) >= 5;\n"
            "```\n"
        )
    },
    # ====== FRANÇAIS ======
    {
        "prompt": "Formation sur français pour niveau débutant.\n\nCONTENU:",
        "completion": (
            "FRANÇAIS — Grammaire et expression\n\n"
            "## Le passé composé vs l'imparfait\n\n"
            "**Passé composé** = action terminée, ponctuelle\n"
            "Hier, j'ai mangé une pizza. (une fois, fini)\n\n"
            "**Imparfait** = état durable, habitude dans le passé\n"
            "Enfant, je mangeais des pizzas chaque soir.\n\n"
            "## Les auxiliaires\n\n"
            "AVOIR : verbes d'action (manger, écrire, voir)\n"
            "→ j'ai mangé, tu as écrit\n\n"
            "ÊTRE : verbes de déplacement + pronominaux\n"
            "→ je suis allé(e), elle s'est levée\n\n"
            "## Accord des adjectifs\n\n"
            "Masculin/féminin : grand → grande, beau → belle\n"
            "Singulier/pluriel : grand → grands, belle → belles\n"
        )
    },
    # ====== CYBERSÉCURITÉ ======
    {
        "prompt": "Formation sur cybersécurité pour niveau débutant.\n\nCONTENU:",
        "completion": (
            "CYBERSÉCURITÉ — Protéger ses systèmes\n\n"
            "## La triade CIA\n\n"
            "**Confidentialité** : seules les personnes autorisées accèdent aux données\n"
            "**Intégrité** : les données ne sont pas modifiées sans autorisation\n"
            "**Disponibilité** : les systèmes sont accessibles quand nécessaire\n\n"
            "## OWASP Top 10 — Vulnérabilités web\n\n"
            "1. **Injection SQL** : ne jamais concaténer les entrées dans les requêtes\n"
            "   ```python\n"
            "   # VULNÉRABLE\n"
            "   query = f\"SELECT * FROM users WHERE name='{name}'\"\n"
            "   # SÉCURISÉ\n"
            "   cursor.execute('SELECT * FROM users WHERE name=?', (name,))\n"
            "   ```\n\n"
            "2. **Mots de passe** : toujours hacher avec bcrypt/Argon2\n"
            "3. **HTTPS** : obligatoire pour toute application web\n\n"
            "## Principe du moindre privilège\n\n"
            "Chaque utilisateur/service doit avoir uniquement les droits nécessaires.\n"
        )
    },
    # ====== DATA SCIENCE ======
    {
        "prompt": "Formation sur data science pour niveau intermédiaire.\n\nCONTENU:",
        "completion": (
            "DATA SCIENCE — Analyser et modéliser\n\n"
            "## Exploration des données avec pandas\n\n"
            "```python\n"
            "import pandas as pd\n"
            "import numpy as np\n\n"
            "df = pd.read_csv('data.csv')\n"
            "print(df.shape)           # dimensions\n"
            "print(df.isnull().sum())  # valeurs manquantes\n"
            "print(df.describe())      # statistiques\n\n"
            "# Nettoyage\n"
            "df = df.drop_duplicates()\n"
            "df['age'].fillna(df['age'].median(), inplace=True)\n"
            "```\n\n"
            "## Machine Learning avec scikit-learn\n\n"
            "```python\n"
            "from sklearn.model_selection import train_test_split\n"
            "from sklearn.ensemble import RandomForestClassifier\n\n"
            "X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)\n"
            "model = RandomForestClassifier(n_estimators=100)\n"
            "model.fit(X_train, y_train)\n"
            "print(model.score(X_test, y_test))\n"
            "```\n"
        )
    },
    # ====== MACHINE LEARNING ======
    {
        "prompt": "Formation sur machine learning pour niveau intermédiaire.\n\nCONTENU:",
        "completion": (
            "MACHINE LEARNING — Apprendre des données\n\n"
            "## Types d'apprentissage\n\n"
            "**Supervisé** : on fournit des exemples étiquetés (X, y)\n"
            "- Classification : prédire une catégorie (spam/non-spam)\n"
            "- Régression : prédire une valeur numérique (prix maison)\n\n"
            "**Non supervisé** : pas d'étiquettes\n"
            "- Clustering K-means : regrouper des données similaires\n"
            "- PCA : réduire la dimension\n\n"
            "## Évaluation d'un modèle\n\n"
            "```python\n"
            "from sklearn.metrics import accuracy_score, confusion_matrix\n\n"
            "# Éviter l'overfitting : cross-validation\n"
            "from sklearn.model_selection import cross_val_score\n"
            "scores = cross_val_score(model, X, y, cv=5)\n"
            "print(f'Précision: {scores.mean():.2f} ± {scores.std():.2f}')\n"
            "```\n\n"
            "## Pipeline complet\n"
            "1. Charger les données | 2. Nettoyer et transformer\n"
            "3. Split train/test | 4. Entraîner | 5. Évaluer | 6. Déployer\n"
        )
    },
    # ====== GESTION DE PROJET ======
    {
        "prompt": "Formation sur gestion de projet pour niveau débutant.\n\nCONTENU:",
        "completion": (
            "GESTION DE PROJET — Méthodes et outils\n\n"
            "## La méthode Agile\n\n"
            "Agile = itératif et adaptatif (vs Waterfall = séquentiel)\n"
            "Livraisons fréquentes, feedback continu, équipes autonomes\n\n"
            "## Scrum\n\n"
            "**Rôles** :\n"
            "- Product Owner : gère le backlog, priorise\n"
            "- Scrum Master : facilite, lève les obstacles\n"
            "- Dev Team : réalise les sprints\n\n"
            "**Cérémonies** :\n"
            "- Sprint Planning : planifier les tâches du sprint\n"
            "- Daily Standup : 15min, que fais-tu / blocages ?\n"
            "- Sprint Review : démonstration au PO\n"
            "- Rétrospective : amélioration continue\n\n"
            "## Triangle des contraintes\n\n"
            "Scope ↔ Time ↔ Cost : changer l'un impacte les deux autres\n"
            "Outils : Jira (Scrum), Trello (Kanban), Asana\n"
        )
    },
]

def generate_training_file(output_path="training_data_finetune.json"):
    """Génère le fichier JSON pour fine-tuner le modèle."""
    data = []
    for ex in TRAINING_EXAMPLES:
        data.append({
            "prompt": ex["prompt"],
            "completion": ex["completion"],
            "text": ex["prompt"] + ex["completion"]  # format complet pour causal LM
        })
    
    # Dupliquer et varier les exemples
    variations = []
    for ex in TRAINING_EXAMPLES:
        # Variation avec niveau différent
        for niveau in ["avancé", "intermédiaire"]:
            prompt_var = ex["prompt"].replace("débutant", niveau).replace("intermédiaire", niveau)
            if prompt_var != ex["prompt"]:
                variations.append({
                    "prompt": prompt_var,
                    "completion": ex["completion"],
                    "text": prompt_var + ex["completion"]
                })
    
    data.extend(variations)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({"train": data}, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Généré {len(data)} exemples d'entraînement → {output_path}")
    return data

if __name__ == "__main__":
    generate_training_file("data/01_processed/training_data_skillflow.json")