#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════════════════╗
║         SKILLFLOW — MASTER DATASET GENERATOR  v6.0                      ║
║                                                                           ║
║  Sources  : Wikipedia FR · MDN · MIT OCW · freeCodeCamp                  ║
║             Khan Academy · OpenClassrooms · Coursera · edX               ║
║                                                                           ║
║  Sorties  : JSON structuré  → formations complètes (chapitres, quiz…)    ║
║             JSONL fine-tune → paires prompt/response pour LLM            ║
║                                                                           ║
║  Domaines : Tech · IA/Data · Business · Sciences · Langues · Design      ║
║                                                                           ║
║  Install  : pip install requests beautifulsoup4 lxml tqdm                ║
║                                                                           ║
║  Usage    :                                                               ║
║    python skillflow_dataset_generator_v6.py                  # menu      ║
║    python skillflow_dataset_generator_v6.py --sujet python               ║
║    python skillflow_dataset_generator_v6.py --domaine tech               ║
║    python skillflow_dataset_generator_v6.py --tous                       ║
║    python skillflow_dataset_generator_v6.py --liste                      ║
║    python skillflow_dataset_generator_v6.py --merge                      ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
import random
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urljoin

# ── Dépendances ───────────────────────────────────────────────────────────────

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("❌  pip install requests beautifulsoup4 lxml tqdm")
    sys.exit(1)

try:
    from tqdm import tqdm
    TQDM = True
except ImportError:
    TQDM = False


# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

DIR_ROOT  = Path("data/dataset_skillflow")
DIR_JSON  = DIR_ROOT / "formations_json"
DIR_JSONL = DIR_ROOT / "finetune_jsonl"
DIR_CACHE = DIR_ROOT / ".cache"

for _d in [DIR_JSON, DIR_JSONL, DIR_CACHE]:
    _d.mkdir(parents=True, exist_ok=True)

DELAY_MIN = 2.0     # secondes entre requêtes (poli)
DELAY_MAX = 4.0
CACHE_TTL = 86_400 * 7   # 7 jours

HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
    "DNT": "1",
}

SESSION = requests.Session()
SESSION.headers.update(HTTP_HEADERS)


# ══════════════════════════════════════════════════════════════════════════════
# CATALOGUE  —  17 formations × 6 domaines
# ══════════════════════════════════════════════════════════════════════════════
#
# Chaque sujet déclare ses sources dans l'ordre de priorité :
#   ("wiki",    "Titre_Wikipedia_FR")
#   ("mdn",     "/chemin/MDN")
#   ("w3",      "/chemin/W3Schools")
#   ("mit",     "/courses/slug/")
#   ("khan",    "/math/algebra")          ← chemin relatif Khan Academy
#   ("oc",      "/fr/courses/slug")       ← OpenClassrooms
#   ("coursera","/learn/slug")            ← Coursera
#   ("edx",     "/learn/slug")            ← edX
#   ("fcc",     "/learn/section/")        ← freeCodeCamp

CATALOGUE = {

    # ─────────────────────────────── TECH ────────────────────────────────────

    "python": {
        "titre":   "Python — langage de programmation polyvalent",
        "domaine": "tech",
        "niveau":  "débutant à avancé",
        "sources": [
            ("wiki",     "Python_(langage)"),
            ("wiki",     "Programmation_orientée_objet"),
            ("w3",       "/python/default.asp"),
            ("fcc",      "/learn/scientific-computing-with-python/"),
            ("coursera", "/learn/python"),
            ("edx",      "/learn/python"),
            ("oc",       "/fr/courses/7168871-apprenez-les-bases-du-langage-python"),
        ],
        "chapitres": [
            "Variables, types, opérateurs et fonctions",
            "Structures de données : listes, dicts, sets, tuples",
            "Programmation orientée objet et gestion des exceptions",
            "Modules avancés, décorateurs et bonnes pratiques",
        ],
        "quiz": [
            ("Différence entre list et tuple ?",
             "List : mutable [], modifiable après création. Tuple : immuable (), plus rapide, hashable. Utiliser tuple pour des données fixes."),
            ("Qu'est-ce que le GIL Python ?",
             "Global Interpreter Lock : verrou CPython qui empêche l'exécution parallèle de threads. Contourné avec multiprocessing ou asyncio."),
            ("Différence == et 'is' ?",
             "== compare les valeurs. 'is' compare les identités mémoire. Utiliser 'is' uniquement pour None, True, False."),
            ("Qu'est-ce qu'un décorateur ?",
             "Fonction qui prend une fonction en argument et retourne une fonction enrichie. Syntaxe @decorateur. Utile pour logging, auth, timing."),
            ("Qu'est-ce qu'un générateur ?",
             "Fonction avec yield qui produit des valeurs à la demande. Économique en mémoire. Idéal pour les grands datasets."),
            ("Différence *args et **kwargs ?",
             "*args : tuple d'arguments positionnels variables. **kwargs : dict d'arguments nommés. Ordre : positionnels, *args, keyword-only, **kwargs."),
            ("Qu'est-ce qu'une compréhension de liste ?",
             "[expression for x in iterable if condition]. Plus lisible et souvent plus rapide qu'une boucle for explicite."),
            ("À quoi sert 'with' ?",
             "Context manager : garantit l'exécution de __exit__ même en cas d'exception. Idéal pour fichiers, connexions BDD, verrous."),
            ("Différence deepcopy et copy ?",
             "copy.copy() : copie superficielle, objets imbriqués partagés. copy.deepcopy() : copie récursive complète."),
            ("À quoi sert @property ?",
             "Transforme une méthode en attribut. Getter/setter élégant sans modifier l'interface publique de la classe."),
        ],
    },

    "javascript": {
        "titre":   "JavaScript — langage du web moderne",
        "domaine": "tech",
        "niveau":  "débutant à expert",
        "sources": [
            ("wiki",     "JavaScript"),
            ("wiki",     "ECMAScript"),
            ("mdn",      "/fr/docs/Learn/JavaScript/First_steps/What_is_JavaScript"),
            ("w3",       "/js/default.asp"),
            ("fcc",      "/learn/javascript-algorithms-and-data-structures/"),
            ("coursera", "/learn/html-css-javascript-for-web-developers"),
            ("edx",      "/learn/javascript"),
            ("oc",       "/fr/courses/5543061-ecrivez-du-javascript-pour-le-web"),
        ],
        "chapitres": [
            "Syntaxe ES6+, variables, types et fonctions",
            "DOM, événements et manipulation du HTML",
            "Asynchronisme : Promises, async/await et fetch API",
            "Modules, patterns avancés et écosystème JS",
        ],
        "quiz": [
            ("Différence var, let et const ?",
             "var : portée fonction, hoisting. let : portée bloc, pas de hoisting. const : portée bloc, non réassignable. Toujours préférer let/const."),
            ("Qu'est-ce qu'une closure ?",
             "Fonction qui conserve l'accès aux variables de sa portée externe après fermeture. Base des patterns module et des factories."),
            ("Différence == et === ?",
             "== compare avec coercition de type. === compare valeur ET type sans coercition. Toujours utiliser ===."),
            ("Qu'est-ce que l'event loop ?",
             "Mécanisme qui gère la file de callbacks et microtasks. Permet à JS d'être non-bloquant malgré son thread unique."),
            ("Qu'est-ce que le prototype ?",
             "Mécanisme d'héritage JS : chaque objet a un [[Prototype]] dont il hérite propriétés et méthodes."),
            ("Qu'est-ce qu'une Promise ?",
             "Objet représentant une valeur future. États : pending, fulfilled, rejected. Chaînable via .then()/.catch()/.finally()."),
            ("Qu'est-ce que le destructuring ?",
             "const {a, b} = obj ou const [x, y] = arr. Extrait des valeurs élégamment avec support des valeurs par défaut."),
            ("Différence null et undefined ?",
             "undefined : variable déclarée non assignée. null : absence intentionnelle de valeur, assigné explicitement."),
            ("Qu'est-ce que le spread operator ?",
             "[...arr1, ...arr2] fusionne des tableaux. {...obj, key: val} clone et étend des objets."),
            ("Qu'est-ce qu'un module ES6 ?",
             "import/export : encapsule le code, évite les conflits globaux. import statique (tree-shakable), import() dynamique."),
        ],
    },

    "html_css": {
        "titre":   "HTML & CSS — structure et style du web",
        "domaine": "tech",
        "niveau":  "débutant",
        "sources": [
            ("wiki",     "HTML"),
            ("wiki",     "Feuilles_de_style_en_cascade"),
            ("mdn",      "/fr/docs/Learn/Getting_started_with_the_web/HTML_basics"),
            ("mdn",      "/fr/docs/Learn/CSS/First_steps/What_is_CSS"),
            ("w3",       "/html/default.asp"),
            ("fcc",      "/learn/responsive-web-design/"),
            ("oc",       "/fr/courses/1603881-apprenez-a-creer-des-sites-web-avec-html5-et-css3"),
            ("edx",      "/learn/web-development"),
        ],
        "chapitres": [
            "Balises HTML5, sémantique et accessibilité",
            "CSS : sélecteurs, box model et typographie",
            "Flexbox, CSS Grid et mise en page moderne",
            "Responsive design, animations et bonnes pratiques",
        ],
        "quiz": [
            ("Différence div et span ?",
             "div : bloc (toute la largeur). span : inline (suit le texte). div pour structurer, span pour styler du texte inline."),
            ("Qu'est-ce que le box model ?",
             "content + padding + border + margin. Préférer box-sizing: border-box pour des calculs intuitifs."),
            ("Différence position relative et absolute ?",
             "relative : par rapport à sa position normale dans le flux. absolute : sorti du flux, relatif au parent positionné le plus proche."),
            ("Qu'est-ce que Flexbox ?",
             "Modèle de mise en page 1D. display: flex. Aligne les enfants sur un axe principal ou secondaire."),
            ("Différence Flexbox et Grid ?",
             "Flexbox : 1D (une direction). Grid : 2D (lignes ET colonnes). Grid pour layouts globaux, Flexbox pour composants."),
            ("Qu'est-ce qu'une media query ?",
             "@media (max-width: 768px) {} — applique des styles selon le viewport. Base du responsive design."),
            ("Différence em, rem et px ?",
             "px : fixe. em : relatif au parent (s'accumule). rem : relatif à la racine html (plus prévisible)."),
            ("Qu'est-ce que z-index ?",
             "Contrôle l'empilement des éléments positionnés. Valeur plus élevée = premier plan. Requiert position != static."),
            ("Qu'est-ce que BEM ?",
             ".bloc__element--modificateur. Convention de nommage CSS. Évite les conflits et améliore la lisibilité."),
            ("Qu'est-ce que CSS custom properties ?",
             "--ma-var: #fff; utilisée avec var(--ma-var). Héritée, modifiable via JS. Meilleures que les variables preprocesseur."),
        ],
    },

    "sql": {
        "titre":   "SQL — bases de données relationnelles",
        "domaine": "tech",
        "niveau":  "débutant à avancé",
        "sources": [
            ("wiki",     "SQL"),
            ("wiki",     "Base_de_données_relationnelle"),
            ("wiki",     "Jointure_(informatique)"),
            ("w3",       "/sql/default.asp"),
            ("fcc",      "/learn/relational-database/"),
            ("coursera", "/learn/sql-for-data-science"),
            ("edx",      "/learn/sql"),
            ("khan",     "/computing/computer-programming"),
        ],
        "chapitres": [
            "SELECT, WHERE, ORDER BY et fonctions d'agrégation",
            "JOIN, sous-requêtes et opérateurs ensemblistes",
            "DDL, contraintes, index et transactions",
            "Optimisation, vues matérialisées et modélisation avancée",
        ],
        "quiz": [
            ("Différence DELETE et TRUNCATE ?",
             "DELETE : lignes ciblées, journalisé, rollback possible. TRUNCATE : vide tout, plus rapide, non filtrable."),
            ("Qu'est-ce qu'un index ?",
             "Structure B-tree qui accélère SELECT. Coût : espace disque + ralentissement INSERT/UPDATE/DELETE."),
            ("Différence INNER JOIN et LEFT JOIN ?",
             "INNER : uniquement les correspondances des deux côtés. LEFT : toutes les lignes de gauche + NULL si aucune correspondance."),
            ("À quoi sert GROUP BY ?",
             "Regroupe les lignes par valeur identique. Utilisé avec COUNT, SUM, AVG, MAX, MIN."),
            ("Différence WHERE et HAVING ?",
             "WHERE filtre avant groupement (pas d'agrégats). HAVING filtre après GROUP BY sur les agrégats."),
            ("Qu'est-ce qu'une transaction ACID ?",
             "Atomicité, Cohérence, Isolation, Durabilité. Garantit l'intégrité des données lors d'opérations concurrentes."),
            ("Qu'est-ce qu'une clé étrangère ?",
             "Contrainte référentielle : valeur doit exister dans la table parent. Garantit l'intégrité référentielle."),
            ("Qu'est-ce qu'une VIEW ?",
             "Table virtuelle basée sur une requête SELECT. Simplifie les requêtes complexes, ne stocke pas de données physiques."),
            ("Qu'est-ce que EXPLAIN ?",
             "Affiche le plan d'exécution. Identifie les full table scans coûteux et vérifie l'usage des index."),
            ("Différence UNION et UNION ALL ?",
             "UNION élimine les doublons (tri implicite). UNION ALL conserve tout, plus rapide."),
        ],
    },

    "git": {
        "titre":   "Git & GitHub — gestion de versions et collaboration",
        "domaine": "tech",
        "niveau":  "débutant à intermédiaire",
        "sources": [
            ("wiki",     "Git"),
            ("wiki",     "GitHub"),
            ("w3",       "/git/default.asp"),
            ("fcc",      "/learn/back-end-development-and-apis/"),
            ("oc",       "/fr/courses/2031801-gerez-votre-code-avec-git-et-github"),
            ("edx",      "/learn/computer-science"),
        ],
        "chapitres": [
            "Concepts fondamentaux : init, add, commit, status",
            "Branches : création, merge et résolution de conflits",
            "Remote, GitHub, pull requests et workflows",
            "Commandes avancées : rebase, stash, cherry-pick, bisect",
        ],
        "quiz": [
            ("Différence git merge et git rebase ?",
             "merge : commit de fusion, préserve l'historique. rebase : réécrit l'historique linéairement. Rebase pour un historique propre."),
            ("À quoi sert git stash ?",
             "Sauvegarde temporaire des modifications non committées. git stash pop les restaure. Utile pour changer de branche."),
            ("Différence git reset et git revert ?",
             "reset : réécrit l'historique (dangereux si partagé). revert : crée un commit d'annulation (sûr)."),
            ("Qu'est-ce qu'un conflit de merge ?",
             "Deux branches ont modifié la même zone. Git insère des marqueurs <<<, ===, >>> et demande de résoudre manuellement."),
            ("À quoi sert .gitignore ?",
             "Liste les fichiers/dossiers à ne pas tracer. Ex : node_modules/, .env, *.pyc."),
            ("Différence git fetch et git pull ?",
             "fetch : télécharge sans fusionner. pull = fetch + merge. Préférer fetch puis merge explicite pour plus de contrôle."),
            ("Qu'est-ce que git cherry-pick ?",
             "Applique un commit précis sur la branche courante. Utile pour porter un bugfix sans merger tout."),
            ("Qu'est-ce qu'un tag Git ?",
             "Référence fixe vers un commit. Marque les releases (v1.0.0). git tag -a v1.0 -m 'message'."),
            ("Qu'est-ce que git bisect ?",
             "Recherche dichotomique du commit introduisant un bug. git bisect good/bad — Git trouve le coupable automatiquement."),
            ("Qu'est-ce qu'un submodule ?",
             "Dépôt Git imbriqué dans un autre. Lie un projet externe à une version précise."),
        ],
    },

    "docker": {
        "titre":   "Docker & containers — conteneurisation et déploiement",
        "domaine": "tech",
        "niveau":  "intermédiaire",
        "sources": [
            ("wiki",     "Docker_(logiciel)"),
            ("wiki",     "Conteneur_(virtualisation)"),
            ("wiki",     "Microservices"),
            ("coursera", "/learn/google-cloud-fundamentals-core-infrastructure"),
            ("edx",      "/learn/cybersecurity"),
        ],
        "chapitres": [
            "Images, containers et cycle de vie Docker",
            "Dockerfile : instructions, layers et optimisation",
            "Docker Compose, réseaux et volumes persistants",
            "Registry, sécurité et déploiement en production",
        ],
        "quiz": [
            ("Différence image et container ?",
             "Image : template immuable (la classe). Container : instance en cours d'exécution (l'objet)."),
            ("Différence VM et container ?",
             "VM : OS complet (Go de RAM). Container : partage le kernel hôte, léger (Mo), démarrage en secondes."),
            ("Qu'est-ce qu'un layer Docker ?",
             "Chaque instruction Dockerfile crée un layer mis en cache. Optimiser l'ordre réduit les temps de rebuild."),
            ("Différence CMD et ENTRYPOINT ?",
             "ENTRYPOINT : commande principale fixe. CMD : arguments par défaut overridables au runtime."),
            ("À quoi sert docker-compose.yml ?",
             "Orchestre plusieurs containers interdépendants en un fichier YAML. docker-compose up démarre tout."),
            ("Qu'est-ce qu'un volume Docker ?",
             "Stockage persistant qui survit à la suppression du container. Alternative : bind mount (dossier hôte)."),
            ("Qu'est-ce qu'un registry ?",
             "Serveur de stockage d'images. Docker Hub public. Privés : AWS ECR, GitHub Container Registry."),
            ("Différence COPY et ADD ?",
             "COPY : copie locale simple (recommandé). ADD : peut décompresser archives et télécharger URLs."),
            ("À quoi sert --no-cache ?",
             "Force Docker à ignorer le cache et rebuild chaque instruction from scratch."),
            ("Qu'est-ce qu'un HEALTHCHECK ?",
             "Vérifie que le container fonctionne. HEALTHCHECK CMD curl --fail http://localhost:8080 || exit 1"),
        ],
    },

    "react": {
        "titre":   "React.js — bibliothèque UI JavaScript",
        "domaine": "tech",
        "niveau":  "intermédiaire",
        "sources": [
            ("wiki",     "React_(bibliothèque_JavaScript)"),
            ("mdn",      "/fr/docs/Learn/Tools_and_testing/Client-side_JavaScript_frameworks/React_getting_started"),
            ("w3",       "/react/default.asp"),
            ("fcc",      "/learn/front-end-development-libraries/"),
            ("oc",       "/fr/courses/7697016-debutez-avec-react"),
            ("coursera", "/learn/react-basics"),
        ],
        "chapitres": [
            "Composants, JSX, props et rendu conditionnel",
            "State avec useState et effets avec useEffect",
            "Context API, useReducer et gestion d'état globale",
            "Performance, lazy loading et patterns avancés",
        ],
        "quiz": [
            ("Qu'est-ce que le Virtual DOM ?",
             "Représentation JS légère du DOM réel. React compare (diffing) ancien/nouveau et met à jour uniquement ce qui change."),
            ("Différence state et props ?",
             "Props : données du parent, lecture seule dans l'enfant. State : données internes, mutables, déclenche un re-render."),
            ("À quoi sert useEffect ?",
             "Gère les effets de bord : fetch, abonnements, timers. Remplace componentDidMount/Update/WillUnmount."),
            ("Qu'est-ce que le lifting state up ?",
             "Remonter le state au parent commun pour partager entre enfants. Alternative : Context API."),
            ("À quoi sert useMemo ?",
             "Mémorise un calcul coûteux. Ne recalcule que si les dépendances changent."),
            ("Différence useCallback et useMemo ?",
             "useCallback : mémorise une référence de fonction. useMemo : mémorise une valeur calculée."),
            ("Qu'est-ce qu'un HOC ?",
             "Higher Order Component : fonction qui prend un composant et retourne un composant enrichi."),
            ("À quoi sert useRef ?",
             "Référence mutable sans re-render. Accès direct au DOM, stockage de valeurs non-visuelles."),
            ("Qu'est-ce que React.lazy() ?",
             "Charge les composants à la demande. Code splitting avec <Suspense> réduit le bundle initial."),
            ("Qu'est-ce que la réconciliation ?",
             "Algorithme de diffing du Virtual DOM. La prop key aide React à identifier les éléments de listes."),
        ],
    },

    # ─────────────────────────────── IA / DATA ────────────────────────────────

    "machine_learning": {
        "titre":   "Machine learning — apprentissage automatique",
        "domaine": "ia_data",
        "niveau":  "intermédiaire à avancé",
        "sources": [
            ("wiki",     "Apprentissage_automatique"),
            ("wiki",     "Réseau_de_neurones_artificiels"),
            ("wiki",     "Validation_croisée_(statistiques)"),
            ("coursera", "/learn/machine-learning"),
            ("edx",      "/learn/machine-learning"),
            ("mit",      "/courses/6-036-introduction-to-machine-learning-fall-2020/"),
            ("khan",     "/computing/computer-science"),
        ],
        "chapitres": [
            "Types de ML, pipeline de données et preprocessing",
            "Algorithmes supervisés : régression et classification",
            "Algorithmes non supervisés et métriques d'évaluation",
            "Deep learning, transfer learning et déploiement ML",
        ],
        "quiz": [
            ("Différence ML supervisé et non supervisé ?",
             "Supervisé : données étiquetées, prédit une cible. Non supervisé : pas d'étiquettes, découvre des structures."),
            ("Qu'est-ce que l'overfitting ?",
             "Modèle trop adapté aux données d'entraînement, mauvaise généralisation. Solutions : régularisation, plus de données, dropout."),
            ("Différence classification et régression ?",
             "Classification : catégorie discrète (spam/non-spam). Régression : valeur continue (prix, température)."),
            ("Qu'est-ce que la validation croisée k-fold ?",
             "Divise en k sous-ensembles, entraîne k fois. Évaluation robuste, réduit biais et variance de l'estimation."),
            ("Qu'est-ce que la descente de gradient ?",
             "Calcule le gradient de la loss, ajuste les poids dans la direction opposée. learning_rate contrôle le pas."),
            ("Différence L1 et L2 ?",
             "L1 (Lasso) : met des poids à zéro (sélection de features). L2 (Ridge) : réduit tous les poids uniformément."),
            ("Qu'est-ce que le biais-variance tradeoff ?",
             "Biais élevé : underfitting. Variance élevée : overfitting. Objectif : trouver la complexité optimale."),
            ("Qu'est-ce que le feature engineering ?",
             "Création, transformation et sélection des variables d'entrée. Souvent plus impactant que le choix de l'algo."),
            ("Qu'est-ce que la matrice de confusion ?",
             "TP/FP/TN/FN. Dérive précision, rappel, F1-score. Indispensable sur des données déséquilibrées."),
            ("Qu'est-ce que le transfer learning ?",
             "Réutiliser un modèle pré-entraîné et l'adapter sur une nouvelle tâche avec moins de données."),
        ],
    },

    "deep_learning": {
        "titre":   "Deep learning — réseaux de neurones profonds",
        "domaine": "ia_data",
        "niveau":  "avancé",
        "sources": [
            ("wiki",     "Apprentissage_profond"),
            ("wiki",     "Réseau_de_neurones_convolutifs"),
            ("wiki",     "Transformeur_(apprentissage_automatique)"),
            ("coursera", "/learn/neural-networks-deep-learning"),
            ("edx",      "/learn/artificial-intelligence"),
            ("mit",      "/courses/6-036-introduction-to-machine-learning-fall-2020/"),
        ],
        "chapitres": [
            "Perceptron, rétropropagation et fonctions d'activation",
            "CNN pour la vision par ordinateur",
            "RNN, LSTM et traitement de séquences",
            "Transformers, LLMs et fine-tuning efficace",
        ],
        "quiz": [
            ("Qu'est-ce que la rétropropagation ?",
             "Calcule les gradients par la règle de chaîne de la sortie vers l'entrée. Ajuste tous les poids du réseau."),
            ("Qu'est-ce que le dropout ?",
             "Désactive aléatoirement p% de neurones à l'entraînement. Régularisation, évite l'overfitting. Désactivé à l'inférence."),
            ("Différence CNN et RNN ?",
             "CNN : convolutions sur grilles spatiales (images). RNN : séquences avec état caché récurrent."),
            ("Qu'est-ce que l'attention (Transformer) ?",
             "Pondère l'importance de chaque token par rapport aux autres. Capte les dépendances longue portée via Q, K, V."),
            ("Différence LSTM et GRU ?",
             "LSTM : 3 portes + état de cellule. GRU : 2 portes, plus léger. Performances similaires, GRU plus rapide."),
            ("Qu'est-ce que batch normalization ?",
             "Normalise les activations sur le mini-batch. Accélère l'entraînement, permet des learning rates plus élevés."),
            ("Qu'est-ce que le learning rate ?",
             "Taille du pas de mise à jour des poids. Trop élevé : diverge. Trop faible : lent. Schedulers adaptent dynamiquement."),
            ("Différence GPT et BERT ?",
             "GPT : décodeur auto-régressif, génère. BERT : encodeur bidirectionnel, comprend. Usages différents."),
            ("Qu'est-ce que la quantization ?",
             "Réduit la précision des poids (float32 → int8). Moins de mémoire GPU, inférence plus rapide."),
            ("Qu'est-ce que LoRA ?",
             "Low-Rank Adaptation : fine-tune des matrices de rang faible. Réduit les paramètres entraînables de ~99%."),
        ],
    },

    "data_science": {
        "titre":   "Data science — analyse et science des données",
        "domaine": "ia_data",
        "niveau":  "débutant à avancé",
        "sources": [
            ("wiki",     "Science_des_données"),
            ("wiki",     "Pandas_(logiciel)"),
            ("wiki",     "NumPy"),
            ("coursera", "/learn/data-analysis-with-python"),
            ("edx",      "/learn/data-science"),
            ("mit",      "/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/"),
            ("fcc",      "/learn/data-analysis-with-python/"),
        ],
        "chapitres": [
            "Pandas et manipulation de DataFrames",
            "NumPy, statistiques descriptives et visualisation",
            "Nettoyage de données et feature engineering",
            "Pipeline ML complet avec scikit-learn",
        ],
        "quiz": [
            ("À quoi sert Pandas ?",
             "Manipulation de données tabulaires. DataFrame = table 2D indexée. Lecture CSV/Excel/SQL, nettoyage, agrégation."),
            ("Différence loc et iloc ?",
             "loc : sélection par labels. iloc : sélection par positions entières. loc est inclusif des deux extrémités."),
            ("Qu'est-ce que la vectorisation NumPy ?",
             "Opérations sur tableaux entiers sans boucles Python. Exécutées en C. 10-100x plus rapide."),
            ("Comment gérer les NaN ?",
             "dropna() supprime. fillna() remplace. Imputation : moyenne, médiane, mode ou KNN."),
            ("Qu'est-ce que groupby Pandas ?",
             "Regroupe par valeur, applique sum/mean/count/agg. Équivalent du GROUP BY SQL."),
            ("Qu'est-ce que l'EDA ?",
             "Exploratory Data Analysis : distributions, corrélations, outliers. Oriente les choix de modélisation."),
            ("Qu'est-ce que la normalisation des données ?",
             "Min-Max [0,1] ou Z-score (μ=0, σ=1). Essentiel pour KNN, SVM, réseaux de neurones."),
            ("À quoi sert seaborn ?",
             "Visualisation statistique sur pandas. Heatmaps, pairplots, violinplots avec une API haut niveau."),
            ("Qu'est-ce qu'un Pipeline scikit-learn ?",
             "Enchaîne preprocessing + modèle. Évite le data leakage. Facilite cross-validation et déploiement."),
            ("Qu'est-ce que le data leakage ?",
             "Inclusion d'informations du futur ou du test dans l'entraînement. Résultats trompeusement élevés."),
        ],
    },

    # ─────────────────────────────── BUSINESS ────────────────────────────────

    "marketing_digital": {
        "titre":   "Marketing digital — stratégies et outils",
        "domaine": "business",
        "niveau":  "débutant à intermédiaire",
        "sources": [
            ("wiki",     "Marketing_numérique"),
            ("wiki",     "Référencement_naturel"),
            ("wiki",     "Email_marketing"),
            ("coursera", "/learn/digital-marketing"),
            ("edx",      "/learn/marketing"),
            ("oc",       "/fr/courses/6013446-debutez-avec-google-analytics-4"),
        ],
        "chapitres": [
            "Stratégie digitale, persona et funnel de conversion",
            "SEO on-page, off-page et technique",
            "Réseaux sociaux, publicité payante et email marketing",
            "Analytics, KPIs et growth hacking",
        ],
        "quiz": [
            ("Les 4P du marketing mix ?",
             "Product, Price, Place, Promotion. Cadre fondamental de toute stratégie marketing."),
            ("Différence SEO et SEA ?",
             "SEO : organique, gratuit, long terme (3-6 mois). SEA : publicité payante, résultats immédiats mais coût continu."),
            ("Qu'est-ce qu'un persona ?",
             "Portrait semi-fictif du client idéal basé sur des données réelles. Guide toutes les décisions marketing."),
            ("Qu'est-ce que le CTR ?",
             "Click-Through Rate = clics / impressions × 100. Mesure l'attractivité d'une annonce ou d'un résultat."),
            ("Différence reach et impressions ?",
             "Reach : personnes uniques. Impressions : affichages totaux (une personne peut être comptée plusieurs fois)."),
            ("Qu'est-ce que le ROAS ?",
             "Return On Ad Spend = revenus / budget pub. ROAS 4 = 4€ pour 1€ dépensé."),
            ("Qu'est-ce que l'inbound marketing ?",
             "Attirer avec du contenu utile (blog, SEO) plutôt que d'interrompre (outbound). Leads plus qualifiés."),
            ("Qu'est-ce que le funnel AARRR ?",
             "Acquisition, Activation, Rétention, Référral, Revenus. Framework Pirate Metrics pour la croissance."),
            ("Qu'est-ce que l'A/B testing ?",
             "Compare deux versions avec trafic aléatoire. Conclusion statistiquement significative après assez de visiteurs."),
            ("KPIs marketing essentiels ?",
             "CAC, LTV, taux de conversion, taux de rebond, positions SEO, engagement social, NPS."),
        ],
    },

    "gestion_projet": {
        "titre":   "Gestion de projet — méthodes agiles et classiques",
        "domaine": "business",
        "niveau":  "débutant à avancé",
        "sources": [
            ("wiki",     "Gestion_de_projet"),
            ("wiki",     "Méthode_agile"),
            ("wiki",     "Scrum_(méthode)"),
            ("coursera", "/learn/foundations-of-project-management"),
            ("edx",      "/learn/project-management"),
            ("oc",       "/fr/courses/4296701-gerez-un-projet-digital-avec-une-methodologie-agile"),
        ],
        "chapitres": [
            "Fondamentaux : cycle de vie et triangle des contraintes",
            "Méthodes agiles : Scrum, Kanban et Scrumban",
            "Planification, Gantt, risques et communication",
            "Leadership, parties prenantes et clôture de projet",
        ],
        "quiz": [
            ("Triangle des contraintes ?",
             "Scope, Time, Cost. Changer l'une impacte nécessairement les deux autres."),
            ("Différence Agile et Waterfall ?",
             "Waterfall : séquentiel, phases figées. Agile : itératif, livraisons fréquentes, feedback continu."),
            ("Qu'est-ce qu'un sprint Scrum ?",
             "Itération de 1-4 semaines : Planning, Daily, Review, Retrospective. Produit un incrément potentiellement livrable."),
            ("Les trois rôles Scrum ?",
             "Product Owner : valeur + backlog. Scrum Master : facilite. Development Team : auto-organisée, livre."),
            ("Différence User Story et tâche ?",
             "User Story : besoin fonctionnel (En tant que... je veux... afin de...). Tâche : action technique pour l'implémenter."),
            ("Qu'est-ce que la vélocité ?",
             "Story points livrés par sprint. Mesure la capacité de l'équipe. Permet de prévoir le backlog futur."),
            ("Qu'est-ce qu'une rétrospective ?",
             "Fin de sprint : What went well / didn't / to improve. Amélioration continue de l'équipe."),
            ("Différence Product Backlog et Sprint Backlog ?",
             "Product : liste priorisée complète (PO). Sprint : sous-ensemble sélectionné pour le sprint courant."),
            ("Qu'est-ce que le chemin critique ?",
             "Séquence de tâches la plus longue. Tout retard sur le chemin critique retarde le projet."),
            ("Qu'est-ce que la Definition of Done ?",
             "Critères qu'un incrément doit satisfaire pour être considéré terminé. Partagée par toute l'équipe."),
        ],
    },

    "finance": {
        "titre":   "Finance d'entreprise et marchés financiers",
        "domaine": "business",
        "niveau":  "intermédiaire",
        "sources": [
            ("wiki",     "Finance_d'entreprise"),
            ("wiki",     "Valeur_actuelle_nette"),
            ("wiki",     "Marché_financier"),
            ("coursera", "/learn/financial-markets"),
            ("edx",      "/learn/finance"),
            ("khan",     "/economics-finance-domain/core-finance"),
            ("mit",      "/courses/15-401-finance-theory-i-fall-2008/"),
        ],
        "chapitres": [
            "Analyse financière : bilan, SIG et ratios",
            "Valeur du temps, VAN, TRI et décisions d'investissement",
            "Marchés financiers : actions, obligations et dérivés",
            "Financement d'entreprise et gestion des risques",
        ],
        "quiz": [
            ("Qu'est-ce que la VAN ?",
             "Valeur Actuelle Nette : flux futurs actualisés moins l'investissement. VAN > 0 → projet crée de la valeur."),
            ("Qu'est-ce que le TRI ?",
             "Taux qui rend VAN = 0. Comparer au WACC : TRI > WACC → projet acceptable."),
            ("Différence actions et obligations ?",
             "Action : propriété, dividendes variables, risque élevé. Obligation : dette, coupon fixe, risque moindre."),
            ("Qu'est-ce que le WACC ?",
             "Coût moyen pondéré du capital. Taux d'actualisation de référence pour évaluer les projets."),
            ("Qu'est-ce que le P/E ratio ?",
             "Cours / bénéfice par action. Combien le marché paye pour 1€ de bénéfice. Élevé = croissance attendue."),
            ("Qu'est-ce que le bêta ?",
             "Sensibilité au marché. Bêta = 1 : suit le marché. > 1 : plus volatile. < 1 : défensif."),
            ("Qu'est-ce que le ROE ?",
             "Return on Equity = résultat net / capitaux propres. Rentabilité pour les actionnaires."),
            ("Différence risque systématique et spécifique ?",
             "Systématique : non-diversifiable (marché). Spécifique : propre à l'entreprise, éliminable par diversification."),
            ("Qu'est-ce que la frontière efficiente ?",
             "Portefeuilles offrant max rendement pour un risque donné (Markowitz). Diversification réduit le risque."),
            ("Qu'est-ce que la VaR ?",
             "Perte maximale avec une probabilité donnée. VaR 99% à 1j = 1M€ : 1% de chances de perdre plus de 1M€."),
        ],
    },

    # ─────────────────────────────── SCIENCES ────────────────────────────────

    "mathematiques": {
        "titre":   "Mathématiques — algèbre, analyse et probabilités",
        "domaine": "sciences",
        "niveau":  "débutant à avancé",
        "sources": [
            ("wiki",     "Mathématiques"),
            ("wiki",     "Algèbre_linéaire"),
            ("wiki",     "Probabilité"),
            ("khan",     "/math/algebra"),
            ("khan",     "/math/statistics-probability"),
            ("mit",      "/courses/18-06-linear-algebra-spring-2010/"),
            ("edx",      "/learn/math"),
        ],
        "chapitres": [
            "Algèbre linéaire : vecteurs, matrices et transformations",
            "Analyse : dérivées, intégrales et séries",
            "Probabilités et statistiques inférentielles",
            "Mathématiques discrètes et logique formelle",
        ],
        "quiz": [
            ("Qu'est-ce qu'une matrice transposée ?",
             "Échange lignes et colonnes. (m×n) → (n×m). (AB)^T = B^T A^T."),
            ("Différence dérivée et intégrale ?",
             "Dérivée : taux de variation (pente tangente). Intégrale : accumulation (aire sous la courbe)."),
            ("Qu'est-ce qu'un vecteur propre ?",
             "Vecteur v tel que Av = λv. Fondamental pour PCA, systèmes dynamiques, PageRank."),
            ("Qu'est-ce que la loi normale ?",
             "Distribution en cloche, caractérisée par μ et σ. Règle 68-95-99.7 : 68% dans ±1σ."),
            ("Qu'est-ce que le gradient ?",
             "Vecteur des dérivées partielles ∇f. Pointe vers la montée maximale. -∇f pour la descente."),
            ("Différence corrélation et causalité ?",
             "Corrélation : variables varient ensemble. Causalité : l'une provoque l'autre. La corrélation ne prouve pas."),
            ("Qu'est-ce que la p-value ?",
             "Probabilité d'observer ce résultat si H₀ est vraie. p < 0.05 → on rejette H₀."),
            ("Qu'est-ce que le produit scalaire ?",
             "a · b = |a||b|cos(θ). Mesure la similarité directionnelle. 0 = vecteurs orthogonaux."),
            ("Qu'est-ce que la SVD ?",
             "A = UΣV^T. Base du PCA, recommandation collaborative, compression d'images."),
            ("Qu'est-ce qu'un intervalle de confiance à 95% ?",
             "Sur de nombreuses répétitions, 95% de ces intervalles contiendraient le vrai paramètre."),
        ],
    },

    "psychologie": {
        "titre":   "Psychologie — comportement humain et cognition",
        "domaine": "sciences",
        "niveau":  "débutant à intermédiaire",
        "sources": [
            ("wiki",     "Psychologie"),
            ("wiki",     "Psychologie_cognitive"),
            ("wiki",     "Psychologie_sociale"),
            ("khan",     "/science/health-and-medicine"),
            ("edx",      "/learn/business-management"),
            ("coursera", "/learn/foundations-user-experience-design"),
        ],
        "chapitres": [
            "Fondements de la psychologie et grandes théories",
            "Cognition : perception, mémoire et apprentissage",
            "Psychologie sociale : influence et comportements de groupe",
            "Santé mentale, émotions et bien-être psychologique",
        ],
        "quiz": [
            ("Pyramide de Maslow ?",
             "Physiologiques → Sécurité → Appartenance → Estime → Accomplissement. Les besoins de base d'abord."),
            ("Qu'est-ce que la cognition ?",
             "Processus mentaux : perception, attention, mémoire, langage, raisonnement, prise de décision."),
            ("Qu'est-ce que le biais de confirmation ?",
             "Tendance à chercher les informations qui confirment nos croyances et ignorer les contradictoires."),
            ("Différence mémoire CT et LT ?",
             "CT (travail) : ~7 éléments, quelques secondes. LT : capacité quasi-illimitée, durée de vie entière."),
            ("Qu'est-ce que l'intelligence émotionnelle ?",
             "Percevoir, comprendre, gérer et utiliser les émotions. Modèle Goleman : 5 composantes."),
            ("Qu'est-ce que le conditionnement classique ?",
             "Pavlov : association stimulus neutre + inconditionnel → réponse conditionnée."),
            ("Qu'est-ce que la dissonance cognitive ?",
             "Malaise entre cognitions contradictoires. Pousse à modifier croyance ou comportement pour la cohérence."),
            ("Qu'est-ce que l'effet Dunning-Kruger ?",
             "Les moins compétents surestiment leurs capacités. Les experts tendent à sous-estimer les leurs."),
            ("Qu'est-ce que la résilience ?",
             "Capacité à s'adapter face à l'adversité. S'apprend et se développe, pas une caractéristique fixe."),
            ("Différence psychologie et psychiatrie ?",
             "Psychologie : science du comportement, non médicamenteuse. Psychiatrie : médecine, peut prescrire."),
        ],
    },

    # ─────────────────────────────── LANGUES ─────────────────────────────────

    "anglais_professionnel": {
        "titre":   "Anglais professionnel — business English",
        "domaine": "langues",
        "niveau":  "B1 à C1",
        "sources": [
            ("wiki",     "Anglais_des_affaires"),
            ("wiki",     "Test_of_English_for_International_Communication"),
            ("coursera", "/learn/learn-english-for-career-development"),
            ("edx",      "/learn/english"),
            ("khan",     "/humanities/grammar"),
        ],
        "chapitres": [
            "Grammaire essentielle et vocabulaire business",
            "Emails, rapports et communication écrite formelle",
            "Réunions, présentations et négociation orale",
            "Préparation TOEIC, IELTS et certifications",
        ],
        "quiz": [
            ("Différence Present Perfect et Simple Past ?",
             "Simple Past : moment précis du passé. Present Perfect : lien avec le présent, résultat actuel."),
            ("Comment commencer un email formel ?",
             "Nom connu : Dear Mr/Ms Smith. Inconnu : Dear Sir/Madam. Informel : Hi John. Éviter 'To Whom It May Concern'."),
            ("Comment exprimer un désaccord poliment ?",
             "'I see your point, however...' / 'That's interesting, but...' / 'With all due respect...'"),
            ("Différence 'advise' et 'advice' ?",
             "Advise : verbe. Advice : nom indénombrable (pas de pluriel). 'I advise you to follow this advice.'"),
            ("Abréviations business essentielles ?",
             "ASAP, FYI, EOD, OOO, TBD, CC, BCC, ETA, ROI, KPI. Incontournables dans les échanges internationaux."),
            ("Comment structurer une présentation ?",
             "'Tell them what → tell them → tell them what you told them.' Opening, body (3 points), closing."),
            ("Quand utiliser la voix passive ?",
             "Agent inconnu ou non important. 'The report was submitted.' Atténue aussi les critiques directes."),
            ("Score TOEIC requis en entreprise ?",
             "785-900 : C1, requis en multinationale. 945-990 : C2. Seuil courant : 750-800."),
            ("Exprimer une probabilité ?",
             "Certain : will. Probable : should/ought to. Possible : may/might. Improbable : unlikely to."),
            ("Différence 'fewer' et 'less' ?",
             "fewer : dénombrables (fewer people). less : indénombrables (less money, less time)."),
        ],
    },

    # ─────────────────────────────── DESIGN ──────────────────────────────────

    "ux_ui_design": {
        "titre":   "UX/UI design — conception d'interfaces centrée utilisateur",
        "domaine": "design",
        "niveau":  "débutant à intermédiaire",
        "sources": [
            ("wiki",     "Expérience_utilisateur"),
            ("wiki",     "Interface_utilisateur"),
            ("wiki",     "Design_thinking"),
            ("coursera", "/learn/foundations-user-experience-design"),
            ("edx",      "/learn/ux-design"),
            ("oc",       "/fr/courses/5249881-devenez-product-designer"),
        ],
        "chapitres": [
            "Fondamentaux UX : recherche, personas et parcours",
            "Principes UI : couleurs, typographie et composition",
            "Prototypage avec Figma et design system",
            "Tests utilisateurs, accessibilité et handoff développeur",
        ],
        "quiz": [
            ("Différence UX et UI ?",
             "UX : expérience globale, fonctionnalité, recherche. UI : aspect visuel, composants, couleurs. UX d'abord."),
            ("Qu'est-ce que le Design Thinking ?",
             "Empathize → Define → Ideate → Prototype → Test. Méthode itérative centrée sur l'utilisateur."),
            ("Qu'est-ce qu'un wireframe ?",
             "Maquette basse fidélité. Structure contenu et navigation sans design visuel. Rapide à créer."),
            ("Qu'est-ce que la règle des 8px ?",
             "Espacements en multiples de 8px. Cohérence visuelle et facilitation du handoff développeur."),
            ("Qu'est-ce que la loi de Fitts ?",
             "Le temps pour atteindre une cible dépend de sa distance et taille. Boutons importants = grands."),
            ("Qu'est-ce qu'un design system ?",
             "Bibliothèque de composants réutilisables avec règles documentées. Cohérence et vitesse de production."),
            ("Différence prototype lo-fi et hi-fi ?",
             "Lo-fi : teste structure et flux. Hi-fi : ressemble au produit final, teste visuels et interactions."),
            ("Qu'est-ce que le WCAG ?",
             "Web Content Accessibility Guidelines. Niveau AA recommandé. Couvre perception, utilisation, compréhension."),
            ("Ratio de contraste minimum WCAG AA ?",
             "4.5:1 pour texte normal. 3:1 pour texte large et composants d'interface."),
            ("Qu'est-ce que l'affordance ?",
             "Propriété qui suggère comment utiliser un objet. Bouton en relief → cliquable. Design intuitif."),
        ],
    },

}


# ══════════════════════════════════════════════════════════════════════════════
# COUCHE CACHE
# ══════════════════════════════════════════════════════════════════════════════

def cache_path(url: str) -> Path:
    return DIR_CACHE / (hashlib.md5(url.encode()).hexdigest() + ".txt")

def cache_read(url: str) -> str | None:
    p = cache_path(url)
    if p.exists() and (time.time() - p.stat().st_mtime) < CACHE_TTL:
        return p.read_text(encoding="utf-8")
    return None

def cache_write(url: str, content: str) -> None:
    cache_path(url).write_text(content, encoding="utf-8")


# ══════════════════════════════════════════════════════════════════════════════
# COUCHE RÉSEAU
# ══════════════════════════════════════════════════════════════════════════════

def fetch_html(url: str) -> str | None:
    """Télécharge HTML avec cache, délai poli et retry x3."""
    hit = cache_read(url)
    if hit:
        return hit

    time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))

    for attempt in range(3):
        try:
            r = SESSION.get(url, timeout=15, allow_redirects=True)
            if r.status_code == 200:
                cache_write(url, r.text)
                return r.text
            if r.status_code == 429:
                wait = 30 * (attempt + 1)
                print(f"      ⏳ Rate-limit — attente {wait}s")
                time.sleep(wait)
                continue
            print(f"      ⚠️  HTTP {r.status_code} — {url[:60]}")
            return None
        except requests.exceptions.Timeout:
            print(f"      ⌛ Timeout ({attempt+1}/3) — {url[:60]}")
            time.sleep(5 * (attempt + 1))
        except requests.exceptions.RequestException as e:
            print(f"      ❌ Réseau : {type(e).__name__} — {url[:60]}")
            return None

    return None


def fetch_json(url: str, params: dict = None) -> dict:
    """Interroge une API JSON avec cache. Retourne {} en cas d'erreur."""
    full = url + (("?" + "&".join(f"{k}={v}" for k, v in params.items())) if params else "")
    hit  = cache_read(full)
    if hit:
        try:
            return json.loads(hit)
        except json.JSONDecodeError:
            pass

    time.sleep(random.uniform(0.5, 1.5))
    try:
        r = SESSION.get(url, params=params, timeout=12)
        if r.status_code == 200:
            cache_write(full, r.text)
            return r.json()
    except Exception as e:
        print(f"      ❌ API JSON : {e}")
    return {}


# ══════════════════════════════════════════════════════════════════════════════
# UTILITAIRES HTML
# ══════════════════════════════════════════════════════════════════════════════

def clean(text: str) -> str:
    """Normalise les espaces et supprime les caractères parasites."""
    return re.sub(r"\s+", " ", text.replace("\u00a0", " ").replace("\u200b", "")).strip()

def get_text(el) -> str:
    """Extrait le texte nettoyé d'un élément BeautifulSoup."""
    return clean(el.get_text(separator=" ")) if el else ""

def make_section(titre: str, contenu: str, source: str) -> dict:
    """Construit un dict section normalisé avec points_clés extraits."""
    phrases = [p.strip() for p in contenu.split(". ") if len(p.strip()) > 20]
    return {
        "titre":       titre,
        "contenu":     contenu[:1500],
        "points_cles": [p[:140] + "." for p in phrases[:4]],
        "source":      source,
    }


# ══════════════════════════════════════════════════════════════════════════════
# SCRAPER  1 — WIKIPEDIA FR  (API officielle)
# ══════════════════════════════════════════════════════════════════════════════

def scrape_wikipedia(terme: str) -> dict | None:
    print(f"      📖 Wikipedia : {terme}")

    # Résumé
    summary = fetch_json(f"https://fr.wikipedia.org/api/rest_v1/page/summary/{quote(terme)}")
    if not summary.get("extract"):
        return None

    titre   = summary.get("title", terme)
    extrait = summary.get("extract", "")
    url_pg  = summary.get("content_urls", {}).get("desktop", {}).get("page", "")

    # Texte complet via Query API
    query = fetch_json(
        "https://fr.wikipedia.org/w/api.php",
        params={"action": "query", "titles": terme, "prop": "extracts",
                "explaintext": "true", "exsectionformat": "plain", "format": "json"},
    )

    SKIP = {"Notes","Références","Voir aussi","Liens externes","Bibliographie","Annexes"}
    sections = []
    for page in query.get("query", {}).get("pages", {}).values():
        full = page.get("extract", "")
        for bloc in [b.strip() for b in re.split(r"\n{2,}", full) if len(b.strip()) > 80][:10]:
            lignes = bloc.split("\n")
            if len(lignes) >= 2 and len(lignes[0]) < 80:
                titre_s, contenu_s = lignes[0].strip(), " ".join(lignes[1:]).strip()
            else:
                titre_s, contenu_s = "Contenu", bloc
            contenu_s = re.sub(r"\s+", " ", contenu_s)
            if len(contenu_s) > 80 and titre_s not in SKIP:
                sections.append(make_section(titre_s, contenu_s, f"Wikipedia FR — {titre}"))

    if not sections:
        for i, p in enumerate([x.strip() for x in extrait.split("\n\n") if len(x.strip()) > 60][:4]):
            sections.append(make_section(f"Présentation {i+1}", p, f"Wikipedia FR — {titre}"))

    return {"source_nom": "Wikipedia FR", "source_url": url_pg,
            "titre": titre, "intro": extrait[:700], "sections": sections[:8]}


# ══════════════════════════════════════════════════════════════════════════════
# SCRAPER  2 — MDN WEB DOCS
# ══════════════════════════════════════════════════════════════════════════════

def scrape_mdn(chemin: str) -> dict | None:
    url  = f"https://developer.mozilla.org{chemin}"
    print(f"      📘 MDN : {chemin[:60]}")

    html = fetch_html(url)
    if not html:
        return None

    soup    = BeautifulSoup(html, "lxml")
    titre   = get_text(soup.find("h1")) or chemin.split("/")[-1]
    article = soup.find("article") or soup.find("main")
    if not article:
        return None

    sections = []
    cur_h, cur_t = "Introduction", []

    for el in article.find_all(["h2", "h3", "p", "ul", "ol"]):
        if el.name in ("h2", "h3"):
            if cur_t:
                sections.append(make_section(cur_h, " ".join(cur_t), "MDN Web Docs"))
            cur_h, cur_t = get_text(el), []
        elif el.name == "p":
            t = get_text(el)
            if len(t) > 30:
                cur_t.append(t)
        elif el.name in ("ul", "ol"):
            items = [get_text(li) for li in el.find_all("li") if get_text(li)]
            if items:
                cur_t.append("• " + " • ".join(items[:5]))

    if cur_t:
        sections.append(make_section(cur_h, " ".join(cur_t), "MDN Web Docs"))

    intro = get_text(article.find("p"))[:700]
    return {"source_nom": "MDN Web Docs", "source_url": url,
            "titre": titre, "intro": intro, "sections": sections[:6]}


# ══════════════════════════════════════════════════════════════════════════════
# SCRAPER  3 — W3SCHOOLS
# ══════════════════════════════════════════════════════════════════════════════

def scrape_w3schools(chemin: str) -> dict | None:
    url  = f"https://www.w3schools.com{chemin}"
    print(f"      🌐 W3Schools : {chemin[:60]}")

    html = fetch_html(url)
    if not html:
        return None

    soup  = BeautifulSoup(html, "lxml")
    titre = get_text(soup.find("h1")) or "W3Schools"
    main  = soup.find("div", id="main") or soup.find("main")
    if not main:
        return None

    sections = []
    cur_h, cur_t, codes = "Introduction", [], []

    for el in main.find_all(["h2", "h3", "p", "pre"]):
        if el.name in ("h2", "h3"):
            if cur_t:
                sections.append(make_section(cur_h, " ".join(cur_t), "W3Schools"))
            cur_h, cur_t = get_text(el), []
        elif el.name == "p":
            t = get_text(el)
            if len(t) > 25 and "advertisement" not in t.lower():
                cur_t.append(t)
        elif el.name == "pre" and len(codes) < 4:
            codes.append(el.get_text(strip=True)[:500])

    if cur_t:
        sections.append(make_section(cur_h, " ".join(cur_t), "W3Schools"))

    intro = get_text(main.find("p"))[:600]
    return {"source_nom": "W3Schools", "source_url": url,
            "titre": titre, "intro": intro,
            "sections": sections[:6], "exemples_code": codes}


# ══════════════════════════════════════════════════════════════════════════════
# SCRAPER  4 — MIT OPENCOURSEWARE
# ══════════════════════════════════════════════════════════════════════════════

def scrape_mit(chemin: str) -> dict | None:
    url  = f"https://ocw.mit.edu{chemin}"
    print(f"      🎓 MIT OCW : {chemin[:60]}")

    html = fetch_html(url)
    if not html:
        return None

    soup  = BeautifulSoup(html, "lxml")
    h1    = soup.find("h1")
    titre = get_text(h1) if h1 else chemin.split("/")[-2].replace("-", " ").title()

    # Description meta
    meta  = soup.find("meta", attrs={"name": "description"}) or \
            soup.find("meta", property="og:description")
    intro = meta.get("content", "")[:700] if meta else ""

    # Sections depuis le contenu principal
    main = soup.find("main") or soup.find("article") or soup
    sections = []
    cur_h, cur_t = "Description", []

    for el in main.find_all(["h2", "h3", "p", "li"])[:60]:
        if el.name in ("h2", "h3"):
            if cur_t:
                sections.append(make_section(cur_h, " ".join(cur_t), "MIT OCW"))
            cur_h, cur_t = get_text(el), []
        elif el.name in ("p", "li"):
            t = get_text(el)
            if len(t) > 30:
                cur_t.append(t)

    if cur_t:
        sections.append(make_section(cur_h, " ".join(cur_t), "MIT OCW"))

    if not intro and sections:
        intro = sections[0]["contenu"][:700]

    return {"source_nom": "MIT OpenCourseWare", "source_url": url,
            "titre": titre, "intro": intro, "sections": sections[:6]}


# ══════════════════════════════════════════════════════════════════════════════
# SCRAPER  5 — KHAN ACADEMY
# ══════════════════════════════════════════════════════════════════════════════

def scrape_khan(chemin: str) -> dict | None:
    # Essayer d'abord FR, sinon EN
    for base in ("https://fr.khanacademy.org", "https://www.khanacademy.org"):
        url  = base + chemin
        html = fetch_html(url)
        if html:
            break
    else:
        print(f"      ⚠️  Khan Academy inaccessible : {chemin}")
        return None

    print(f"      🦁 Khan Academy : {chemin[:60]}")
    soup  = BeautifulSoup(html, "lxml")
    h1    = soup.find("h1") or soup.find("h2")
    titre = get_text(h1) if h1 else chemin.split("/")[-1].replace("-", " ").title()

    meta  = soup.find("meta", attrs={"name": "description"}) or \
            soup.find("meta", property="og:description")
    intro = meta.get("content", "")[:700] if meta else ""

    sections = []
    cur_h, cur_t = "Introduction", []

    for el in soup.find_all(["h2", "h3", "p", "li"])[:50]:
        if el.name in ("h2", "h3"):
            if cur_t:
                sections.append(make_section(cur_h, " ".join(cur_t), "Khan Academy"))
            cur_h, cur_t = get_text(el), []
        elif el.name in ("p", "li"):
            t = get_text(el)
            if len(t) > 25:
                cur_t.append(t)

    if cur_t:
        sections.append(make_section(cur_h, " ".join(cur_t), "Khan Academy"))

    return {"source_nom": "Khan Academy", "source_url": url,
            "titre": titre, "intro": intro, "sections": sections[:6]}


# ══════════════════════════════════════════════════════════════════════════════
# SCRAPER  6 — OPENCLASSROOMS
# ══════════════════════════════════════════════════════════════════════════════

def scrape_openclassrooms(chemin: str) -> dict | None:
    url  = f"https://openclassrooms.com{chemin}"
    print(f"      🎓 OpenClassrooms : {chemin[:60]}")

    html = fetch_html(url)
    if not html:
        return None

    soup = BeautifulSoup(html, "lxml")

    h1    = soup.find("h1")
    titre = get_text(h1)
    if not titre:
        m = soup.find("meta", property="og:title")
        titre = m.get("content", "") if m else ""
    if not titre:
        return None

    meta  = soup.find("meta", attrs={"name": "description"}) or \
            soup.find("meta", property="og:description")
    intro = meta.get("content", "")[:700] if meta else ""

    sections = []

    # Objectifs / compétences
    objectifs = [get_text(el) for el in soup.find_all(
        ["li", "p"], class_=re.compile(r"skill|objective|learn|goal|competence", re.I)
    ) if 15 < len(get_text(el)) < 200]
    if objectifs:
        sections.append(make_section("Compétences visées", " | ".join(objectifs[:6]), "OpenClassrooms"))

    # Plan du cours
    plan = [get_text(el) for el in soup.find_all(
        ["h2", "h3", "li"], class_=re.compile(r"chapter|module|part|curriculum|syllabus", re.I)
    ) if 8 < len(get_text(el)) < 150]
    if plan:
        sections.append(make_section("Plan du cours", " | ".join(plan[:8]), "OpenClassrooms"))

    # Paragraphes descriptifs
    main = soup.find("main") or soup.find("article") or soup
    textes = [get_text(p) for p in main.find_all("p")[:12] if len(get_text(p)) > 50]
    if textes:
        sections.append(make_section("Description détaillée", " ".join(textes[:4])[:1200], "OpenClassrooms"))

    return {"source_nom": "OpenClassrooms", "source_url": url,
            "titre": titre, "intro": intro, "sections": sections}


# ══════════════════════════════════════════════════════════════════════════════
# SCRAPER  7 — COURSERA  (pages publiques)
# ══════════════════════════════════════════════════════════════════════════════

def scrape_coursera(chemin: str) -> dict | None:
    url  = f"https://www.coursera.org{chemin}"
    print(f"      📗 Coursera : {chemin[:60]}")

    html = fetch_html(url)
    if not html:
        return None

    soup = BeautifulSoup(html, "lxml")

    h1    = soup.find("h1")
    titre = get_text(h1)
    if not titre:
        m = soup.find("meta", property="og:title")
        titre = m.get("content", "") if m else ""
    if not titre:
        return None

    meta  = soup.find("meta", attrs={"name": "description"}) or \
            soup.find("meta", property="og:description")
    intro = meta.get("content", "")[:700] if meta else ""

    # Données structurées JSON-LD
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
            if isinstance(data, list):
                data = data[0]
            if data.get("@type") == "Course" and data.get("description"):
                intro = intro or data["description"][:700]
        except Exception:
            pass

    sections = []

    # Modules / syllabus
    modules = []
    for el in soup.find_all(["div", "section"], class_=re.compile(r"syllabus|week|module|curriculum", re.I)):
        title_el = el.find(["h2", "h3", "h4", "strong"])
        if title_el:
            t = get_text(title_el)
            parts = [get_text(c) for c in el.find_all(["p", "li"]) if len(get_text(c)) > 20]
            if 5 < len(t) < 150:
                modules.append({"titre": t, "contenu": " ".join(parts[:4])[:800]})

    if not modules:
        for el in soup.find_all(["h2", "h3"])[:10]:
            t = get_text(el)
            if 5 < len(t) < 150 and not re.match(r"(Login|Sign|Subscribe|Cookie)", t, re.I):
                nxt = el.find_next_sibling("p")
                modules.append({"titre": t, "contenu": get_text(nxt)[:600]})

    for m in modules[:6]:
        sections.append(make_section(m["titre"], m["contenu"] or m["titre"], "Coursera"))

    # Compétences
    skills = [get_text(el) for el in soup.find_all(
        ["span", "div", "li"], class_=re.compile(r"skill|competence|outcome", re.I)
    ) if 5 < len(get_text(el)) < 100]
    if skills:
        sections.append(make_section("Compétences acquises", " | ".join(skills[:8]), "Coursera"))

    return {"source_nom": "Coursera", "source_url": url,
            "titre": titre, "intro": intro, "sections": sections[:7]}


# ══════════════════════════════════════════════════════════════════════════════
# SCRAPER  8 — EDX  (pages publiques)
# ══════════════════════════════════════════════════════════════════════════════

def scrape_edx(chemin: str) -> dict | None:
    url  = f"https://www.edx.org{chemin}"
    print(f"      📙 edX : {chemin[:60]}")

    html = fetch_html(url)
    if not html:
        return None

    soup = BeautifulSoup(html, "lxml")

    h1    = soup.find("h1")
    titre = get_text(h1)
    if not titre:
        m = soup.find("meta", property="og:title")
        titre = m.get("content", "") if m else chemin.split("/")[-1].replace("-", " ").title()

    meta  = soup.find("meta", attrs={"name": "description"}) or \
            soup.find("meta", property="og:description")
    intro = meta.get("content", "")[:700] if meta else ""

    sections = []

    # Cours disponibles dans la catégorie
    cours = []
    for el in soup.find_all(["div", "article"], class_=re.compile(r"course|card|product", re.I)):
        title_el = el.find(["h2", "h3", "h4"])
        if title_el:
            t = get_text(title_el)
            desc_el = el.find("p")
            d = get_text(desc_el)[:300] if desc_el else ""
            org_el  = el.find(["span", "div"], class_=re.compile(r"org|school|university", re.I))
            org     = get_text(org_el)[:60] if org_el else ""
            if 5 < len(t) < 150:
                cours.append(f"{t} ({org})" if org else t)

    if not cours:
        cours = [get_text(el) for el in soup.find_all("h3")[:10] if 5 < len(get_text(el)) < 150]

    if cours:
        sections.append(make_section("Cours disponibles", " | ".join(cours[:10]), "edX"))

    # Paragraphes descriptifs
    main = soup.find("main") or soup
    textes = [get_text(p) for p in main.find_all("p")[:10] if len(get_text(p)) > 50]
    if textes:
        sections.append(make_section("Description", " ".join(textes[:3])[:1200], "edX"))

    return {"source_nom": "edX", "source_url": url,
            "titre": titre, "intro": intro, "sections": sections[:5]}


# ══════════════════════════════════════════════════════════════════════════════
# SCRAPER  9 — FREECODECAMP  (open source CC BY 4.0)
# ══════════════════════════════════════════════════════════════════════════════

def scrape_freecodecamp(chemin: str) -> dict | None:
    url  = f"https://www.freecodecamp.org{chemin}"
    print(f"      💚 freeCodeCamp : {chemin[:60]}")

    html = fetch_html(url)
    if not html:
        return None

    soup    = BeautifulSoup(html, "lxml")
    h1      = soup.find("h1")
    titre   = get_text(h1) if h1 else "freeCodeCamp"
    meta    = soup.find("meta", attrs={"name": "description"}) or \
              soup.find("meta", property="og:description")
    intro   = meta.get("content", "")[:700] if meta else ""
    article = soup.find("article") or soup.find("main")
    if not article:
        return None

    sections = []
    cur_h, cur_t = "Introduction", []

    for el in article.find_all(["h2", "h3", "p", "ul"])[:80]:
        if el.name in ("h2", "h3"):
            if cur_t:
                sections.append(make_section(cur_h, " ".join(cur_t), "freeCodeCamp"))
            cur_h, cur_t = get_text(el), []
        elif el.name == "p":
            t = get_text(el)
            if len(t) > 40:
                cur_t.append(t)
        elif el.name == "ul":
            items = [get_text(li) for li in el.find_all("li") if get_text(li)]
            if items:
                cur_t.append("• " + " • ".join(items[:5]))

    if cur_t:
        sections.append(make_section(cur_h, " ".join(cur_t), "freeCodeCamp"))

    return {"source_nom": "freeCodeCamp", "source_url": url,
            "titre": titre, "intro": intro, "sections": sections[:6]}


# ── Dispatch ──────────────────────────────────────────────────────────────────

SCRAPERS: dict = {
    "wiki":     scrape_wikipedia,
    "mdn":      scrape_mdn,
    "w3":       scrape_w3schools,
    "mit":      scrape_mit,
    "khan":     scrape_khan,
    "oc":       scrape_openclassrooms,
    "coursera": scrape_coursera,
    "edx":      scrape_edx,
    "fcc":      scrape_freecodecamp,
}

def scrape_source(stype: str, param: str) -> dict | None:
    fn = SCRAPERS.get(stype)
    if fn is None:
        print(f"      ❓ Type inconnu : {stype}")
        return None
    return fn(param)


# ══════════════════════════════════════════════════════════════════════════════
# ASSEMBLAGE — FORMATION COMPLÈTE
# ══════════════════════════════════════════════════════════════════════════════

def build_exercice(titre_ch: str, num: int, sujet: str) -> dict:
    """Génère un exercice structuré par chapitre."""
    niveaux = ["Débutant", "Débutant", "Intermédiaire", "Avancé"]
    durees  = ["30 min",   "45 min",   "60 min",        "90 min"]
    i = min(num - 1, 3)
    return {
        "titre":      f"Exercice pratique — {titre_ch}",
        "difficulte": niveaux[i],
        "duree":      durees[i],
        "enonce": (
            f"Mettez en pratique les concepts de '{titre_ch}' dans le cadre "
            f"de votre apprentissage de {sujet}.\n\n"
            "1. Relisez attentivement les sections de ce chapitre\n"
            "2. Réalisez un mini-projet ou exercice concret sur ce thème\n"
            "3. Documentez votre démarche et vos résultats\n"
            "4. Comparez avec les ressources officielles citées"
        ),
        "criteres": [
            f"Maîtrise des concepts clés de '{titre_ch}'",
            "Application correcte dans un contexte pratique",
            "Production sans erreurs majeures",
            "Capacité à expliquer les choix effectués",
        ],
    }


def build_plan_semaine(sujet: str, chapitres: list[str]) -> list[dict]:
    """Génère un plan d'étude de 7 jours."""
    labels = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
    plan   = []
    for j in range(7):
        if j < 4:
            plan.append({
                "jour":    j + 1, "label": labels[j],
                "theme":   chapitres[j],
                "objectif": f"Maîtriser le chapitre {j+1} : {chapitres[j]}",
                "activites": ["Lecture active (prise de notes)", "Exercice pratique", "Quiz d'auto-évaluation"],
                "duree":   "2-3h",
            })
        elif j == 4:
            plan.append({
                "jour": 5, "label": labels[4],
                "theme": "Révision et exercices consolidés",
                "objectif": "Revoir les points difficiles et compléter les exercices",
                "activites": ["Révision ciblée", "Exercices supplémentaires", "Fiche résumé personnelle"],
                "duree": "2-3h",
            })
        elif j == 5:
            plan.append({
                "jour": 6, "label": labels[5],
                "theme": "Projet intégratif",
                "objectif": f"Réaliser un mini-projet complet sur {sujet}",
                "activites": ["Définition du scope", "Implémentation", "Documentation"],
                "duree": "3-4h",
            })
        else:
            plan.append({
                "jour": 7, "label": labels[6],
                "theme": "Évaluation finale et approfondissement",
                "objectif": "Valider les acquis et planifier la suite",
                "activites": ["Quiz final", "Correction et analyse", "Ressources pour aller plus loin"],
                "duree": "2-3h",
            })
    return plan


def assemble_formation(cle: str, config: dict) -> dict | None:
    """Scrape toutes les sources et assemble la formation complète."""
    print(f"\n  {'─' * 60}")
    print(f"  📚 {config['titre']}")
    print(f"  {'─' * 60}")

    # 1. Scraping
    sources_data: list[dict] = []
    urls_used:    list[str]  = []

    for stype, param in config["sources"]:
        result = scrape_source(stype, param)
        if result:
            sources_data.append(result)
            urls_used.append(result["source_url"])
            print(f"      ✅ {result['source_nom']:<22} : {result['titre'][:45]}")
        else:
            print(f"      ⚠️  Échec : {stype}:{param[:40]}")

    if not sources_data:
        print(f"  ❌ Aucune source disponible pour '{cle}'")
        return None

    # 2. Description générale (première intro non vide)
    intros = [d["intro"] for d in sources_data if d.get("intro")]
    description = intros[0][:600] if intros else f"Formation complète sur {config['titre']}."

    # 3. Pool de toutes les sections + codes
    all_sections: list[dict] = []
    all_codes:    list[str]  = []
    for d in sources_data:
        all_sections.extend(d.get("sections", []))
        all_codes.extend(d.get("exemples_code", []))

    # 4. Chapitres (4 chapitres, 2-3 sections chacun)
    chapitres = []
    for num, titre_ch in enumerate(config["chapitres"], 1):
        src = sources_data[min(num - 1, len(sources_data) - 1)]

        # Sélectionner des sections pertinentes pour ce chapitre
        start    = (num - 1) * 2
        secs_ch  = all_sections[start: start + 3]
        if not secs_ch:
            secs_ch = src.get("sections", [])[:2]

        # Injecter un exemple de code si disponible
        sections_out = []
        for sec in secs_ch[:3]:
            if len(sec.get("contenu", "")) < 40:
                continue
            s = dict(sec)
            if all_codes and num <= len(all_codes):
                s["exemple"] = all_codes[num - 1]
            else:
                s.setdefault("exemple", "")
            sections_out.append(s)

        chapitres.append({
            "numero":    num,
            "titre":     titre_ch,
            "introduction": src.get("intro", "")[:500] or f"Introduction à {titre_ch}.",
            "sections":  sections_out,
            "exercice":  build_exercice(titre_ch, num, config["titre"]),
            "objectifs": [
                f"Comprendre et maîtriser {titre_ch.lower()}",
                "Appliquer les concepts dans des cas pratiques réels",
                "Identifier et éviter les erreurs fréquentes",
            ],
            "erreurs_frequentes": [
                "Sauter les fondamentaux pour aller directement aux cas avancés",
                "Lire sans pratiquer — la pratique est indispensable",
                "Ne pas consulter la documentation officielle en parallèle",
            ],
            "resume": src.get("intro", "")[:300] or
                      f"Ce chapitre couvre {titre_ch.lower()} avec des exemples et exercices guidés.",
            "source_principale": src["source_url"],
        })

    # 5. Formation finale
    formation = {
        "meta": {
            "version":       "6.0",
            "generateur":    "SkillFlow Dataset Generator v6",
            "date_creation": datetime.now().isoformat(),
            "cle":           cle,
            "nb_sources":    len(sources_data),
            "nb_chapitres":  len(chapitres),
            "nb_sections":   sum(len(c["sections"]) for c in chapitres),
            "nb_quiz":       len(config.get("quiz", [])),
            "sources_noms":  [d["source_nom"] for d in sources_data],
        },
        "sujet":        config["titre"],
        "domaine":      config["domaine"],
        "niveau":       config["niveau"],
        "description":  description,
        "urls_sources": urls_used,
        "chapitres":    chapitres,
        "quiz":         [{"question": q, "reponse": r} for q, r in config.get("quiz", [])],
        "plan_7_jours": build_plan_semaine(config["titre"], config["chapitres"]),
        "ressources":   [{"nom": d["titre"], "url": d["source_url"], "source": d["source_nom"]}
                         for d in sources_data],
    }

    return formation


# ══════════════════════════════════════════════════════════════════════════════
# EXPORT JSONL  —  paires fine-tuning (~40 paires / formation)
# ══════════════════════════════════════════════════════════════════════════════

def to_finetune_pairs(formation: dict) -> list[dict]:
    """Convertit une formation en paires Alpaca-format pour fine-tuning LLM."""
    pairs = []
    sujet = formation["sujet"]

    def add(instruction: str, output: str, inp: str = "") -> None:
        if output and output.strip():
            pairs.append({"instruction": instruction, "input": inp, "output": output.strip()})

    # Description générale
    add(f"Présente la formation '{sujet}' en quelques phrases.",
        formation["description"])

    # Quiz — 10 paires
    for item in formation.get("quiz", []):
        add(item["question"],
            item["reponse"],
            f"Contexte : formation sur {sujet}")

    # Plan d'étude
    plan_txt = "\n".join(
        f"Jour {j['jour']} ({j['label']}) : {j['theme']} — {j['objectif']}"
        for j in formation.get("plan_7_jours", [])
    )
    add(f"Propose un plan d'étude sur 7 jours pour apprendre {sujet}.", plan_txt)

    # Ressources
    res_txt = "\n".join(f"- {r['nom']} ({r['source']}) : {r['url']}"
                        for r in formation.get("ressources", []))
    add(f"Quelles sont les meilleures ressources pour apprendre {sujet} ?", res_txt)

    # Par chapitre
    for ch in formation.get("chapitres", []):
        # Introduction du chapitre
        add(f"Explique le chapitre '{ch['titre']}' de la formation {sujet}.",
            ch["introduction"])

        # Objectifs
        add(f"Quels sont les objectifs du chapitre '{ch['titre']}' ?",
            "\n".join(f"- {o}" for o in ch["objectifs"]),
            f"Formation : {sujet}")

        # Exercice
        ex = ch.get("exercice", {})
        if ex:
            add(f"Propose un exercice pratique pour apprendre '{ch['titre']}'.",
                ex.get("enonce", ""),
                f"Niveau : {ex.get('difficulte','')} — Durée : {ex.get('duree','')}")

        # Erreurs fréquentes
        add(f"Quelles erreurs éviter en apprenant '{ch['titre']}' ?",
            "\n".join(f"• {e}" for e in ch.get("erreurs_frequentes", [])),
            f"Formation : {sujet}")

        # Sections
        for sec in ch.get("sections", []):
            contenu = sec.get("contenu", "")
            if len(contenu) > 80:
                add(f"Explique '{sec['titre']}' dans le cadre de {sujet}.",
                    contenu, f"Chapitre : {ch['titre']}")

            pts = sec.get("points_cles", [])
            if pts:
                add(f"Quels sont les points clés de '{sec['titre']}' ?",
                    "\n".join(f"• {p}" for p in pts),
                    f"Formation : {sujet}")

            exemple = sec.get("exemple", "")
            if exemple and len(exemple) > 30:
                add(f"Donne un exemple de code pour '{sec['titre']}'.",
                    exemple, f"Chapitre : {ch['titre']}")

    return pairs


# ══════════════════════════════════════════════════════════════════════════════
# SAUVEGARDE  —  JSON + JSONL simultanément
# ══════════════════════════════════════════════════════════════════════════════

def save_formation(formation: dict, cle: str) -> tuple[Path, Path]:
    """
    Sauvegarde :
      - JSON  → data/dataset_skillflow/formations_json/<domaine>/formation_<cle>.json
      - JSONL → data/dataset_skillflow/finetune_jsonl/<domaine>/finetune_<cle>.jsonl
    """
    dom = formation["domaine"]

    # JSON structuré
    dj = DIR_JSON / dom
    dj.mkdir(exist_ok=True)
    path_json = dj / f"formation_{cle}.json"
    with open(path_json, "w", encoding="utf-8") as f:
        json.dump(formation, f, ensure_ascii=False, indent=2)

    # JSONL fine-tuning
    dq = DIR_JSONL / dom
    dq.mkdir(exist_ok=True)
    path_jsonl = dq / f"finetune_{cle}.jsonl"
    pairs = to_finetune_pairs(formation)
    with open(path_jsonl, "w", encoding="utf-8") as f:
        for p in pairs:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    meta = formation["meta"]
    size_json  = path_json.stat().st_size  / 1024
    size_jsonl = path_jsonl.stat().st_size / 1024

    print(f"\n  ✅ {cle}")
    print(f"     📄 JSON   {path_json.name:<45} {size_json:6.1f} Ko")
    print(f"        └─ {meta['nb_chapitres']} chapitres · {meta['nb_sections']} sections · "
          f"{meta['nb_quiz']} quiz · sources : {', '.join(meta['sources_noms'])}")
    print(f"     🤖 JSONL  {path_jsonl.name:<45} {size_jsonl:6.1f} Ko · {len(pairs)} paires")

    return path_json, path_jsonl


def merge_all_jsonl() -> Path:
    """Fusionne tous les .jsonl en un seul fichier global pour le fine-tuning."""
    out   = DIR_JSONL / "skillflow_finetune_ALL.jsonl"
    total = 0
    with open(out, "w", encoding="utf-8") as fw:
        for f in sorted(DIR_JSONL.rglob("finetune_*.jsonl")):
            lines = f.read_text(encoding="utf-8").splitlines(keepends=True)
            fw.writelines(lines)
            total += len(lines)
    size = out.stat().st_size / 1024 / 1024
    print(f"\n  🔗 Dataset global : {out.name}")
    print(f"     {total} paires fine-tuning · {size:.1f} Mo")
    return out


# ══════════════════════════════════════════════════════════════════════════════
# CATALOGUE DISPLAY
# ══════════════════════════════════════════════════════════════════════════════

DOMAIN_EMOJI = {"tech": "💻", "ia_data": "🤖", "business": "📊",
                "sciences": "🔬", "langues": "🌍", "design": "🎨"}

def display_catalogue():
    by_domain: dict[str, list] = {}
    for cle, cfg in CATALOGUE.items():
        by_domain.setdefault(cfg["domaine"], []).append((cle, cfg["titre"], cfg["niveau"]))

    print(f"\n{'═' * 70}")
    print(f"  CATALOGUE SKILLFLOW v6 — {len(CATALOGUE)} formations × 9 sources")
    print(f"{'═' * 70}")
    for dom, items in sorted(by_domain.items()):
        print(f"\n  {DOMAIN_EMOJI.get(dom,'📚')}  {dom.upper().replace('_',' ')} ({len(items)} sujets)")
        print(f"  {'─' * 60}")
        for cle, titre, niveau in sorted(items):
            nb_src = len(CATALOGUE[cle]["sources"])
            print(f"    {cle:<30} {titre[:38]:<40} [{nb_src} sources]")
    print(f"\n{'═' * 70}\n")


# ══════════════════════════════════════════════════════════════════════════════
# RAPPORT
# ══════════════════════════════════════════════════════════════════════════════

def print_report(results: list[tuple[str, bool]]) -> None:
    ok = [r for r in results if r[1]]
    ko = [r for r in results if not r[1]]
    total_pairs = sum(
        1 for f in DIR_JSONL.rglob("finetune_*.jsonl")
        for _ in open(f, encoding="utf-8")
    )
    print(f"\n{'═' * 70}")
    print(f"  RAPPORT FINAL")
    print(f"{'═' * 70}")
    print(f"  ✅ Succès              : {len(ok)} / {len(results)}")
    print(f"  ❌ Échecs              : {len(ko)}")
    print(f"  🤖 Paires fine-tuning  : {total_pairs}")
    print(f"  📁 Dossier             : {DIR_ROOT.resolve()}")
    if ko:
        print(f"\n  Formations échouées : {', '.join(r[0] for r in ko)}")
    print(f"{'═' * 70}\n")


# ══════════════════════════════════════════════════════════════════════════════
# PIPELINE PRINCIPAL
# ══════════════════════════════════════════════════════════════════════════════

def run_sujet(cle: str) -> bool:
    if cle not in CATALOGUE:
        print(f"❌ Sujet inconnu : '{cle}'. Lancez --liste pour voir le catalogue.")
        return False
    formation = assemble_formation(cle, CATALOGUE[cle])
    if not formation:
        return False
    save_formation(formation, cle)
    return True


def run_domaine(domaine: str) -> list[tuple[str, bool]]:
    sujets = {c: v for c, v in CATALOGUE.items() if v["domaine"] == domaine}
    if not sujets:
        valides = sorted(set(v["domaine"] for v in CATALOGUE.values()))
        print(f"❌ Domaine inconnu. Valides : {', '.join(valides)}")
        return []
    print(f"\n{'═' * 70}")
    print(f"  Domaine : {domaine.upper()} — {len(sujets)} formations")
    print(f"{'═' * 70}")
    results = [(cle, run_sujet(cle)) for cle in sujets]
    return results


def run_all() -> list[tuple[str, bool]]:
    print(f"\n{'═' * 70}")
    print(f"  GÉNÉRATION COMPLÈTE — {len(CATALOGUE)} formations")
    print(f"  Durée estimée : ~{len(CATALOGUE) * 4 // 60}h{len(CATALOGUE) * 4 % 60}min")
    print(f"{'═' * 70}")
    keys   = list(CATALOGUE.keys())
    iterer = tqdm(keys, desc="Formations", unit="f") if TQDM else keys
    results = []
    for cle in iterer:
        results.append((cle, run_sujet(cle)))
        time.sleep(1)
    return results


# ══════════════════════════════════════════════════════════════════════════════
# MENU INTERACTIF
# ══════════════════════════════════════════════════════════════════════════════

def interactive_menu():
    print("""
╔══════════════════════════════════════════════════════════════════════════╗
║         SKILLFLOW — MASTER DATASET GENERATOR  v6.0                     ║
║  Sources : Wikipedia · MDN · MIT OCW · freeCodeCamp · Khan Academy      ║
║            OpenClassrooms · Coursera · edX · W3Schools                  ║
╚══════════════════════════════════════════════════════════════════════════╝

  1.  Générer UN sujet
  2.  Générer un DOMAINE entier
  3.  Générer TOUT le catalogue
  4.  Fusionner tous les JSONL
  5.  Afficher le catalogue
  0.  Quitter
""")
    choix = input("Votre choix : ").strip()

    if choix == "1":
        display_catalogue()
        cle = input("Clé du sujet (ex: python, react, finance) : ").strip().lower()
        run_sujet(cle)

    elif choix == "2":
        domaines = sorted(set(v["domaine"] for v in CATALOGUE.values()))
        print(f"Domaines : {', '.join(domaines)}")
        dom = input("Domaine : ").strip().lower()
        res = run_domaine(dom)
        if res:
            merge_all_jsonl()
            print_report(res)

    elif choix == "3":
        confirm = input("Cela prendra ~1h. Confirmer ? (oui) : ").strip().lower()
        if confirm == "oui":
            res = run_all()
            merge_all_jsonl()
            print_report(res)

    elif choix == "4":
        merge_all_jsonl()

    elif choix == "5":
        display_catalogue()

    elif choix == "0":
        sys.exit(0)


# ══════════════════════════════════════════════════════════════════════════════
# POINT D'ENTRÉE
# ══════════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="SkillFlow Master Dataset Generator v6.0",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples :
  python skillflow_dataset_generator_v6.py --sujet python
  python skillflow_dataset_generator_v6.py --sujet machine_learning
  python skillflow_dataset_generator_v6.py --domaine tech
  python skillflow_dataset_generator_v6.py --domaine ia_data
  python skillflow_dataset_generator_v6.py --tous
  python skillflow_dataset_generator_v6.py --liste
  python skillflow_dataset_generator_v6.py --merge
        """,
    )
    parser.add_argument("--sujet",   type=str, help="Clé du sujet (ex: python, sql, react)")
    parser.add_argument("--domaine", type=str, help="Domaine (tech, ia_data, business, sciences, langues, design)")
    parser.add_argument("--tous",    action="store_true", help="Générer tout le catalogue")
    parser.add_argument("--liste",   action="store_true", help="Afficher le catalogue")
    parser.add_argument("--merge",   action="store_true", help="Fusionner tous les JSONL → fichier global")
    args = parser.parse_args()

    if args.liste:
        display_catalogue()

    elif args.merge:
        merge_all_jsonl()

    elif args.sujet:
        run_sujet(args.sujet.lower().replace(" ", "_"))

    elif args.domaine:
        res = run_domaine(args.domaine.lower())
        if res:
            merge_all_jsonl()
            print_report(res)

    elif args.tous:
        res = run_all()
        merge_all_jsonl()
        print_report(res)

    else:
        interactive_menu()


if __name__ == "__main__":
    main()