"""
data/courses.py
══════════════════════════════════════════════════════════════
Données de formation : chapitres, quiz, plan, ressources.
Chaque domaine est un dict autonome.
Ajouter un domaine = ajouter une entrée dans COURSES.
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations

# ──────────────────────────────────────────────────────────────────────────
# Alias : permets d'entrer "ml", "pytorch", "aws", etc.
# ──────────────────────────────────────────────────────────────────────────
ALIASES: dict[str, str] = {
    "ml": "machine learning", "ia": "machine learning", "ai": "machine learning",
    "tensorflow": "deep learning", "pytorch": "deep learning",
    "docker": "devops", "kubernetes": "devops", "k8s": "devops",
    "aws": "cloud", "azure": "cloud", "gcp": "cloud",
    "flask": "python", "fastapi": "python",
    "excel": "microsoft excel", "vba": "microsoft excel",
    "agile": "project management", "scrum": "project management",
    "rh": "ressources humaines", "hr": "ressources humaines",
    "compta": "comptabilité", "maths": "mathématiques",
    "ui": "ux/ui design", "ux": "ux/ui design", "figma": "ux/ui design",
    "seo": "marketing", "mkt": "marketing",
    "english": "anglais", "español": "espagnol",
    "js": "javascript", "react": "javascript", "node": "javascript",
    "virt": "virtualisation", "vm": "virtualisation", "hyper": "virtualisation",
    "admin": "administration", "sys admin": "administration",
}

# ──────────────────────────────────────────────────────────────────────────
# Données de formation complètes
# ──────────────────────────────────────────────────────────────────────────
COURSES: dict[str, dict] = {

    # ── Python ────────────────────────────────────────────────────────────
    "python": {
        "title":       "Python — Du Débutant à l'Expert",
        "icon":        "🐍",
        "domain":      "Développement",
        "prereqs":     "Aucun",
        "description": "Maîtrisez Python de la syntaxe de base à la POO et aux bonnes pratiques.",
        "careers":     ["Développeur Backend", "Data Scientist", "DevOps Engineer"],
        "chapters": [
            {
                "title": "Bases et Types de Données",
                "objectives": [
                    "Comprendre les types fondamentaux (int, str, list, dict)",
                    "Écrire des fonctions claires avec docstrings",
                ],
                "key_concepts": ["int", "str", "list", "dict", "def", "f-strings", "list comprehension"],
                "sections": [
                    {
                        "title": "Variables et Types",
                        "content": (
                            "Python est typé dynamiquement. Les types principaux : `int`, `float`, `str`, "
                            "`bool`, `list`, `tuple`, `dict`, `set`.\n\n"
                            "Les f-strings (Python 3.6+) permettent l'interpolation propre :\n"
                            "`nom = 'Alice'; print(f'Bonjour {nom}!')`\n\n"
                            "Les **list comprehensions** remplacent les boucles simples :\n"
                            "`pairs = [x for x in range(20) if x % 2 == 0]`"
                        ),
                        "code": (
                            "# Types de base\n"
                            "nom = 'Alice'          # str\n"
                            "age = 28               # int\n"
                            "scores = [85, 92, 78]  # list\n"
                            "info = {'nom': nom, 'age': age}  # dict\n\n"
                            "# f-string\n"
                            "print(f'{nom} a {age} ans, moyenne : {sum(scores)/len(scores):.1f}')\n\n"
                            "# List comprehension\n"
                            "carres_pairs = [x**2 for x in range(10) if x % 2 == 0]\n"
                        ),
                    },
                    {
                        "title": "Fonctions et Arguments",
                        "content": (
                            "Les fonctions Python supportent valeurs par défaut, `*args`, `**kwargs` "
                            "et annotations de type.\n\n"
                            "⚠️ **Piège classique** : argument mutable par défaut (`def f(lst=[])`) — "
                            "utiliser `None` et initialiser à l'intérieur."
                        ),
                        "code": (
                            "def statistiques(donnees: list[float], arrondi: int = 2) -> dict:\n"
                            "    \"\"\"Calcule min, max et moyenne d'une liste.\"\"\"\n"
                            "    if not donnees:\n"
                            "        raise ValueError('Liste vide')\n"
                            "    return {\n"
                            "        'min':    round(min(donnees), arrondi),\n"
                            "        'max':    round(max(donnees), arrondi),\n"
                            "        'moy':    round(sum(donnees) / len(donnees), arrondi),\n"
                            "    }\n\n"
                            "print(statistiques([85, 92, 78, 95]))  # {'min': 78, 'max': 95, 'moy': 87.5}\n"
                        ),
                    },
                ],
                "exercises": [
                    {
                        "title":       "Analyseur de texte",
                        "difficulty":  "Débutant",
                        "duration":    "30 min",
                        "statement":   (
                            "Écrivez une fonction `analyser(texte: str) -> dict` qui retourne :\n"
                            "- `mots` : nombre de mots\n"
                            "- `phrases` : nombre de phrases (séparées par `.!?`)\n"
                            "- `mot_long` : le mot le plus long\n"
                            "- `frequence` : dict {mot: nb_occurrences} pour les 3 mots les plus fréquents"
                        ),
                        "hint":       "Utilisez `.split()`, `collections.Counter` et `sorted()`.",
                        "solution":   (
                            "from collections import Counter\n"
                            "import re\n\n"
                            "def analyser(texte: str) -> dict:\n"
                            "    mots     = texte.split()\n"
                            "    phrases  = len(re.findall(r'[.!?]+', texte)) or 1\n"
                            "    counter  = Counter(m.lower().strip('.,!?') for m in mots)\n"
                            "    top3     = dict(counter.most_common(3))\n"
                            "    return {\n"
                            "        'mots':      len(mots),\n"
                            "        'phrases':   phrases,\n"
                            "        'mot_long':  max(mots, key=len, default=''),\n"
                            "        'frequence': top3,\n"
                            "    }\n"
                        ),
                    },
                ],
                "common_errors": [
                    "Modifier une liste pendant une itération → comportement imprévisible",
                    "Argument mutable par défaut `def f(lst=[])` → bug partagé entre appels",
                    "Confondre `==` (valeur) et `is` (identité mémoire)",
                ],
            },
            {
                "title": "Programmation Orientée Objet",
                "objectives": [
                    "Concevoir des classes bien structurées",
                    "Maîtriser l'héritage et le polymorphisme",
                ],
                "key_concepts": ["class", "__init__", "self", "héritage", "@property", "__str__", "ABC"],
                "sections": [
                    {
                        "title": "Classes et Propriétés",
                        "content": (
                            "Une classe encapsule état (attributs) et comportements (méthodes). "
                            "Le décorateur `@property` expose des attributs privés avec validation. "
                            "`__str__` définit la représentation lisible."
                        ),
                        "code": (
                            "class CompteBancaire:\n"
                            "    def __init__(self, titulaire: str, solde: float = 0.0):\n"
                            "        self.titulaire = titulaire\n"
                            "        self._solde    = solde  # attribut privé\n\n"
                            "    @property\n"
                            "    def solde(self) -> float:\n"
                            "        return self._solde\n\n"
                            "    def deposer(self, montant: float) -> None:\n"
                            "        if montant <= 0:\n"
                            "            raise ValueError(f'Montant invalide : {montant}')\n"
                            "        self._solde += montant\n\n"
                            "    def retirer(self, montant: float) -> None:\n"
                            "        if montant > self._solde:\n"
                            "            raise ValueError('Solde insuffisant')\n"
                            "        self._solde -= montant\n\n"
                            "    def __str__(self) -> str:\n"
                            "        return f'Compte({self.titulaire}, {self._solde:.2f}€)'\n\n"
                            "compte = CompteBancaire('Alice', 500)\n"
                            "compte.deposer(200)\n"
                            "print(compte)  # Compte(Alice, 700.00€)\n"
                        ),
                    },
                ],
                "exercises": [
                    {
                        "title":      "Système de bibliothèque",
                        "difficulty": "Intermédiaire",
                        "duration":   "60 min",
                        "statement":  (
                            "Implémentez 3 classes :\n"
                            "- `Livre(titre, auteur, isbn)` avec attribut `disponible`\n"
                            "- `Membre(nom, email)` avec quota de 3 emprunts max\n"
                            "- `Bibliotheque` avec méthodes `emprunter(isbn, email)` et `retourner(isbn, email)`"
                        ),
                        "hint":      "Utilisez un dict `{isbn: Livre}` dans Bibliotheque.",
                        "solution":  (
                            "class Livre:\n"
                            "    def __init__(self, titre: str, auteur: str, isbn: str):\n"
                            "        self.titre     = titre\n"
                            "        self.auteur    = auteur\n"
                            "        self.isbn      = isbn\n"
                            "        self.disponible = True\n\n"
                            "class Membre:\n"
                            "    QUOTA = 3\n"
                            "    def __init__(self, nom: str, email: str):\n"
                            "        self.nom     = nom\n"
                            "        self.email   = email\n"
                            "        self.emprunts: list[str] = []\n"
                            "    def peut_emprunter(self) -> bool:\n"
                            "        return len(self.emprunts) < self.QUOTA\n\n"
                            "class Bibliotheque:\n"
                            "    def __init__(self):\n"
                            "        self.livres:  dict[str, Livre]  = {}\n"
                            "        self.membres: dict[str, Membre] = {}\n\n"
                            "    def emprunter(self, isbn: str, email: str) -> None:\n"
                            "        livre  = self.livres.get(isbn)\n"
                            "        membre = self.membres.get(email)\n"
                            "        if not livre:               raise ValueError('Livre introuvable')\n"
                            "        if not livre.disponible:    raise ValueError('Livre non disponible')\n"
                            "        if not membre.peut_emprunter(): raise ValueError('Quota atteint')\n"
                            "        livre.disponible = False\n"
                            "        membre.emprunts.append(isbn)\n"
                        ),
                    },
                ],
                "common_errors": [
                    "Oublier `self` en premier argument → TypeError",
                    "Attributs de classe mutables partagés entre instances",
                    "Ne pas appeler `super().__init__()` → attributs du parent manquants",
                ],
            },
        ],
        "quiz": [
            ("Différence list et tuple ?",
             "List : mutable `[]`. Tuple : immuable `()`. Tuples hashables et légèrement plus rapides."),
            ("Qu'est-ce que le GIL ?",
             "Global Interpreter Lock — verrou qui empêche l'exécution parallèle de threads Python."),
            ("Différence `==` et `is` ?",
             "`==` compare les valeurs. `is` compare les identités mémoire (`id()`)."),
            ("Qu'est-ce qu'un générateur ?",
             "Fonction avec `yield` qui produit des valeurs à la demande, économisant de la mémoire."),
            ("À quoi sert `@property` ?",
             "Expose une méthode comme un attribut, permettant getter/setter avec validation."),
            ("Différence `*args` et `**kwargs` ?",
             "`*args` : arguments positionnels variables (tuple). `**kwargs` : nommés variables (dict)."),
        ],
        "schedule": [
            ("Jour 1", "Variables, types, opérateurs, f-strings",              ["int", "str", "print"]),
            ("Jour 2", "Structures de contrôle, boucles, fonctions",            ["if", "for", "def"]),
            ("Jour 3", "Listes, tuples, dicts, sets, comprehensions",           ["list", "dict", "set"]),
            ("Jour 4", "POO : classes, héritage, méthodes spéciales",           ["class", "__init__"]),
            ("Jour 5", "Fichiers, exceptions, modules",                          ["open()", "try/except"]),
            ("Jour 6", "Décorateurs, générateurs, concurrence",                 ["yield", "asyncio"]),
            ("Jour 7", "Projet final : CLI + tests unitaires",                   ["pytest", "argparse"]),
        ],
    },

    # ── Machine Learning ──────────────────────────────────────────────────
    "machine learning": {
        "title":       "Machine Learning — Théorie et Pratique",
        "icon":        "🤖",
        "domain":      "Intelligence Artificielle",
        "prereqs":     "Python, mathématiques de base (algèbre linéaire, statistiques)",
        "description": "Maîtrisez le ML supervisé, non supervisé, et le déploiement de modèles.",
        "careers":     ["Data Scientist", "ML Engineer", "Analyste Data"],
        "chapters": [
            {
                "title": "Fondamentaux ML et Workflow",
                "objectives": [
                    "Comprendre le workflow ML complet (données → modèle → évaluation)",
                    "Maîtriser pandas et numpy pour la manipulation de données",
                ],
                "key_concepts": ["overfitting", "underfitting", "train/test split", "cross-validation", "métriques"],
                "sections": [
                    {
                        "title": "Workflow Machine Learning",
                        "content": (
                            "Un projet ML suit toujours ce workflow :\n"
                            "1. **Collecte** des données\n"
                            "2. **Exploration** (EDA) — distributions, corrélations, valeurs manquantes\n"
                            "3. **Préprocessing** — nettoyage, encodage, normalisation\n"
                            "4. **Modélisation** — choix algorithmique, entraînement\n"
                            "5. **Évaluation** — métriques, validation croisée\n"
                            "6. **Déploiement** — API, conteneurisation\n\n"
                            "**Overfitting** : modèle trop adapté au train, mauvais en test.\n"
                            "**Underfitting** : modèle trop simple, mauvais partout."
                        ),
                        "code": (
                            "import pandas as pd\n"
                            "import numpy as np\n"
                            "from sklearn.model_selection import train_test_split\n"
                            "from sklearn.preprocessing import StandardScaler\n\n"
                            "# Chargement et exploration\n"
                            "df = pd.read_csv('donnees.csv')\n"
                            "print(df.describe())        # statistiques descriptives\n"
                            "print(df.isnull().sum())    # valeurs manquantes\n\n"
                            "# Séparation features / cible\n"
                            "X = df.drop('cible', axis=1)\n"
                            "y = df['cible']\n\n"
                            "# Split train/test (80/20)\n"
                            "X_train, X_test, y_train, y_test = train_test_split(\n"
                            "    X, y, test_size=0.2, random_state=42\n"
                            ")\n\n"
                            "# Normalisation (fit UNIQUEMENT sur train !)\n"
                            "scaler = StandardScaler()\n"
                            "X_train = scaler.fit_transform(X_train)\n"
                            "X_test  = scaler.transform(X_test)\n"
                        ),
                    },
                ],
                "exercises": [
                    {
                        "title":      "Pipeline sklearn complet",
                        "difficulty": "Débutant",
                        "duration":   "45 min",
                        "statement":  (
                            "Sur le dataset Iris (sklearn.datasets.load_iris) :\n"
                            "1. Séparez en train/test (stratified)\n"
                            "2. Entraînez un RandomForestClassifier\n"
                            "3. Affichez accuracy, rapport de classification et matrice de confusion"
                        ),
                        "hint":       "Utilisez `classification_report` et `confusion_matrix` de sklearn.",
                        "solution":   (
                            "from sklearn.datasets import load_iris\n"
                            "from sklearn.ensemble import RandomForestClassifier\n"
                            "from sklearn.model_selection import train_test_split\n"
                            "from sklearn.metrics import classification_report, confusion_matrix\n\n"
                            "X, y = load_iris(return_X_y=True)\n"
                            "X_train, X_test, y_train, y_test = train_test_split(\n"
                            "    X, y, test_size=0.2, random_state=42, stratify=y\n"
                            ")\n"
                            "clf = RandomForestClassifier(n_estimators=100, random_state=42)\n"
                            "clf.fit(X_train, y_train)\n"
                            "y_pred = clf.predict(X_test)\n"
                            "print(f'Accuracy : {(y_pred == y_test).mean():.2%}')\n"
                            "print(classification_report(y_test, y_pred))\n"
                            "print(confusion_matrix(y_test, y_pred))\n"
                        ),
                    },
                ],
                "common_errors": [
                    "Appliquer StandardScaler sur le dataset complet avant le split → fuite de données (data leakage)",
                    "Ignorer le déséquilibre de classes → accuracy trompeuse",
                    "Optimiser sur le test set → surapprentissage caché",
                ],
            },
        ],
        "quiz": [
            ("Différence overfitting et underfitting ?",
             "Overfitting : trop adapté au train, mauvais en test. Underfitting : trop simple, mauvais partout."),
            ("Qu'est-ce que la validation croisée ?",
             "Diviser en k folds, entraîner k fois. Estimation plus robuste des performances réelles."),
            ("Différence classification et régression ?",
             "Classification : prédire une catégorie. Régression : prédire une valeur numérique continue."),
            ("Qu'est-ce que le feature engineering ?",
             "Créer ou transformer des variables : normalisation, encodage, nouvelles features dérivées."),
            ("À quoi sert la matrice de confusion ?",
             "Évaluer un classifieur : vrais/faux positifs/négatifs → précision, rappel, F1-score."),
        ],
        "schedule": [
            ("Jour 1", "Introduction ML, types d'apprentissage, pandas/numpy",  ["DataFrame", "numpy"]),
            ("Jour 2", "Régression linéaire, évaluation, métriques MSE/R²",      ["LinearRegression"]),
            ("Jour 3", "Classification : KNN, SVM, Random Forest",               ["KNeighbors", "SVC"]),
            ("Jour 4", "Feature engineering, preprocessing, encodage",            ["LabelEncoder", "Pipeline"]),
            ("Jour 5", "Validation croisée, GridSearchCV, RandomSearch",          ["cross_val_score"]),
            ("Jour 6", "Clustering K-means, PCA, réduction dimensionnelle",       ["KMeans", "PCA"]),
            ("Jour 7", "Projet final : pipeline complet + API FastAPI",            ["FastAPI", "joblib"]),
        ],
    },

    # ── Deep Learning ─────────────────────────────────────────────────────
    "deep learning": {
        "title":       "Deep Learning avec PyTorch",
        "icon":        "🧬",
        "domain":      "Intelligence Artificielle",
        "prereqs":     "Python, Machine Learning de base, algèbre linéaire",
        "description": "Réseaux de neurones, CNN, Transformers et fine-tuning avec PyTorch.",
        "careers":     ["Deep Learning Engineer", "NLP Engineer", "Computer Vision Engineer"],
        "chapters": [
            {
                "title": "Réseaux de Neurones avec PyTorch",
                "objectives": [
                    "Comprendre la rétropropagation et les tenseurs PyTorch",
                    "Construire et entraîner un MLP (Multi-Layer Perceptron)",
                ],
                "key_concepts": ["tensor", "autograd", "backward()", "optimizer", "DataLoader", "epoch"],
                "sections": [
                    {
                        "title": "Tenseurs et Autograd",
                        "content": (
                            "PyTorch centre tout autour du **tensor** — tableau N-dimensionnel avec gradient.\n\n"
                            "`requires_grad=True` active le suivi des gradients.\n"
                            "`loss.backward()` calcule les gradients par rétropropagation.\n"
                            "`optimizer.step()` met à jour les poids.\n"
                            "`optimizer.zero_grad()` remet les gradients à zéro avant chaque batch."
                        ),
                        "code": (
                            "import torch\n"
                            "import torch.nn as nn\n"
                            "import torch.optim as optim\n\n"
                            "# Modèle MLP simple\n"
                            "class MLP(nn.Module):\n"
                            "    def __init__(self, entree: int, cache: int, sortie: int):\n"
                            "        super().__init__()\n"
                            "        self.reseau = nn.Sequential(\n"
                            "            nn.Linear(entree, cache),\n"
                            "            nn.ReLU(),\n"
                            "            nn.Dropout(0.3),\n"
                            "            nn.Linear(cache, sortie),\n"
                            "        )\n\n"
                            "    def forward(self, x: torch.Tensor) -> torch.Tensor:\n"
                            "        return self.reseau(x)\n\n"
                            "# Boucle d'entraînement\n"
                            "model     = MLP(784, 256, 10)\n"
                            "optimizer = optim.Adam(model.parameters(), lr=1e-3)\n"
                            "criterion = nn.CrossEntropyLoss()\n\n"
                            "for epoch in range(10):\n"
                            "    model.train()\n"
                            "    for X_batch, y_batch in dataloader:\n"
                            "        optimizer.zero_grad()         # 1. Reset gradients\n"
                            "        sortie = model(X_batch)       # 2. Forward pass\n"
                            "        perte  = criterion(sortie, y_batch)  # 3. Calcul loss\n"
                            "        perte.backward()              # 4. Backpropagation\n"
                            "        optimizer.step()              # 5. Mise à jour poids\n"
                        ),
                    },
                ],
                "exercises": [
                    {
                        "title":      "Classificateur MNIST",
                        "difficulty": "Intermédiaire",
                        "duration":   "90 min",
                        "statement":  (
                            "Entraînez un MLP sur MNIST (chiffres manuscrits) :\n"
                            "1. Téléchargez MNIST avec `torchvision.datasets`\n"
                            "2. Définissez un MLP (784 → 256 → 128 → 10)\n"
                            "3. Entraînez 5 epochs avec Adam\n"
                            "4. Atteignez > 97% d'accuracy sur le test set"
                        ),
                        "hint":       "Normalisez les pixels en [0,1]. Utilisez `model.eval()` et `torch.no_grad()` pour l'évaluation.",
                        "solution":   (
                            "import torch\n"
                            "import torch.nn as nn\n"
                            "from torchvision import datasets, transforms\n"
                            "from torch.utils.data import DataLoader\n\n"
                            "transform = transforms.Compose([transforms.ToTensor(), transforms.Normalize((0.5,), (0.5,))])\n"
                            "train_set = datasets.MNIST('.', train=True,  download=True, transform=transform)\n"
                            "test_set  = datasets.MNIST('.', train=False, download=True, transform=transform)\n"
                            "train_loader = DataLoader(train_set, batch_size=64, shuffle=True)\n"
                            "test_loader  = DataLoader(test_set,  batch_size=256)\n\n"
                            "model = nn.Sequential(\n"
                            "    nn.Flatten(),\n"
                            "    nn.Linear(784, 256), nn.ReLU(), nn.Dropout(0.2),\n"
                            "    nn.Linear(256, 128), nn.ReLU(),\n"
                            "    nn.Linear(128, 10)\n"
                            ")\n"
                            "optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)\n"
                            "criterion = nn.CrossEntropyLoss()\n\n"
                            "for epoch in range(5):\n"
                            "    model.train()\n"
                            "    for X, y in train_loader:\n"
                            "        optimizer.zero_grad()\n"
                            "        loss = criterion(model(X), y)\n"
                            "        loss.backward()\n"
                            "        optimizer.step()\n\n"
                            "model.eval()\n"
                            "correct = 0\n"
                            "with torch.no_grad():\n"
                            "    for X, y in test_loader:\n"
                            "        correct += (model(X).argmax(1) == y).sum().item()\n"
                            "print(f'Accuracy : {correct / len(test_set):.2%}')\n"
                        ),
                    },
                ],
                "common_errors": [
                    "Oublier `optimizer.zero_grad()` → gradients qui s'accumulent",
                    "Évaluer en mode `model.train()` → dropout actif, résultats aléatoires",
                    "Ne pas déplacer les tenseurs sur GPU (`tensor.to(device)`) → crash",
                ],
            },
        ],
        "quiz": [
            ("Qu'est-ce que la rétropropagation ?",
             "Algorithme qui calcule le gradient de la perte par rapport à chaque poids via la règle de la chaîne."),
            ("Différence `model.train()` et `model.eval()` ?",
             "train() : active Dropout et BatchNorm en mode entraînement. eval() : les désactive pour l'inférence."),
            ("Pourquoi `optimizer.zero_grad()` ?",
             "PyTorch accumule les gradients par défaut. Sans zero_grad(), ils s'additionnent à chaque batch."),
            ("Qu'est-ce qu'un Transformer ?",
             "Architecture basée sur l'attention (Self-Attention) sans récurrence. Base de BERT, GPT, etc."),
        ],
        "schedule": [
            ("Jour 1", "Tenseurs PyTorch, autograd, opérations",              ["torch.tensor", "backward"]),
            ("Jour 2", "MLP, nn.Module, boucle entraînement",                 ["nn.Linear", "nn.Sequential"]),
            ("Jour 3", "CNN pour la vision (Conv2d, MaxPool)",                 ["nn.Conv2d", "torchvision"]),
            ("Jour 4", "RNN/LSTM pour les séquences",                          ["nn.LSTM", "nn.GRU"]),
            ("Jour 5", "Transfer Learning et fine-tuning",                     ["resnet", "freeze layers"]),
            ("Jour 6", "Transformers et Attention",                            ["nn.MultiheadAttention"]),
            ("Jour 7", "Projet : fine-tuning HuggingFace + déploiement",       ["AutoModel", "FastAPI"]),
        ],
    },
}


# ──────────────────────────────────────────────────────────────────────────
# Ressources externes par domaine
# ──────────────────────────────────────────────────────────────────────────
RESOURCES: dict[str, dict] = {
    "python": {
        "youtube": [
            ("Corey Schafer — Python Tutorials",       "https://www.youtube.com/@coreyms"),
            ("Tech With Tim — Python Projects",         "https://www.youtube.com/@TechWithTim"),
        ],
        "docs": [
            ("Documentation officielle Python 3",       "https://docs.python.org/3/"),
            ("Real Python — Tutoriels avancés",          "https://realpython.com/"),
        ],
        "github": [
            ("TheAlgorithms/Python",                    "https://github.com/TheAlgorithms/Python"),
            ("psf/black — Formateur de code",           "https://github.com/psf/black"),
        ],
        "courses": [
            ("CS50P — Python Harvard (GRATUIT)",        "https://cs50.harvard.edu/python/"),
            ("OpenClassrooms — Python",                  "https://openclassrooms.com/fr/courses/7168871-apprenez-les-bases-du-langage-python"),
        ],
        "books": [
            ("Fluent Python — Luciano Ramalho",         "https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/"),
            ("Python Crash Course — Eric Matthes",       "https://nostarch.com/python-crash-course-3rd-edition"),
        ],
        "practice": [
            ("LeetCode — Exercices Python",              "https://leetcode.com/"),
            ("Exercism.io — Challenges Python",          "https://exercism.org/tracks/python"),
        ],
    },
    "machine learning": {
        "youtube": [
            ("StatQuest — ML visuellement",             "https://www.youtube.com/@statquest"),
            ("Andrej Karpathy — Deep Learning",          "https://www.youtube.com/@AndrejKarpathy"),
        ],
        "docs": [
            ("scikit-learn Documentation",               "https://scikit-learn.org/stable/"),
            ("Kaggle — Datasets et Notebooks",           "https://www.kaggle.com/"),
        ],
        "github": [
            ("scikit-learn/scikit-learn",               "https://github.com/scikit-learn/scikit-learn"),
            ("huggingface/transformers",                 "https://github.com/huggingface/transformers"),
        ],
        "courses": [
            ("Fast.ai — Practical Deep Learning",       "https://course.fast.ai/"),
            ("Google ML Crash Course (GRATUIT)",         "https://developers.google.com/machine-learning/crash-course"),
        ],
        "books": [
            ("Hands-On ML — Aurélien Géron",            "https://www.oreilly.com/library/view/hands-on-machine-learning/9781098125967/"),
            ("Mathematics for ML — Deisenroth (PDF)",   "https://mml-book.github.io/"),
        ],
        "practice": [
            ("Kaggle Competitions",                      "https://www.kaggle.com/competitions"),
            ("Papers With Code",                         "https://paperswithcode.com/"),
        ],
    },
    "deep learning": {
        "youtube": [
            ("Andrej Karpathy — Neural Nets",           "https://www.youtube.com/@AndrejKarpathy"),
            ("3Blue1Brown — Neural Networks",            "https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi"),
        ],
        "docs": [
            ("PyTorch Documentation",                    "https://pytorch.org/docs/stable/"),
            ("HuggingFace — Transformers",               "https://huggingface.co/docs/transformers/"),
        ],
        "github": [
            ("pytorch/pytorch",                         "https://github.com/pytorch/pytorch"),
            ("karpathy/micrograd — Autograd from scratch", "https://github.com/karpathy/micrograd"),
        ],
        "courses": [
            ("Deep Learning Specialization — Coursera", "https://www.coursera.org/specializations/deep-learning"),
            ("Fast.ai — Practical Deep Learning",       "https://course.fast.ai/"),
        ],
        "books": [
            ("Deep Learning — Goodfellow (PDF gratuit)", "https://www.deeplearningbook.org/"),
            ("Programming PyTorch — Ian Pointer",        "https://www.oreilly.com/library/view/programming-pytorch-for/9781492045342/"),
        ],
        "practice": [
            ("HuggingFace Model Hub",                   "https://huggingface.co/models"),
            ("Papers With Code — State of the Art",     "https://paperswithcode.com/sota"),
        ],
    },
    "blockchain": {
        "youtube": [
            ("Hasheur — Comprendre la Blockchain", "https://www.youtube.com/@Hasheur"),
            ("EatTheBlocks — Solidity Tutorials", "https://www.youtube.com/@EatTheBlocks"),
        ],
        "docs": [
            ("Solidity Documentation", "https://docs.soliditylang.org/"),
            ("Ethereum.org Developers", "https://ethereum.org/en/developers/"),
        ],
        "github": [
            ("smartcontractkit/full-blockchain-solidity-course", "https://github.com/smartcontractkit/full-blockchain-solidity-course-py"),
            ("ethereum/go-ethereum", "https://github.com/ethereum/go-ethereum"),
        ],
        "courses": [
            ("Blockchain Council", "https://www.blockchain-council.org/"),
            ("CryptoZombies — Learn to Code DApps", "https://cryptozombies.io/"),
        ],
    },
    "anglais": {
        "youtube": [
            ("Learn English with TV Series", "https://www.youtube.com/@LearnEnglishWithTVSeries"),
            ("BBC Learning English", "https://www.youtube.com/@bbclearningenglish"),
        ],
        "docs": [
            ("Cambridge Dictionary", "https://dictionary.cambridge.org/"),
            ("British Council — Business English", "https://learnenglish.britishcouncil.org/business-english"),
        ],
        "courses": [
            ("Duolingo", "https://www.duolingo.com/"),
            ("Wall Street English", "https://www.wallstreetenglish.fr/"),
        ],
    },
    "marketing": {
        "youtube": [
            ("HubSpot Marketing", "https://www.youtube.com/@HubSpotMarketing"),
            ("Neil Patel", "https://www.youtube.com/@neilpatel"),
        ],
        "docs": [
            ("Google Ads Help", "https://support.google.com/google-ads/"),
            ("Meta Blueprint", "https://www.facebook.com/business/learn"),
        ],
        "courses": [
            ("Google Digital Garage", "https://learndigital.withgoogle.com/digitalgarage"),
            ("SEMRush Academy", "https://www.semrush.com/academy/"),
        ],
    },
    "management": {
        "youtube": [
            ("Harvard Business Review", "https://www.youtube.com/@hbr"),
            ("Project Management Institute", "https://www.youtube.com/@PMInstitute"),
        ],
        "docs": [
            ("Agile Manifesto", "https://agilemanifesto.org/"),
            ("Scrum Guide", "https://scrumguides.org/"),
        ],
    },
}


# ──────────────────────────────────────────────────────────────────────────
# Fonctions utilitaires
# ──────────────────────────────────────────────────────────────────────────
def resolve_subject(raw: str) -> str:
    """Résout les alias et les mots-clés pour retourner la clé de domaine."""
    s = raw.lower().strip()
    # 1. Check exact aliases
    if s in ALIASES: return ALIASES[s]
    
    # 2. Keyword detection with word boundaries for short words
    import re
    kw_map = {
        "blockchain": ["blockchain", "crypto", "solidity", "ethereum", "bitcoin", "nft", "web3"],
        "python":     ["python", "flask", "fastapi", "django"],
        "machine learning": [r"\bia\b", r"\bai\b", r"\bml\b", "machine learning", "intelligence artificielle"],
        "deep learning":    ["deep learning", "réseaux de neurones", "pytorch", "tensorflow"],
        "javascript": ["javascript", "js", "react", "node", "typescript", "angular", "vue"],
        "anglais":    ["anglais", "english", "toeic", "toefl", "langue"],
        "marketing":  ["marketing", "seo", "vente", "pub", "ads", "digital"],
        "management": ["management", "gestion", "projet", "agile", "scrum", "leader"],
        "arabe":      ["arabe", "arabic"],
    }
    for target, keywords in kw_map.items():
        for k in keywords:
            if k.startswith(r"\b"): # Regex check
                if re.search(k, s): return target
            elif k in s: # Simple substring for longer words
                return target
            
    return s


def get_course(subject: str) -> dict | None:
    """Retourne les données d'un domaine, ou None si inconnu."""
    return COURSES.get(resolve_subject(subject))


def get_resources(subject: str) -> dict:
    """Retourne les ressources d'un domaine (dict vide si inconnu)."""
    return RESOURCES.get(resolve_subject(subject), {})


def list_subjects() -> list[str]:
    """Retourne la liste des domaines disponibles."""
    return sorted(COURSES.keys())


def fuzzy_match(query: str, threshold: float = 0.5) -> str | None:
    """
    Trouve le domaine le plus proche par similarité de chaînes.
    Retourne la clé du domaine ou None si aucun match.
    """
    from difflib import SequenceMatcher
    q = query.lower().strip()

    # Vérifier d'abord les alias exacts
    resolved = resolve_subject(q)
    if resolved in COURSES:
        return resolved

    # Vérification par sous-chaîne (plus intuitif pour l'utilisateur)
    for key in COURSES:
        if q in key or key in q:
            return key

    # Fuzzy matching classique sur les clés
    best_key   = None
    best_score = threshold
    for key in COURSES:
        score = SequenceMatcher(None, q, key).ratio()
        if score > best_score:
            best_score = score
            best_key   = key

    return best_key

# ──────────────────────────────────────────────────────────────────────────
# Chargement dynamique des formations JSON
# ──────────────────────────────────────────────────────────────────────────
import json
import re as _re
from pathlib import Path
from collections import Counter as _Counter

def _is_quality_content(data: dict) -> bool:
    """
    Vérifie que le contenu d'une formation n'est pas du remplissage
    (phrases répétées mécaniquement par un script template), n'est pas trop court,
    et ne se termine pas par une coupure brutale de phrase.
    
    Retourne True si le contenu est de qualité, False si c'est du template ou tronqué.
    """
    chapters = data.get("chapters") or data.get("chapitres") or []
    if len(chapters) < 4:
        return False
        
    for ch in chapters:
        sections = ch.get("sections") or []
        ch_content = ""
        for sec in sections:
            ch_content += (sec.get("content") or sec.get("contenu") or "") + "\n"
            
        if not ch_content.strip():
            return False
            
        # ── Test 0 : Détection de contenu trop court ou coupé ──
        lines = [l.strip() for l in ch_content.split('\n') if l.strip()]
        # Minimum 20 lignes et 700 caractères par chapitre pour être considéré comme un cours de qualité
        if len(lines) < 20 or len(ch_content) < 700:
            return False
            
        # Détection de coupure brutale (ex: finit par une lettre sans ponctuation dans un texte court)
        stripped_content = ch_content.strip()
        if stripped_content and stripped_content[-1].isalpha():
            if not stripped_content.endswith((".", "!", "?", "📚", "*", "»", "\"", ")")):
                # Si ça finit au milieu d'un mot et que la longueur totale du chapitre est faible
                if len(ch_content) < 800:
                    return False
            
        # ── Test 1 : Détection de phrases répétées ──
        # Diviser en phrases (par ".")
        sentences = [s.strip() for s in ch_content.split(".") if len(s.strip()) > 20]
        if len(sentences) >= 5:
            counter = _Counter(sentences)
            most_common_count = counter.most_common(1)[0][1] if counter else 0
            # Si une phrase représente >60% du contenu → poubelle
            if most_common_count > len(sentences) * 0.6:
                return False
        
        # ── Test 2 : Ratio unique/total trop bas ──
        if len(sentences) >= 10:
            unique_ratio = len(set(sentences)) / len(sentences)
            if unique_ratio < 0.15:  # Moins de 15% de phrases uniques
                return False
    
    # ── Test 3 : Quiz placeholder ──
    quiz = data.get("quiz") or []
    if quiz and isinstance(quiz, list) and len(quiz) > 3:
        placeholder_count = 0
        for q in quiz:
            if isinstance(q, dict):
                # Vérifier les réponses template
                reponses = q.get("reponses") or q.get("options") or []
                for r in reponses:
                    texte = r.get("texte", "") if isinstance(r, dict) else str(r)
                    if "Correcte" in texte and "Incorrecte" in texte[:50]:
                        placeholder_count += 1
                        break
                    if "Reponse A" in texte or "Réponse A" in texte:
                        placeholder_count += 1
                        break
        # Si >70% des quiz sont des placeholders → marquer
        if placeholder_count > len(quiz) * 0.7:
            # On ne rejette pas tout le fichier pour les quiz,
            # mais on vide les quiz pour qu'ils soient régénérés
            data["quiz"] = []
    
    return True


def _normalize_course(data: Any) -> Any:
    """Normalise les clés (Français -> Anglais) pour la compatibilité UI."""
    if not isinstance(data, dict):
        return data
    
    mapping = {
        "chapitres":    "chapters",
        "titre":        "title",
        "sections":     "sections",
        "exercice":      "exercises",
        "exercices":     "exercises",
        "objectifs":     "objectives",
        "points_cles":   "key_concepts",
        "contenu":       "content",
        "erreurs_frequentes": "common_errors"
    }
    
    new_data = {}
    for k, v in data.items():
        new_key = mapping.get(k, k)
        if isinstance(v, list):
            new_data[new_key] = [_normalize_course(i) for i in v]
        elif isinstance(v, dict):
            new_data[new_key] = _normalize_course(v)
        else:
            new_data[new_key] = v
            
    # Support des exercices au singulier (objet) vs pluriel (liste)
    if "exercises" in new_data and isinstance(new_data["exercises"], dict):
        new_data["exercises"] = [new_data["exercises"]]
        
    return new_data

def load_json_courses():
    """
    Charge automatiquement toutes les formations JSON depuis le dossier
    `data/formations_json/` et les ajoute au dictionnaire COURSES.
    Filtre les fichiers de mauvaise qualité (contenu répétitif template).
    """
    json_dir = Path(__file__).parent / "formations_json"
    if not json_dir.exists():
        json_dir.mkdir(parents=True, exist_ok=True)
        return

    loaded = 0
    skipped = 0
    
    for file in json_dir.rglob("*.json"):
        try:
            with open(file, "r", encoding="utf-8") as f:
                course_data = json.load(f)
                
            # Normalisation
            course_data = _normalize_course(course_data)
            
            # ── FILTRE QUALITÉ : rejeter le contenu poubelle ──
            if not _is_quality_content(course_data):
                skipped += 1
                print(f"[QUALITE] REJETE (contenu repetitif) : {file.name}")
                continue
                
            # Si le JSON enveloppe la formation dans une clé (ex: {"angular": {...}})
            if isinstance(course_data, dict) and len(course_data) == 1 and isinstance(list(course_data.values())[0], dict):
                key = list(course_data.keys())[0]
                COURSES[key.lower().strip()] = course_data[key]
            else:
                # Sinon on utilise le nom du fichier comme clé
                course_key = file.stem.lower().replace("_", " ").strip()
                COURSES[course_key] = course_data
            loaded += 1
                
        except Exception as e:
            print(f"[Attention] Erreur de chargement de la formation JSON {file.name} : {e}")
    
    print(f"[FORMATIONS] {loaded} chargees, {skipped} rejetees (qualite insuffisante)")

# On exécute le chargement au démarrage
load_json_courses()
