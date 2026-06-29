#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════╗
║  SKILLFLOW — ÉTAPE 1 : GÉNÉRATION DU CORPUS D'ENTRAÎNEMENT          ║
║                                                                      ║
║  Ce script génère un corpus riche de formations complètes            ║
║  (texte structuré) pour entraîner votre modèle IA.                  ║
║                                                                      ║
║  OUTPUT :  data/00_raw/corpus/  → fichiers .txt + corpus.json        ║
║                                                                      ║
║  Usage :                                                             ║
║    python 01_generer_corpus.py                                       ║
║    python 01_generer_corpus.py --sujets Python Java React            ║
║    python 01_generer_corpus.py --sujets Python --niveaux debutant    ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import json
import argparse
import logging
from pathlib import Path
from datetime import datetime
from itertools import product

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("corpus-gen")

# ══════════════════════════════════════════════════════════════════════
#  BASE DE CONNAISSANCES — Contenu riche par sujet
# ══════════════════════════════════════════════════════════════════════

BASE_CONNAISSANCES = {

    "Python": {
        "description": (
            "Python est un langage de programmation interprété, orienté objet "
            "et de haut niveau créé par Guido van Rossum en 1991. Sa philosophie "
            "met l'accent sur la lisibilité du code et la simplicité. Python est "
            "aujourd'hui le langage le plus utilisé au monde pour la data science, "
            "l'intelligence artificielle, le développement web et l'automatisation."
        ),
        "marche_travail": (
            "Le marché de l'emploi Python est extrêmement dynamique. En France, "
            "les développeurs Python juniors gagnent entre 35 000 € et 45 000 € "
            "par an, et les seniors entre 60 000 € et 85 000 €. Les data scientists "
            "Python peuvent dépasser 90 000 €. Les offres d'emploi Python ont "
            "augmenté de 40% en 3 ans selon LinkedIn."
        ),
        "chapitres": [
            {
                "titre": "Environnement et Fondamentaux",
                "duree_heures": 8,
                "objectifs": [
                    "Installer et configurer Python et un IDE professionnel",
                    "Maîtriser les types de données et les variables",
                    "Comprendre les structures de contrôle de base",
                    "Écrire et appeler des fonctions simples",
                ],
                "theorie": (
                    "Python utilise l'indentation pour structurer le code — "
                    "contrairement à Java ou C qui utilisent des accolades. "
                    "Cette contrainte force une meilleure lisibilité.\n\n"
                    "Types de données fondamentaux :\n"
                    "- int : entiers (age = 25)\n"
                    "- float : décimaux (prix = 19.99)\n"
                    "- str : chaînes de caractères (nom = 'Alice')\n"
                    "- bool : booléens (actif = True / False)\n"
                    "- NoneType : absence de valeur (valeur = None)\n\n"
                    "Python est à typage dynamique : le type est inféré automatiquement. "
                    "Pas besoin de déclarer 'int x = 5', on écrit simplement 'x = 5'.\n\n"
                    "Opérateurs arithmétiques : + - * / // % **\n"
                    "// = division entière (7 // 2 = 3)\n"
                    "** = puissance (2 ** 8 = 256)\n"
                    "% = modulo/reste (10 % 3 = 1)\n\n"
                    "Structures de données natives :\n"
                    "- list : [1, 2, 3] — ordonnée, modifiable\n"
                    "- tuple : (1, 2, 3) — ordonnée, immuable\n"
                    "- dict : {'cle': 'valeur'} — paires clé/valeur\n"
                    "- set : {1, 2, 3} — valeurs uniques non ordonnées"
                ),
                "code_exemples": [
                    {
                        "titre": "Variables et types",
                        "code": (
                            "# Variables et types de données\n"
                            "nom = 'Alice'\n"
                            "age = 28\n"
                            "salaire = 45000.50\n"
                            "est_actif = True\n\n"
                            "# Affichage avec f-strings (Python 3.6+)\n"
                            "print(f'Bonjour {nom}, vous avez {age} ans')\n"
                            "print(f'Salaire annuel : {salaire:,.2f} €')\n\n"
                            "# Vérification du type\n"
                            "print(type(nom))    # <class 'str'>\n"
                            "print(type(age))    # <class 'int'>\n\n"
                            "# Conversion de types\n"
                            "age_str = str(age)    # '28'\n"
                            "note = float('18.5')  # 18.5\n"
                            "entier = int(18.9)    # 18 (troncature)"
                        ),
                    },
                    {
                        "titre": "Structures de contrôle",
                        "code": (
                            "# Conditions\n"
                            "temperature = 22\n"
                            "if temperature > 30:\n"
                            "    print('Il fait chaud !')\n"
                            "elif temperature > 20:\n"
                            "    print('Température agréable')\n"
                            "elif temperature > 10:\n"
                            "    print('Prenez une veste')\n"
                            "else:\n"
                            "    print('Il fait froid !')\n\n"
                            "# Boucle for avec range\n"
                            "for i in range(1, 6):\n"
                            "    print(f'Compteur : {i}')\n\n"
                            "# Boucle for sur une liste\n"
                            "fruits = ['pomme', 'banane', 'cerise']\n"
                            "for fruit in fruits:\n"
                            "    print(f'Fruit : {fruit}')\n\n"
                            "# Boucle while\n"
                            "compteur = 0\n"
                            "while compteur < 5:\n"
                            "    compteur += 1\n"
                            "    print(f'Tour {compteur}')"
                        ),
                    },
                    {
                        "titre": "Fonctions",
                        "code": (
                            "# Définition d'une fonction\n"
                            "def saluer(nom, langue='fr'):\n"
                            "    \"\"\"Retourne un message de salutation.\n\n"
                            "    Args:\n"
                            "        nom (str): Le prénom de la personne\n"
                            "        langue (str): Code langue ('fr', 'en', 'es')\n\n"
                            "    Returns:\n"
                            "        str: Message de salutation\n"
                            "    \"\"\"\n"
                            "    messages = {\n"
                            "        'fr': f'Bonjour, {nom} !',\n"
                            "        'en': f'Hello, {nom}!',\n"
                            "        'es': f'Hola, {nom}!'\n"
                            "    }\n"
                            "    return messages.get(langue, f'Hi, {nom}!')\n\n"
                            "# Appels\n"
                            "print(saluer('Alice'))         # Bonjour, Alice !\n"
                            "print(saluer('Bob', 'en'))     # Hello, Bob!\n"
                            "print(saluer('Carlos', 'es'))  # Hola, Carlos!\n\n"
                            "# Fonction avec *args et **kwargs\n"
                            "def additionner(*nombres):\n"
                            "    return sum(nombres)\n\n"
                            "print(additionner(1, 2, 3, 4, 5))  # 15"
                        ),
                    },
                ],
                "exercices": [
                    {
                        "titre": "Calculatrice avancée",
                        "niveau": "debutant",
                        "duree_minutes": 30,
                        "enonce": (
                            "Créez une calculatrice interactive en Python qui :\n"
                            "1. Demande deux nombres à l'utilisateur\n"
                            "2. Demande l'opération souhaitée (+, -, *, /, //, %, **)\n"
                            "3. Affiche le résultat avec 2 décimales\n"
                            "4. Gère l'erreur de division par zéro\n"
                            "5. Permet de continuer ou quitter (boucle principale)"
                        ),
                        "solution": (
                            "def calculer(a, b, op):\n"
                            "    operations = {\n"
                            "        '+': lambda x, y: x + y,\n"
                            "        '-': lambda x, y: x - y,\n"
                            "        '*': lambda x, y: x * y,\n"
                            "        '/': lambda x, y: x / y if y != 0 else None,\n"
                            "        '//': lambda x, y: x // y if y != 0 else None,\n"
                            "        '%': lambda x, y: x % y if y != 0 else None,\n"
                            "        '**': lambda x, y: x ** y,\n"
                            "    }\n"
                            "    if op not in operations:\n"
                            "        return None, 'Opération inconnue'\n"
                            "    resultat = operations[op](a, b)\n"
                            "    if resultat is None:\n"
                            "        return None, 'Division par zéro impossible'\n"
                            "    return resultat, None\n\n"
                            "def main():\n"
                            "    print('=== Calculatrice Python ===')\n"
                            "    while True:\n"
                            "        try:\n"
                            "            a = float(input('Premier nombre : '))\n"
                            "            b = float(input('Deuxième nombre : '))\n"
                            "            op = input('Opération (+,-,*,/,//,%,**) : ')\n"
                            "            res, err = calculer(a, b, op)\n"
                            "            if err:\n"
                            "                print(f'Erreur : {err}')\n"
                            "            else:\n"
                            "                print(f'Résultat : {res:.2f}')\n"
                            "        except ValueError:\n"
                            "            print('Erreur : entrez des nombres valides')\n"
                            "        suite = input('Continuer ? (o/n) : ')\n"
                            "        if suite.lower() != 'o':\n"
                            "            break\n"
                            "    print('Au revoir !')\n\n"
                            "if __name__ == '__main__':\n"
                            "    main()"
                        ),
                        "points_apprentissage": [
                            "Dictionnaires avec fonctions lambda",
                            "Gestion des exceptions avec try/except",
                            "Boucle principale interactive",
                            "Fonctions avec valeurs de retour multiples",
                        ],
                    },
                    {
                        "titre": "Gestionnaire de liste de tâches",
                        "niveau": "intermediaire",
                        "duree_minutes": 45,
                        "enonce": (
                            "Créez un gestionnaire de tâches (Todo List) en Python avec :\n"
                            "1. Classe Tache avec attributs : id, titre, description, "
                            "priorite (1-3), statut (en_attente/en_cours/termine), date_creation\n"
                            "2. Classe GestionnaireTaches avec méthodes : ajouter, "
                            "modifier_statut, supprimer, filtrer_par_priorite, afficher_toutes\n"
                            "3. Sauvegarde et chargement en JSON\n"
                            "4. Menu interactif en ligne de commande"
                        ),
                        "solution": (
                            "import json\n"
                            "from datetime import datetime\n"
                            "from pathlib import Path\n\n"
                            "class Tache:\n"
                            "    def __init__(self, titre, description='', priorite=2):\n"
                            "        self.id = datetime.now().timestamp()\n"
                            "        self.titre = titre\n"
                            "        self.description = description\n"
                            "        self.priorite = priorite\n"
                            "        self.statut = 'en_attente'\n"
                            "        self.date_creation = datetime.now().isoformat()\n\n"
                            "    def to_dict(self):\n"
                            "        return self.__dict__\n\n"
                            "    @classmethod\n"
                            "    def from_dict(cls, data):\n"
                            "        t = cls.__new__(cls)\n"
                            "        t.__dict__.update(data)\n"
                            "        return t\n\n"
                            "    def __str__(self):\n"
                            "        icone = {'en_attente': '○', 'en_cours': '◑', 'termine': '●'}\n"
                            "        p = '!' * self.priorite\n"
                            "        return f'{icone[self.statut]} [{p}] {self.titre}'\n\n"
                            "class GestionnaireTaches:\n"
                            "    FICHIER = Path('taches.json')\n\n"
                            "    def __init__(self):\n"
                            "        self.taches = self.charger()\n\n"
                            "    def charger(self):\n"
                            "        if self.FICHIER.exists():\n"
                            "            with open(self.FICHIER) as f:\n"
                            "                return [Tache.from_dict(d) for d in json.load(f)]\n"
                            "        return []\n\n"
                            "    def sauvegarder(self):\n"
                            "        with open(self.FICHIER, 'w') as f:\n"
                            "            json.dump([t.to_dict() for t in self.taches], f,\n"
                            "                      indent=2, ensure_ascii=False)\n\n"
                            "    def ajouter(self, titre, description='', priorite=2):\n"
                            "        t = Tache(titre, description, priorite)\n"
                            "        self.taches.append(t)\n"
                            "        self.sauvegarder()\n"
                            "        print(f'Tâche ajoutée : {t}')\n\n"
                            "    def filtrer_par_priorite(self, priorite):\n"
                            "        return [t for t in self.taches if t.priorite == priorite]"
                        ),
                        "points_apprentissage": [
                            "Classes avec méthodes de classe (@classmethod)",
                            "Sérialisation JSON (__dict__, from_dict)",
                            "Pathlib pour la gestion de fichiers",
                            "List comprehensions avec conditions",
                        ],
                    },
                ],
                "erreurs_frequentes": [
                    {
                        "erreur": "IndentationError",
                        "cause": "Mélange de tabs et d'espaces, ou indentation incorrecte",
                        "solution": "Configurer l'éditeur pour utiliser 4 espaces, jamais des tabs",
                        "exemple_mauvais": "def f():\n\tx = 1\n    y = 2  # MIX tab/espace",
                        "exemple_bon": "def f():\n    x = 1\n    y = 2  # 4 espaces partout",
                    },
                    {
                        "erreur": "NameError: name 'x' is not defined",
                        "cause": "Variable utilisée avant d'être définie, ou hors de portée",
                        "solution": "Définir la variable avant de l'utiliser, vérifier la portée",
                        "exemple_mauvais": "print(resultat)  # resultat pas encore défini\nresultat = 42",
                        "exemple_bon": "resultat = 42\nprint(resultat)",
                    },
                    {
                        "erreur": "TypeError: unsupported operand type(s)",
                        "cause": "Opération entre types incompatibles (str + int)",
                        "solution": "Convertir explicitement avec int(), str(), float()",
                        "exemple_mauvais": "age = input('Age : ')\nannee_naissance = 2024 - age",
                        "exemple_bon": "age = int(input('Age : '))\nannee_naissance = 2024 - age",
                    },
                    {
                        "erreur": "KeyError",
                        "cause": "Accès à une clé inexistante dans un dictionnaire",
                        "solution": "Utiliser dict.get(cle, valeur_defaut) ou vérifier avec 'in'",
                        "exemple_mauvais": "d = {'a': 1}\nprint(d['b'])  # KeyError !",
                        "exemple_bon": "d = {'a': 1}\nprint(d.get('b', 0))  # 0 par défaut",
                    },
                    {
                        "erreur": "Mutation de liste pendant l'itération",
                        "cause": "Modifier une liste pendant qu'on la parcourt avec for",
                        "solution": "Itérer sur une copie : for item in liste[:]: ...",
                        "exemple_mauvais": "for item in ma_liste:\n    if condition:\n        ma_liste.remove(item)",
                        "exemple_bon": "ma_liste = [x for x in ma_liste if not condition]",
                    },
                ],
                "bonnes_pratiques": [
                    "Suivre PEP 8 : 4 espaces, snake_case, lignes < 79 chars",
                    "Écrire des docstrings pour chaque fonction/classe/module",
                    "Utiliser des environnements virtuels (venv) pour chaque projet",
                    "Nommer les variables de manière explicite et descriptive",
                    "Préférer les list/dict comprehensions aux boucles verboses",
                    "Utiliser pathlib.Path plutôt que os.path pour les fichiers",
                    "Tester avec pytest, viser 80%+ de couverture de code",
                    "Versionner avec Git, committer souvent avec des messages clairs",
                ],
                "quiz": [
                    {
                        "question": "Quelle est la différence entre une liste et un tuple en Python ?",
                        "reponse": "Une liste est mutable (modifiable) : on peut ajouter, supprimer, modifier ses éléments. Un tuple est immuable : une fois créé, il ne peut pas être modifié. Les tuples sont plus rapides et utilisés pour les données constantes (coordonnées GPS, couleurs RGB...).",
                        "difficulte": "facile",
                    },
                    {
                        "question": "Qu'est-ce qu'un décorateur Python et donnez un exemple ?",
                        "reponse": "Un décorateur est une fonction qui modifie le comportement d'une autre fonction sans la modifier. Exemple : @property permet d'accéder à une méthode comme à un attribut. @staticmethod définit une méthode sans 'self'. @functools.lru_cache met en cache les résultats d'une fonction coûteuse.",
                        "difficulte": "intermediaire",
                    },
                    {
                        "question": "Qu'est-ce que le GIL et comment contourner ses limitations ?",
                        "reponse": "Le GIL (Global Interpreter Lock) empêche plusieurs threads Python de s'exécuter simultanément au niveau CPU. Pour le calcul parallèle CPU, utiliser multiprocessing au lieu de threading. Pour les tâches I/O (réseau, fichiers), threading et asyncio fonctionnent bien car le GIL est libéré pendant les opérations I/O.",
                        "difficulte": "avance",
                    },
                ],
            },
            {
                "titre": "Programmation Orientée Objet",
                "duree_heures": 10,
                "objectifs": [
                    "Créer des classes avec attributs et méthodes",
                    "Implémenter l'héritage et le polymorphisme",
                    "Utiliser les méthodes magiques (__init__, __str__, __repr__)",
                    "Appliquer les principes SOLID",
                ],
                "theorie": (
                    "La Programmation Orientée Objet (POO) organise le code autour "
                    "d'objets qui combinent données (attributs) et comportements (méthodes).\n\n"
                    "Les 4 piliers de la POO :\n"
                    "1. ENCAPSULATION : cacher les données internes, exposer une interface\n"
                    "2. HÉRITAGE : une classe fille réutilise et étend la classe mère\n"
                    "3. POLYMORPHISME : même interface, comportements différents\n"
                    "4. ABSTRACTION : simplifier la complexité en exposant l'essentiel\n\n"
                    "Conventions de nommage Python :\n"
                    "- attribut public : self.nom\n"
                    "- attribut protégé : self._nom (convention, accessible mais déconseillé)\n"
                    "- attribut privé : self.__nom (name mangling, vraiment privé)\n\n"
                    "Méthodes spéciales (dunder methods) :\n"
                    "__init__ : constructeur\n"
                    "__str__ : représentation lisible (print)\n"
                    "__repr__ : représentation développeur\n"
                    "__len__ : len(objet)\n"
                    "__eq__ : comparaison ==\n"
                    "__lt__ : comparaison <\n"
                    "__add__ : opérateur +\n"
                    "__contains__ : opérateur in"
                ),
                "code_exemples": [
                    {
                        "titre": "Classe complète avec héritage",
                        "code": (
                            "from abc import ABC, abstractmethod\n"
                            "from datetime import datetime\n\n"
                            "class Employe(ABC):  # Classe abstraite\n"
                            "    def __init__(self, nom, prenom, salaire_base):\n"
                            "        self.nom = nom\n"
                            "        self.prenom = prenom\n"
                            "        self._salaire_base = salaire_base\n"
                            "        self.date_embauche = datetime.now()\n\n"
                            "    @property\n"
                            "    def salaire_base(self):\n"
                            "        return self._salaire_base\n\n"
                            "    @salaire_base.setter\n"
                            "    def salaire_base(self, valeur):\n"
                            "        if valeur < 1600:  # SMIC 2024\n"
                            "            raise ValueError(f'Salaire {valeur}€ inférieur au SMIC')\n"
                            "        self._salaire_base = valeur\n\n"
                            "    @abstractmethod\n"
                            "    def calculer_salaire(self):\n"
                            "        pass\n\n"
                            "    def __str__(self):\n"
                            "        return f'{self.prenom} {self.nom} — {self.calculer_salaire():.2f}€'\n\n"
                            "    def __repr__(self):\n"
                            "        return f\"Employe('{self.nom}', '{self.prenom}', {self._salaire_base})\"\n\n"
                            "class Developpeur(Employe):\n"
                            "    def __init__(self, nom, prenom, salaire_base, specialite):\n"
                            "        super().__init__(nom, prenom, salaire_base)\n"
                            "        self.specialite = specialite\n"
                            "        self.projets = []\n\n"
                            "    def calculer_salaire(self):\n"
                            "        bonus = 1.15 if self.specialite == 'IA' else 1.0\n"
                            "        return self._salaire_base * bonus\n\n"
                            "    def ajouter_projet(self, projet):\n"
                            "        self.projets.append(projet)\n\n"
                            "class Manager(Employe):\n"
                            "    def __init__(self, nom, prenom, salaire_base, equipe):\n"
                            "        super().__init__(nom, prenom, salaire_base)\n"
                            "        self.equipe = equipe  # liste d'Employe\n\n"
                            "    def calculer_salaire(self):\n"
                            "        bonus_equipe = len(self.equipe) * 500\n"
                            "        return self._salaire_base + bonus_equipe\n\n"
                            "# Utilisation\n"
                            "dev = Developpeur('Martin', 'Alice', 45000, 'IA')\n"
                            "mgr = Manager('Dupont', 'Bob', 55000, [dev])\n"
                            "print(dev)  # Alice Martin — 51750.00€\n"
                            "print(mgr)  # Bob Dupont — 55500.00€"
                        ),
                    },
                ],
                "exercices": [
                    {
                        "titre": "Système bancaire complet",
                        "niveau": "intermediaire",
                        "duree_minutes": 60,
                        "enonce": (
                            "Implémentez un système bancaire simplifié :\n"
                            "1. Classe CompteBase (abstrait) : titulaire, solde, historique\n"
                            "2. Classe CompteCourant : découvert autorisé, frais mensuels\n"
                            "3. Classe CompteEpargne : taux d'intérêt, calcul intérêts\n"
                            "4. Classe Banque : gestion de plusieurs comptes, virements\n"
                            "5. Exception PersonnaliseeInsufficientFunds\n"
                            "6. Toutes les opérations sont loggées avec date/heure"
                        ),
                        "solution": (
                            "from abc import ABC, abstractmethod\n"
                            "from datetime import datetime\n"
                            "from dataclasses import dataclass, field\n"
                            "from typing import List\n\n"
                            "class FondsInsuffisants(Exception):\n"
                            "    def __init__(self, montant, solde_dispo):\n"
                            "        super().__init__(\n"
                            "            f'Retrait {montant}€ impossible, solde disponible : {solde_dispo}€'\n"
                            "        )\n\n"
                            "@dataclass\n"
                            "class Operation:\n"
                            "    type: str\n"
                            "    montant: float\n"
                            "    date: str = field(default_factory=lambda: datetime.now().isoformat())\n"
                            "    solde_apres: float = 0.0\n\n"
                            "class CompteBase(ABC):\n"
                            "    def __init__(self, titulaire: str, solde_initial: float = 0):\n"
                            "        self.titulaire = titulaire\n"
                            "        self._solde = solde_initial\n"
                            "        self.historique: List[Operation] = []\n\n"
                            "    @property\n"
                            "    def solde(self): return self._solde\n\n"
                            "    def deposer(self, montant: float):\n"
                            "        if montant <= 0: raise ValueError('Montant doit être positif')\n"
                            "        self._solde += montant\n"
                            "        self.historique.append(Operation('depot', montant, solde_apres=self._solde))\n\n"
                            "    @abstractmethod\n"
                            "    def retirer(self, montant: float): pass\n\n"
                            "class CompteCourant(CompteBase):\n"
                            "    def __init__(self, titulaire, solde_initial=0, decouvert=500):\n"
                            "        super().__init__(titulaire, solde_initial)\n"
                            "        self.decouvert = decouvert\n\n"
                            "    def retirer(self, montant):\n"
                            "        if montant > self._solde + self.decouvert:\n"
                            "            raise FondsInsuffisants(montant, self._solde + self.decouvert)\n"
                            "        self._solde -= montant\n"
                            "        self.historique.append(Operation('retrait', montant, solde_apres=self._solde))\n\n"
                            "class CompteEpargne(CompteBase):\n"
                            "    def __init__(self, titulaire, solde_initial=0, taux_annuel=0.03):\n"
                            "        super().__init__(titulaire, solde_initial)\n"
                            "        self.taux_annuel = taux_annuel\n\n"
                            "    def retirer(self, montant):\n"
                            "        if montant > self._solde:\n"
                            "            raise FondsInsuffisants(montant, self._solde)\n"
                            "        self._solde -= montant\n"
                            "        self.historique.append(Operation('retrait', montant, solde_apres=self._solde))\n\n"
                            "    def appliquer_interets(self):\n"
                            "        interets = self._solde * self.taux_annuel / 12\n"
                            "        self.deposer(interets)\n"
                            "        return interets"
                        ),
                        "points_apprentissage": [
                            "Classes abstraites avec ABC",
                            "Dataclasses pour les structures de données",
                            "Exceptions personnalisées",
                            "Type hints et annotations",
                            "Properties avec getter/setter",
                        ],
                    },
                ],
                "erreurs_frequentes": [
                    {
                        "erreur": "Oublier self dans les méthodes",
                        "cause": "self est le premier paramètre obligatoire de toute méthode d'instance",
                        "solution": "Toujours inclure self comme premier paramètre",
                        "exemple_mauvais": "class Voiture:\n    def demarrer():  # oublié self !\n        pass",
                        "exemple_bon": "class Voiture:\n    def demarrer(self):\n        pass",
                    },
                    {
                        "erreur": "Attribut mutable partagé entre instances",
                        "cause": "Définir un attribut mutable (liste, dict) au niveau classe",
                        "solution": "Initialiser les attributs mutables dans __init__",
                        "exemple_mauvais": "class Classe:\n    eleves = []  # PARTAGÉ entre toutes les instances !",
                        "exemple_bon": "class Classe:\n    def __init__(self):\n        self.eleves = []  # propre à chaque instance",
                    },
                ],
                "bonnes_pratiques": [
                    "Respecter le principe de responsabilité unique (SRP)",
                    "Préférer la composition à l'héritage quand possible",
                    "Utiliser les dataclasses pour les objets de données simples",
                    "Documenter chaque classe et méthode avec des docstrings",
                    "Implémenter __repr__ pour faciliter le débogage",
                ],
                "quiz": [
                    {
                        "question": "Quelle est la différence entre @classmethod et @staticmethod ?",
                        "reponse": "@classmethod reçoit la classe (cls) comme premier argument et peut accéder aux attributs de classe et créer des instances. @staticmethod ne reçoit ni self ni cls — c'est une fonction normale liée à la classe par organisation. Exemple : Personne.from_string('Alice,25') utiliserait @classmethod pour créer une instance.",
                        "difficulte": "intermediaire",
                    },
                ],
            },
            {
                "titre": "Gestion des Fichiers, APIs et Base de Données",
                "duree_heures": 8,
                "objectifs": [
                    "Lire et écrire différents formats (TXT, CSV, JSON, XML)",
                    "Consommer des APIs REST avec requests",
                    "Utiliser SQLite avec sqlite3 et SQLAlchemy",
                    "Gérer les exceptions liées aux I/O",
                ],
                "theorie": (
                    "La gestion des données persistantes est au cœur de tout "
                    "programme professionnel. Python offre une panoplie d'outils "
                    "pour interagir avec des fichiers, des services web et des bases de données.\n\n"
                    "Formats de fichiers courants :\n"
                    "- TXT : texte brut, le plus simple\n"
                    "- CSV : données tabulaires (tableurs)\n"
                    "- JSON : échange de données web, APIs\n"
                    "- XML : documents structurés, configurations\n"
                    "- YAML : configurations lisibles\n"
                    "- Pickle : sérialisation Python native\n\n"
                    "Toujours utiliser 'with open()' pour :\n"
                    "- Fermeture automatique du fichier (même en cas d'erreur)\n"
                    "- Meilleure gestion des ressources\n"
                    "- Code plus pythonique\n\n"
                    "APIs REST - Verbes HTTP :\n"
                    "GET : lire une ressource\n"
                    "POST : créer une ressource\n"
                    "PUT : mettre à jour complètement\n"
                    "PATCH : mise à jour partielle\n"
                    "DELETE : supprimer une ressource"
                ),
                "code_exemples": [
                    {
                        "titre": "Lecture/écriture fichiers multiples formats",
                        "code": (
                            "import json\n"
                            "import csv\n"
                            "from pathlib import Path\n\n"
                            "# JSON\n"
                            "data = {'nom': 'Alice', 'scores': [95, 87, 92], 'actif': True}\n"
                            "chemin = Path('data.json')\n\n"
                            "# Écriture JSON\n"
                            "with open(chemin, 'w', encoding='utf-8') as f:\n"
                            "    json.dump(data, f, indent=2, ensure_ascii=False)\n\n"
                            "# Lecture JSON\n"
                            "with open(chemin, 'r', encoding='utf-8') as f:\n"
                            "    data_lu = json.load(f)\n\n"
                            "# CSV avec DictReader/DictWriter\n"
                            "employes = [\n"
                            "    {'nom': 'Alice', 'poste': 'Dev', 'salaire': 45000},\n"
                            "    {'nom': 'Bob', 'poste': 'Manager', 'salaire': 55000},\n"
                            "]\n\n"
                            "# Écriture CSV\n"
                            "with open('employes.csv', 'w', newline='', encoding='utf-8') as f:\n"
                            "    writer = csv.DictWriter(f, fieldnames=['nom', 'poste', 'salaire'])\n"
                            "    writer.writeheader()\n"
                            "    writer.writerows(employes)\n\n"
                            "# Lecture CSV\n"
                            "with open('employes.csv', encoding='utf-8') as f:\n"
                            "    reader = csv.DictReader(f)\n"
                            "    for ligne in reader:\n"
                            "        print(f\"{ligne['nom']} : {ligne['salaire']}€\")"
                        ),
                    },
                    {
                        "titre": "Client API REST avec requests",
                        "code": (
                            "import requests\n"
                            "from requests.adapters import HTTPAdapter\n"
                            "from urllib3.util.retry import Retry\n\n"
                            "class ClientAPI:\n"
                            "    def __init__(self, base_url, api_key=None, timeout=10):\n"
                            "        self.base_url = base_url.rstrip('/')\n"
                            "        self.timeout = timeout\n"
                            "        self.session = requests.Session()\n\n"
                            "        # Headers par défaut\n"
                            "        self.session.headers.update({\n"
                            "            'Content-Type': 'application/json',\n"
                            "            'Accept': 'application/json',\n"
                            "        })\n"
                            "        if api_key:\n"
                            "            self.session.headers['Authorization'] = f'Bearer {api_key}'\n\n"
                            "        # Retry automatique\n"
                            "        retry = Retry(total=3, backoff_factor=0.5)\n"
                            "        adapter = HTTPAdapter(max_retries=retry)\n"
                            "        self.session.mount('https://', adapter)\n\n"
                            "    def get(self, endpoint, params=None):\n"
                            "        url = f'{self.base_url}/{endpoint}'\n"
                            "        try:\n"
                            "            r = self.session.get(url, params=params, timeout=self.timeout)\n"
                            "            r.raise_for_status()\n"
                            "            return r.json()\n"
                            "        except requests.HTTPError as e:\n"
                            "            print(f'Erreur HTTP {e.response.status_code}: {e}')\n"
                            "        except requests.ConnectionError:\n"
                            "            print('Erreur de connexion réseau')\n"
                            "        except requests.Timeout:\n"
                            "            print(f'Timeout après {self.timeout}s')\n"
                            "        return None\n\n"
                            "    def post(self, endpoint, data):\n"
                            "        url = f'{self.base_url}/{endpoint}'\n"
                            "        r = self.session.post(url, json=data, timeout=self.timeout)\n"
                            "        r.raise_for_status()\n"
                            "        return r.json()\n\n"
                            "# Exemple d'utilisation\n"
                            "api = ClientAPI('https://jsonplaceholder.typicode.com')\n"
                            "users = api.get('users')\n"
                            "if users:\n"
                            "    for user in users[:3]:\n"
                            "        print(f\"{user['name']} — {user['email']}\")"
                        ),
                    },
                ],
                "exercices": [
                    {
                        "titre": "ETL Pipeline basique",
                        "niveau": "avance",
                        "duree_minutes": 90,
                        "enonce": (
                            "Créez un pipeline ETL (Extract-Transform-Load) qui :\n"
                            "1. Extrait des données d'une API publique (JSONPlaceholder ou OpenWeather)\n"
                            "2. Transforme : nettoie, filtre, enrichit les données\n"
                            "3. Charge dans SQLite avec SQLAlchemy\n"
                            "4. Génère un rapport CSV de synthèse\n"
                            "5. Logging complet avec le module logging\n"
                            "6. Gestion robuste des erreurs à chaque étape"
                        ),
                        "solution": (
                            "import logging\n"
                            "import requests\n"
                            "import sqlite3\n"
                            "import csv\n"
                            "from datetime import datetime\n"
                            "from pathlib import Path\n\n"
                            "logging.basicConfig(\n"
                            "    level=logging.INFO,\n"
                            "    format='%(asctime)s | %(levelname)s | %(message)s',\n"
                            "    handlers=[\n"
                            "        logging.FileHandler('etl.log'),\n"
                            "        logging.StreamHandler()\n"
                            "    ]\n"
                            ")\n"
                            "log = logging.getLogger('ETL')\n\n"
                            "class ETLPipeline:\n"
                            "    API_URL = 'https://jsonplaceholder.typicode.com'\n"
                            "    DB_PATH = Path('donnees.db')\n\n"
                            "    def __init__(self):\n"
                            "        self.conn = sqlite3.connect(self.DB_PATH)\n"
                            "        self._creer_tables()\n\n"
                            "    def _creer_tables(self):\n"
                            "        self.conn.execute('''\n"
                            "            CREATE TABLE IF NOT EXISTS utilisateurs (\n"
                            "                id INTEGER PRIMARY KEY,\n"
                            "                nom TEXT NOT NULL,\n"
                            "                email TEXT UNIQUE,\n"
                            "                ville TEXT,\n"
                            "                nb_posts INTEGER DEFAULT 0,\n"
                            "                date_import TEXT\n"
                            "            )\n"
                            "        ''')\n"
                            "        self.conn.commit()\n\n"
                            "    def extraire(self):\n"
                            "        log.info('Extraction des données depuis API...')\n"
                            "        users = requests.get(f'{self.API_URL}/users', timeout=10).json()\n"
                            "        posts = requests.get(f'{self.API_URL}/posts', timeout=10).json()\n"
                            "        log.info(f'{len(users)} users, {len(posts)} posts extraits')\n"
                            "        return users, posts\n\n"
                            "    def transformer(self, users, posts):\n"
                            "        log.info('Transformation des données...')\n"
                            "        posts_par_user = {}\n"
                            "        for p in posts:\n"
                            "            posts_par_user[p['userId']] = posts_par_user.get(p['userId'], 0) + 1\n"
                            "        return [{\n"
                            "            'id': u['id'], 'nom': u['name'],\n"
                            "            'email': u['email'].lower(),\n"
                            "            'ville': u['address']['city'],\n"
                            "            'nb_posts': posts_par_user.get(u['id'], 0),\n"
                            "            'date_import': datetime.now().isoformat()\n"
                            "        } for u in users]\n\n"
                            "    def charger(self, donnees):\n"
                            "        log.info(f'Chargement de {len(donnees)} enregistrements...')\n"
                            "        self.conn.executemany(\n"
                            "            'INSERT OR REPLACE INTO utilisateurs VALUES (:id,:nom,:email,:ville,:nb_posts,:date_import)',\n"
                            "            donnees\n"
                            "        )\n"
                            "        self.conn.commit()\n"
                            "        log.info('Données chargées avec succès')\n\n"
                            "    def generer_rapport(self, donnees):\n"
                            "        chemin = Path(f'rapport_{datetime.now().strftime(\"%Y%m%d\")}.csv')\n"
                            "        with open(chemin, 'w', newline='', encoding='utf-8') as f:\n"
                            "            w = csv.DictWriter(f, fieldnames=donnees[0].keys())\n"
                            "            w.writeheader()\n"
                            "            w.writerows(donnees)\n"
                            "        log.info(f'Rapport généré : {chemin}')\n\n"
                            "    def run(self):\n"
                            "        users, posts = self.extraire()\n"
                            "        donnees = self.transformer(users, posts)\n"
                            "        self.charger(donnees)\n"
                            "        self.generer_rapport(donnees)\n\n"
                            "if __name__ == '__main__':\n"
                            "    ETLPipeline().run()"
                        ),
                        "points_apprentissage": [
                            "Pipeline ETL complet",
                            "Module logging avec handlers multiples",
                            "SQLite3 avec executemany",
                            "API consumption robuste",
                            "CSV export avec DictWriter",
                        ],
                    },
                ],
                "erreurs_frequentes": [
                    {
                        "erreur": "Fichier non fermé après utilisation",
                        "cause": "Ouverture sans 'with', erreur avant la fermeture",
                        "solution": "Toujours utiliser 'with open() as f:'",
                        "exemple_mauvais": "f = open('data.txt')\ndata = f.read()\n# oubli de f.close()",
                        "exemple_bon": "with open('data.txt') as f:\n    data = f.read()",
                    },
                ],
                "bonnes_pratiques": [
                    "Utiliser pathlib.Path pour tous les chemins de fichiers",
                    "Spécifier toujours encoding='utf-8' à l'ouverture",
                    "Stocker les clés API dans des variables d'environnement (.env)",
                    "Utiliser des sessions requests pour réutiliser les connexions",
                    "Logger les erreurs avec le module logging, pas print()",
                ],
                "quiz": [
                    {
                        "question": "Quelle est la différence entre json.load() et json.loads() ?",
                        "reponse": "json.load() lit depuis un objet fichier (file object). json.loads() décode une chaîne de caractères (string). De même, json.dump() écrit dans un fichier et json.dumps() retourne une chaîne.",
                        "difficulte": "facile",
                    },
                ],
            },
        ],
        "projet_final": {
            "titre": "Application Web de Gestion de Formation",
            "description": (
                "Développez une API REST complète avec Flask ou FastAPI qui gère "
                "des formations, des apprenants et leur progression. L'application "
                "doit inclure authentification JWT, base de données SQLite/PostgreSQL, "
                "documentation Swagger automatique et tests unitaires complets."
            ),
            "fonctionnalites": [
                "CRUD complet pour formations, modules, exercices",
                "Gestion des apprenants et de leurs profils",
                "Suivi de la progression (cours complétés, scores)",
                "Authentification JWT avec refresh tokens",
                "Upload de fichiers (supports de cours)",
                "API RESTful documentée avec Swagger/OpenAPI",
                "Tests unitaires et d'intégration avec pytest",
                "Déploiement avec Docker et docker-compose",
            ],
            "technologies": ["Flask/FastAPI", "SQLAlchemy", "JWT", "pytest", "Docker", "PostgreSQL"],
            "duree_estimee": "2 semaines",
        },
        "certification": {
            "nom": "PCEP — Python Certified Entry-Level Programmer",
            "organisme": "Python Institute",
            "url": "https://pythoninstitute.org/pcep",
            "duree_preparation": "3 mois",
            "format": "40 questions, 45 minutes, score minimum 70%",
        },
    },

    "Java": {
        "description": (
            "Java est un langage de programmation orienté objet, statiquement typé, "
            "créé par James Gosling chez Sun Microsystems en 1995. Sa philosophie "
            "'Write Once, Run Anywhere' (WORA) repose sur la JVM (Java Virtual Machine). "
            "Java est le langage dominant en entreprise pour les applications back-end, "
            "Android, et les systèmes distribués de grande envergure."
        ),
        "marche_travail": (
            "Java reste le langage le plus utilisé en entreprise mondiale. "
            "Un développeur Java junior gagne 38 000 € à 48 000 € en France. "
            "Un senior Java/Spring peut atteindre 70 000 € à 90 000 €. "
            "Les architectes Java dépassent souvent 100 000 €. "
            "Les secteurs bancaire, assurance et télécoms sont de gros employeurs."
        ),
        "chapitres": [
            {
                "titre": "Fondamentaux Java et JVM",
                "duree_heures": 10,
                "objectifs": [
                    "Comprendre l'architecture JVM, JRE, JDK",
                    "Maîtriser les types primitifs et les classes wrapper",
                    "Utiliser les structures de contrôle et les tableaux",
                    "Configurer Maven/Gradle pour la gestion de projet",
                ],
                "theorie": (
                    "Java est un langage compilé en bytecode puis interprété par la JVM.\n\n"
                    "Architecture Java :\n"
                    "JDK (Java Development Kit) = JRE + outils de développement (javac, jar...)\n"
                    "JRE (Java Runtime Environment) = JVM + bibliothèques standard\n"
                    "JVM (Java Virtual Machine) = exécute le bytecode sur n'importe quel OS\n\n"
                    "Types primitifs (stockés sur la pile) :\n"
                    "byte (1 octet, -128 à 127)\n"
                    "short (2 octets)\n"
                    "int (4 octets, valeur par défaut : 0)\n"
                    "long (8 octets, suffixe L : 100L)\n"
                    "float (4 octets, suffixe f : 3.14f)\n"
                    "double (8 octets, valeur par défaut : 0.0)\n"
                    "char (2 octets, caractère Unicode)\n"
                    "boolean (true/false)\n\n"
                    "Classes wrapper (stockées sur le tas) :\n"
                    "Integer, Double, Boolean, Character...\n"
                    "Autoboxing : Java convertit automatiquement int ↔ Integer\n\n"
                    "String en Java :\n"
                    "String est immuable — chaque modification crée un nouvel objet\n"
                    "StringBuilder est mutable et plus efficace pour les concaténations en boucle"
                ),
                "code_exemples": [
                    {
                        "titre": "Types et opérations de base",
                        "code": (
                            "public class FondamentauxJava {\n"
                            "    public static void main(String[] args) {\n"
                            "        // Types primitifs\n"
                            "        int age = 28;\n"
                            "        double salaire = 45000.50;\n"
                            "        boolean actif = true;\n"
                            "        char initiale = 'A';\n"
                            "        long population = 8_000_000_000L; // underscore pour lisibilité\n\n"
                            "        // String\n"
                            "        String nom = \"Alice\";\n"
                            "        String prenom = \"Martin\";\n"
                            "        String nomComplet = nom + \" \" + prenom;\n\n"
                            "        // String.format (équivalent f-string Python)\n"
                            "        String message = String.format(\n"
                            "            \"Bonjour %s, vous avez %d ans, salaire : %.2f€\",\n"
                            "            nomComplet, age, salaire\n"
                            "        );\n"
                            "        System.out.println(message);\n\n"
                            "        // StringBuilder pour concaténation efficace\n"
                            "        StringBuilder sb = new StringBuilder();\n"
                            "        for (int i = 1; i <= 5; i++) {\n"
                            "            sb.append(\"Item \").append(i).append(\"\\n\");\n"
                            "        }\n"
                            "        System.out.println(sb.toString());\n\n"
                            "        // Autoboxing\n"
                            "        Integer ageObj = age; // int → Integer\n"
                            "        int agePrim = ageObj; // Integer → int\n"
                            "    }\n"
                            "}"
                        ),
                    },
                    {
                        "titre": "Collections Java",
                        "code": (
                            "import java.util.*;\n"
                            "import java.util.stream.*;\n\n"
                            "public class CollectionsDemo {\n"
                            "    public static void main(String[] args) {\n"
                            "        // ArrayList — liste dynamique\n"
                            "        List<String> prenoms = new ArrayList<>(Arrays.asList(\n"
                            "            \"Alice\", \"Bob\", \"Charlie\", \"Diana\"\n"
                            "        ));\n"
                            "        prenoms.add(\"Eve\");\n"
                            "        prenoms.remove(\"Bob\");\n"
                            "        Collections.sort(prenoms);\n\n"
                            "        // HashMap — clé/valeur\n"
                            "        Map<String, Integer> scores = new HashMap<>();\n"
                            "        scores.put(\"Alice\", 95);\n"
                            "        scores.put(\"Charlie\", 78);\n"
                            "        scores.putIfAbsent(\"Diana\", 88);\n\n"
                            "        // Iteration moderne\n"
                            "        scores.forEach((nom, score) ->\n"
                            "            System.out.printf(\"%s : %d/100%n\", nom, score)\n"
                            "        );\n\n"
                            "        // Streams API (Java 8+)\n"
                            "        double moyenne = scores.values().stream()\n"
                            "            .mapToInt(Integer::intValue)\n"
                            "            .average()\n"
                            "            .orElse(0.0);\n"
                            "        System.out.printf(\"Moyenne : %.1f%n\", moyenne);\n\n"
                            "        // Filtrer et collecter\n"
                            "        List<String> excellents = scores.entrySet().stream()\n"
                            "            .filter(e -> e.getValue() >= 90)\n"
                            "            .map(Map.Entry::getKey)\n"
                            "            .collect(Collectors.toList());\n"
                            "        System.out.println(\"Excellents : \" + excellents);\n"
                            "    }\n"
                            "}"
                        ),
                    },
                ],
                "exercices": [
                    {
                        "titre": "Implémentation d'une pile (Stack)",
                        "niveau": "intermediaire",
                        "duree_minutes": 45,
                        "enonce": (
                            "Implémentez une pile générique en Java avec :\n"
                            "1. Classe Stack<T> avec tableau dynamique\n"
                            "2. Méthodes : push(T), pop(), peek(), isEmpty(), size()\n"
                            "3. Exception EmptyStackException personnalisée\n"
                            "4. Méthode toString() lisible\n"
                            "5. Utilisation de génériques (T extends Comparable<T>)\n"
                            "6. Tests JUnit 5 pour chaque méthode"
                        ),
                        "solution": (
                            "import java.util.Arrays;\n\n"
                            "public class Stack<T> {\n"
                            "    private static final int CAPACITE_INITIALE = 10;\n"
                            "    private Object[] elements;\n"
                            "    private int taille;\n\n"
                            "    public Stack() {\n"
                            "        elements = new Object[CAPACITE_INITIALE];\n"
                            "        taille = 0;\n"
                            "    }\n\n"
                            "    public void push(T element) {\n"
                            "        if (taille == elements.length) agrandir();\n"
                            "        elements[taille++] = element;\n"
                            "    }\n\n"
                            "    @SuppressWarnings(\"unchecked\")\n"
                            "    public T pop() {\n"
                            "        if (isEmpty()) throw new EmptyStackException();\n"
                            "        T element = (T) elements[--taille];\n"
                            "        elements[taille] = null; // aide GC\n"
                            "        return element;\n"
                            "    }\n\n"
                            "    @SuppressWarnings(\"unchecked\")\n"
                            "    public T peek() {\n"
                            "        if (isEmpty()) throw new EmptyStackException();\n"
                            "        return (T) elements[taille - 1];\n"
                            "    }\n\n"
                            "    public boolean isEmpty() { return taille == 0; }\n"
                            "    public int size() { return taille; }\n\n"
                            "    private void agrandir() {\n"
                            "        elements = Arrays.copyOf(elements, elements.length * 2);\n"
                            "    }\n\n"
                            "    @Override\n"
                            "    public String toString() {\n"
                            "        StringBuilder sb = new StringBuilder(\"Stack[\");\n"
                            "        for (int i = taille - 1; i >= 0; i--) {\n"
                            "            sb.append(elements[i]);\n"
                            "            if (i > 0) sb.append(\", \");\n"
                            "        }\n"
                            "        return sb.append(\"]\").toString();\n"
                            "    }\n\n"
                            "    public static class EmptyStackException extends RuntimeException {\n"
                            "        public EmptyStackException() {\n"
                            "            super(\"La pile est vide\");\n"
                            "        }\n"
                            "    }\n"
                            "}"
                        ),
                        "points_apprentissage": [
                            "Génériques Java (Generics)",
                            "Tableaux dynamiques et redimensionnement",
                            "Exceptions personnalisées (RuntimeException)",
                            "Suppression de warnings (@SuppressWarnings)",
                            "Gestion mémoire (null pour aide GC)",
                        ],
                    },
                ],
                "erreurs_frequentes": [
                    {
                        "erreur": "NullPointerException",
                        "cause": "Appel d'une méthode sur une référence null",
                        "solution": "Vérifier != null ou utiliser Optional<T> (Java 8+)",
                        "exemple_mauvais": "String s = null;\nSystem.out.println(s.length()); // NPE !",
                        "exemple_bon": "Optional<String> s = Optional.ofNullable(valeur);\ns.ifPresent(v -> System.out.println(v.length()));",
                    },
                    {
                        "erreur": "Comparaison de String avec ==",
                        "cause": "== compare les références, pas le contenu des Strings",
                        "solution": "Toujours utiliser .equals() ou .equalsIgnoreCase()",
                        "exemple_mauvais": "String a = new String(\"hello\");\nif (a == \"hello\") // FAUX !",
                        "exemple_bon": "if (a.equals(\"hello\")) // CORRECT\nif (\"hello\".equals(a)) // Encore mieux (null-safe)",
                    },
                ],
                "bonnes_pratiques": [
                    "Toujours initialiser les variables à leur déclaration",
                    "Préférer les interfaces aux classes concrètes (List<> vs ArrayList<>)",
                    "Utiliser Optional<T> pour éviter les NullPointerException",
                    "Fermer les ressources avec try-with-resources",
                    "Utiliser les Streams et lambdas pour le code fonctionnel",
                ],
                "quiz": [
                    {
                        "question": "Quelle est la différence entre interface et abstract class en Java ?",
                        "reponse": "Une interface définit un contrat (méthodes à implémenter) sans état. Depuis Java 8, elle peut avoir des méthodes default. Une classe abstraite peut avoir des attributs, un état, et des méthodes concrètes. Une classe peut implémenter plusieurs interfaces mais n'hériter que d'une seule classe abstraite.",
                        "difficulte": "intermediaire",
                    },
                ],
            },
        ],
        "projet_final": {
            "titre": "API REST Spring Boot Microservice",
            "description": (
                "Développez un microservice REST avec Spring Boot qui gère "
                "un catalogue de formations. Includes Spring Security, JPA/Hibernate, "
                "PostgreSQL, tests d'intégration avec TestContainers."
            ),
            "fonctionnalites": [
                "CRUD formations avec Spring Data JPA",
                "Authentification Spring Security + JWT",
                "Validation des données avec Bean Validation",
                "Documentation API avec SpringDoc/Swagger",
                "Tests unitaires JUnit 5 + Mockito",
                "Tests d'intégration TestContainers",
                "Containerisation Docker",
                "CI/CD avec GitHub Actions",
            ],
            "technologies": ["Spring Boot", "JPA/Hibernate", "PostgreSQL", "JWT", "Docker", "JUnit 5"],
            "duree_estimee": "3 semaines",
        },
        "certification": {
            "nom": "Oracle Certified Professional Java SE 17",
            "organisme": "Oracle",
            "url": "https://education.oracle.com/java-se-17-developer/pexam_1Z0-829",
            "duree_preparation": "4 mois",
            "format": "50 questions, 90 minutes, score minimum 68%",
        },
    },

    "React": {
        "description": (
            "React est une bibliothèque JavaScript open source créée par Facebook (Meta) en 2013 "
            "pour construire des interfaces utilisateur. Basé sur le concept de composants "
            "réutilisables et du Virtual DOM, React a révolutionné le développement front-end. "
            "C'est aujourd'hui la bibliothèque UI la plus utilisée au monde."
        ),
        "marche_travail": (
            "React est la compétence front-end la plus demandée sur le marché. "
            "Un développeur React junior gagne 35 000 € à 45 000 €. "
            "Un senior React peut atteindre 65 000 € à 85 000 €. "
            "Le combo React + TypeScript + Next.js est particulièrement valorisé."
        ),
        "chapitres": [
            {
                "titre": "Composants, JSX et Props",
                "duree_heures": 8,
                "objectifs": [
                    "Comprendre le Virtual DOM et la réconciliation",
                    "Créer des composants fonctionnels avec JSX",
                    "Passer et valider des props avec PropTypes/TypeScript",
                    "Gérer les événements React",
                ],
                "theorie": (
                    "React utilise le Virtual DOM pour optimiser les mises à jour de l'interface.\n\n"
                    "Virtual DOM :\n"
                    "1. État change → React crée un nouveau Virtual DOM\n"
                    "2. Diffing : compare avec l'ancien Virtual DOM\n"
                    "3. Reconciliation : applique uniquement les changements nécessaires au vrai DOM\n"
                    "Résultat : performances optimales, mises à jour minimales\n\n"
                    "Composants React :\n"
                    "- Fonctionnels (modern) : function MonComposant(props) { return <JSX/> }\n"
                    "- Classes (legacy) : class MonComposant extends React.Component\n\n"
                    "JSX — JavaScript XML :\n"
                    "- Extension syntaxique de JavaScript\n"
                    "- Transformé en React.createElement() par Babel\n"
                    "- class → className (car class est un mot réservé JS)\n"
                    "- for → htmlFor\n"
                    "- Expressions JS dans {}\n"
                    "- Un seul élément racine (ou <Fragment> / <>)\n\n"
                    "Props :\n"
                    "- Passées de parent vers enfant (unidirectionnel)\n"
                    "- Immuables dans le composant enfant\n"
                    "- Peuvent être n'importe quelle valeur JS"
                ),
                "code_exemples": [
                    {
                        "titre": "Composant complet avec props",
                        "code": (
                            "import React from 'react';\n"
                            "import PropTypes from 'prop-types';\n\n"
                            "// Composant Badge\n"
                            "const Badge = ({ texte, couleur = 'bleu', taille = 'normal' }) => {\n"
                            "  const styles = {\n"
                            "    bleu: 'bg-blue-100 text-blue-800',\n"
                            "    vert: 'bg-green-100 text-green-800',\n"
                            "    rouge: 'bg-red-100 text-red-800',\n"
                            "  };\n"
                            "  const tailles = {\n"
                            "    petit: 'text-xs px-2 py-0.5',\n"
                            "    normal: 'text-sm px-3 py-1',\n"
                            "    grand: 'text-base px-4 py-2',\n"
                            "  };\n"
                            "  return (\n"
                            "    <span className={`rounded-full font-medium ${styles[couleur]} ${tailles[taille]}`}>\n"
                            "      {texte}\n"
                            "    </span>\n"
                            "  );\n"
                            "};\n\n"
                            "Badge.propTypes = {\n"
                            "  texte: PropTypes.string.isRequired,\n"
                            "  couleur: PropTypes.oneOf(['bleu', 'vert', 'rouge']),\n"
                            "  taille: PropTypes.oneOf(['petit', 'normal', 'grand']),\n"
                            "};\n\n"
                            "// Composant CarteFormation\n"
                            "const CarteFormation = ({ formation, onInscription }) => {\n"
                            "  const { titre, description, niveau, duree, tags, places } = formation;\n\n"
                            "  return (\n"
                            "    <div className=\"border rounded-xl p-6 shadow-sm hover:shadow-md transition-shadow\">\n"
                            "      <div className=\"flex justify-between items-start mb-3\">\n"
                            "        <h3 className=\"text-xl font-bold text-gray-800\">{titre}</h3>\n"
                            "        <Badge texte={niveau} couleur={niveau === 'avancé' ? 'rouge' : 'bleu'} />\n"
                            "      </div>\n"
                            "      <p className=\"text-gray-600 mb-4\">{description}</p>\n"
                            "      <div className=\"flex gap-2 mb-4\">\n"
                            "        {tags.map(tag => (\n"
                            "          <Badge key={tag} texte={tag} taille=\"petit\" couleur=\"vert\" />\n"
                            "        ))}\n"
                            "      </div>\n"
                            "      <div className=\"flex justify-between items-center\">\n"
                            "        <span className=\"text-sm text-gray-500\">⏱ {duree}</span>\n"
                            "        <button\n"
                            "          onClick={() => onInscription(formation)}\n"
                            "          disabled={places === 0}\n"
                            "          className=\"bg-blue-600 text-white px-4 py-2 rounded-lg\n"
                            "                     hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed\"\n"
                            "        >\n"
                            "          {places > 0 ? `S'inscrire (${places} places)` : 'Complet'}\n"
                            "        </button>\n"
                            "      </div>\n"
                            "    </div>\n"
                            "  );\n"
                            "};\n\n"
                            "export default CarteFormation;"
                        ),
                    },
                ],
                "exercices": [
                    {
                        "titre": "Dashboard de formations avec filtres",
                        "niveau": "intermediaire",
                        "duree_minutes": 90,
                        "enonce": (
                            "Créez un dashboard React de formations avec :\n"
                            "1. Liste de formations (données mockées)\n"
                            "2. Filtres : par niveau, durée, tags (multi-select)\n"
                            "3. Barre de recherche avec debounce (300ms)\n"
                            "4. Tri par titre, durée, popularité\n"
                            "5. Pagination (10 par page)\n"
                            "6. Composants : Header, FilterBar, FormationGrid, FormationCard, Pagination"
                        ),
                        "solution": (
                            "import { useState, useMemo, useCallback } from 'react';\n"
                            "import { useDebounce } from './hooks/useDebounce';\n\n"
                            "// Hook personnalisé debounce\n"
                            "function useDebounce(value, delay) {\n"
                            "  const [debouncedValue, setDebouncedValue] = useState(value);\n"
                            "  useEffect(() => {\n"
                            "    const timer = setTimeout(() => setDebouncedValue(value), delay);\n"
                            "    return () => clearTimeout(timer);\n"
                            "  }, [value, delay]);\n"
                            "  return debouncedValue;\n"
                            "}\n\n"
                            "function Dashboard({ formations }) {\n"
                            "  const [recherche, setRecherche] = useState('');\n"
                            "  const [niveauFiltre, setNiveauFiltre] = useState('tous');\n"
                            "  const [tri, setTri] = useState('titre');\n"
                            "  const [page, setPage] = useState(1);\n"
                            "  const PAR_PAGE = 10;\n"
                            "  const rechercheDebounced = useDebounce(recherche, 300);\n\n"
                            "  const formationsFiltrees = useMemo(() => {\n"
                            "    return formations\n"
                            "      .filter(f => {\n"
                            "        const matchRecherche = f.titre.toLowerCase()\n"
                            "          .includes(rechercheDebounced.toLowerCase());\n"
                            "        const matchNiveau = niveauFiltre === 'tous' || f.niveau === niveauFiltre;\n"
                            "        return matchRecherche && matchNiveau;\n"
                            "      })\n"
                            "      .sort((a, b) => {\n"
                            "        if (tri === 'titre') return a.titre.localeCompare(b.titre);\n"
                            "        if (tri === 'duree') return a.dureeJours - b.dureeJours;\n"
                            "        return b.inscrits - a.inscrits;\n"
                            "      });\n"
                            "  }, [formations, rechercheDebounced, niveauFiltre, tri]);\n\n"
                            "  const totalPages = Math.ceil(formationsFiltrees.length / PAR_PAGE);\n"
                            "  const formationsPage = formationsFiltrees.slice(\n"
                            "    (page - 1) * PAR_PAGE, page * PAR_PAGE\n"
                            "  );\n\n"
                            "  return (\n"
                            "    <div className='container mx-auto p-6'>\n"
                            "      <input value={recherche} onChange={e => { setRecherche(e.target.value); setPage(1); }}\n"
                            "             placeholder='Rechercher une formation...' />\n"
                            "      <select value={niveauFiltre} onChange={e => setNiveauFiltre(e.target.value)}>\n"
                            "        <option value='tous'>Tous niveaux</option>\n"
                            "        <option value='débutant'>Débutant</option>\n"
                            "        <option value='intermédiaire'>Intermédiaire</option>\n"
                            "        <option value='avancé'>Avancé</option>\n"
                            "      </select>\n"
                            "      <div className='grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4'>\n"
                            "        {formationsPage.map(f => <CarteFormation key={f.id} formation={f} />)}\n"
                            "      </div>\n"
                            "    </div>\n"
                            "  );\n"
                            "}"
                        ),
                        "points_apprentissage": [
                            "useMemo pour optimiser les calculs",
                            "Hook personnalisé useDebounce",
                            "Filtrage et tri de données",
                            "Pagination côté client",
                            "Contrôle des effets de bord",
                        ],
                    },
                ],
                "erreurs_frequentes": [
                    {
                        "erreur": "Re-render infini avec useEffect",
                        "cause": "Dépendances manquantes ou objet/tableau créé à chaque render",
                        "solution": "Stabiliser les dépendances avec useMemo/useCallback",
                        "exemple_mauvais": "useEffect(() => { fetch(options) }, [options]); // options recréé à chaque render",
                        "exemple_bon": "const stableOptions = useMemo(() => ({...}), [dep1]); useEffect(() => { fetch(stableOptions) }, [stableOptions]);",
                    },
                ],
                "bonnes_pratiques": [
                    "Un composant = une responsabilité (Single Responsibility)",
                    "Utiliser TypeScript pour la sûreté des types",
                    "Mémoriser les calculs coûteux avec useMemo",
                    "Éviter la prop drilling avec Context ou Zustand",
                    "Tester avec React Testing Library (tester le comportement, pas l'implémentation)",
                ],
                "quiz": [
                    {
                        "question": "Quelle est la différence entre useCallback et useMemo ?",
                        "reponse": "useCallback mémorise une fonction (retourne la même référence si les dépendances n'ont pas changé). useMemo mémorise le résultat d'un calcul. useCallback(fn, deps) équivaut à useMemo(() => fn, deps). Utilisez useCallback pour éviter de recréer des handlers passés en props.",
                        "difficulte": "intermediaire",
                    },
                ],
            },
        ],
        "projet_final": {
            "titre": "Plateforme E-learning Full Stack",
            "description": (
                "Application React complète avec Next.js 14, TypeScript, TailwindCSS, "
                "authentification NextAuth, base de données Prisma/PostgreSQL."
            ),
            "fonctionnalites": [
                "Pages publiques et espace apprenant sécurisé",
                "Lecteur vidéo personnalisé avec progression",
                "Quiz interactifs avec correction immédiate",
                "Tableau de bord apprenant (progression, certificats)",
                "Système de commentaires et forum",
                "Paiement Stripe pour les formations payantes",
                "PWA (Progressive Web App) avec mode hors-ligne",
            ],
            "technologies": ["Next.js 14", "TypeScript", "TailwindCSS", "Prisma", "PostgreSQL", "Stripe"],
            "duree_estimee": "4 semaines",
        },
        "certification": {
            "nom": "Meta React Developer Certificate",
            "organisme": "Meta via Coursera",
            "url": "https://www.coursera.org/professional-certificates/meta-react-native",
            "duree_preparation": "2 mois",
            "format": "Projets pratiques + examen final",
        },
    },

    "SQL": {
        "description": (
            "SQL (Structured Query Language) est le langage standard pour interagir "
            "avec les bases de données relationnelles. Créé dans les années 1970 par IBM, "
            "il est aujourd'hui supporté par tous les SGBD majeurs : PostgreSQL, MySQL, "
            "Oracle, SQL Server, SQLite. La maîtrise du SQL est indispensable pour "
            "les développeurs, data analysts et data scientists."
        ),
        "marche_travail": (
            "SQL est une compétence transversale exigée dans presque tous les postes tech. "
            "Les Data Analysts SQL gagnent 35 000 € à 55 000 €. "
            "Les DBA (Database Administrators) 45 000 € à 75 000 €. "
            "Les Data Engineers maîtrisant SQL avancé peuvent dépasser 80 000 €."
        ),
        "chapitres": [
            {
                "titre": "Requêtes de Base et Filtrage",
                "duree_heures": 6,
                "objectifs": [
                    "Écrire des requêtes SELECT complètes",
                    "Filtrer avec WHERE, LIKE, IN, BETWEEN, IS NULL",
                    "Trier avec ORDER BY et limiter avec LIMIT/OFFSET",
                    "Comprendre les types de données SQL",
                ],
                "theorie": (
                    "SQL est divisé en plusieurs sous-langages :\n"
                    "DDL (Data Definition Language) : CREATE, ALTER, DROP\n"
                    "DML (Data Manipulation Language) : SELECT, INSERT, UPDATE, DELETE\n"
                    "DCL (Data Control Language) : GRANT, REVOKE\n"
                    "TCL (Transaction Control Language) : COMMIT, ROLLBACK, SAVEPOINT\n\n"
                    "Anatomie d'une requête SELECT complète :\n"
                    "SELECT colonnes\n"
                    "FROM table\n"
                    "WHERE condition\n"
                    "GROUP BY colonne\n"
                    "HAVING condition_agregat\n"
                    "ORDER BY colonne [ASC|DESC]\n"
                    "LIMIT n OFFSET m;\n\n"
                    "Ordre d'exécution (différent de l'ordre d'écriture) :\n"
                    "1. FROM + JOIN\n"
                    "2. WHERE\n"
                    "3. GROUP BY\n"
                    "4. HAVING\n"
                    "5. SELECT\n"
                    "6. ORDER BY\n"
                    "7. LIMIT/OFFSET"
                ),
                "code_exemples": [
                    {
                        "titre": "Requêtes SELECT avancées",
                        "code": (
                            "-- Base : table employes(id, nom, prenom, service, salaire, date_embauche)\n\n"
                            "-- Sélection basique\n"
                            "SELECT nom, prenom, salaire\n"
                            "FROM employes\n"
                            "WHERE service = 'Informatique'\n"
                            "  AND salaire > 40000\n"
                            "ORDER BY salaire DESC\n"
                            "LIMIT 10;\n\n"
                            "-- Filtres avancés\n"
                            "SELECT *\n"
                            "FROM employes\n"
                            "WHERE nom LIKE 'Du%'           -- commence par 'Du'\n"
                            "  AND service IN ('RH', 'IT', 'Finance')\n"
                            "  AND salaire BETWEEN 35000 AND 60000\n"
                            "  AND date_embauche >= '2020-01-01';\n\n"
                            "-- Colonnes calculées et alias\n"
                            "SELECT\n"
                            "    nom || ' ' || prenom AS nom_complet,\n"
                            "    salaire,\n"
                            "    salaire * 12 AS salaire_annuel,\n"
                            "    ROUND(salaire * 0.25, 2) AS impot_estime,\n"
                            "    EXTRACT(YEAR FROM CURRENT_DATE) - EXTRACT(YEAR FROM date_embauche)\n"
                            "        AS annees_anciennete\n"
                            "FROM employes\n"
                            "ORDER BY salaire_annuel DESC;\n\n"
                            "-- Pagination\n"
                            "SELECT id, nom, prenom\n"
                            "FROM employes\n"
                            "ORDER BY nom\n"
                            "LIMIT 20 OFFSET 40;  -- page 3 (0-indexé, 20 par page)"
                        ),
                    },
                    {
                        "titre": "Agrégations et GROUP BY",
                        "code": (
                            "-- Fonctions d'agrégation\n"
                            "SELECT\n"
                            "    service,\n"
                            "    COUNT(*) AS nb_employes,\n"
                            "    MIN(salaire) AS salaire_min,\n"
                            "    MAX(salaire) AS salaire_max,\n"
                            "    AVG(salaire) AS salaire_moyen,\n"
                            "    SUM(salaire) AS masse_salariale,\n"
                            "    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY salaire)\n"
                            "        AS salaire_median\n"
                            "FROM employes\n"
                            "GROUP BY service\n"
                            "HAVING COUNT(*) >= 5             -- seulement les services avec 5+ employés\n"
                            "   AND AVG(salaire) > 40000      -- et salaire moyen > 40k\n"
                            "ORDER BY masse_salariale DESC;\n\n"
                            "-- GROUPING SETS pour rapports multi-dimensions\n"
                            "SELECT service, EXTRACT(YEAR FROM date_embauche) AS annee, COUNT(*)\n"
                            "FROM employes\n"
                            "GROUP BY GROUPING SETS (\n"
                            "    (service),               -- total par service\n"
                            "    (annee),                 -- total par année\n"
                            "    (service, annee),        -- croisement\n"
                            "    ()                       -- total général\n"
                            ");"
                        ),
                    },
                ],
                "exercices": [
                    {
                        "titre": "Analyse des ventes e-commerce",
                        "niveau": "intermediaire",
                        "duree_minutes": 60,
                        "enonce": (
                            "Avec les tables : clients(id,nom,ville,date_inscription), "
                            "commandes(id,client_id,date,total,statut), "
                            "produits(id,nom,categorie,prix), "
                            "lignes_commande(commande_id,produit_id,quantite,prix_unitaire)\n\n"
                            "Écrire des requêtes pour :\n"
                            "1. Top 10 clients par CA total des 6 derniers mois\n"
                            "2. Produits les plus vendus par catégorie (quantité et CA)\n"
                            "3. Taux de conversion : % commandes livrées vs total\n"
                            "4. Panier moyen par ville et mois\n"
                            "5. Clients inactifs depuis > 90 jours avec leur dernier achat"
                        ),
                        "solution": (
                            "-- 1. Top 10 clients par CA (6 derniers mois)\n"
                            "SELECT\n"
                            "    c.nom,\n"
                            "    COUNT(co.id) AS nb_commandes,\n"
                            "    ROUND(SUM(co.total), 2) AS ca_total\n"
                            "FROM clients c\n"
                            "JOIN commandes co ON c.id = co.client_id\n"
                            "WHERE co.date >= CURRENT_DATE - INTERVAL '6 months'\n"
                            "  AND co.statut = 'livree'\n"
                            "GROUP BY c.id, c.nom\n"
                            "ORDER BY ca_total DESC\n"
                            "LIMIT 10;\n\n"
                            "-- 2. Produits par catégorie\n"
                            "SELECT\n"
                            "    p.categorie,\n"
                            "    p.nom,\n"
                            "    SUM(lc.quantite) AS quantite_vendue,\n"
                            "    ROUND(SUM(lc.quantite * lc.prix_unitaire), 2) AS ca,\n"
                            "    RANK() OVER (PARTITION BY p.categorie\n"
                            "                 ORDER BY SUM(lc.quantite) DESC) AS rang\n"
                            "FROM produits p\n"
                            "JOIN lignes_commande lc ON p.id = lc.produit_id\n"
                            "JOIN commandes co ON lc.commande_id = co.id\n"
                            "GROUP BY p.categorie, p.id, p.nom\n"
                            "ORDER BY p.categorie, rang;\n\n"
                            "-- 5. Clients inactifs > 90 jours\n"
                            "SELECT\n"
                            "    c.nom,\n"
                            "    c.email,\n"
                            "    MAX(co.date) AS derniere_commande,\n"
                            "    CURRENT_DATE - MAX(co.date) AS jours_inactif,\n"
                            "    COALESCE(SUM(co.total), 0) AS ca_total_historique\n"
                            "FROM clients c\n"
                            "LEFT JOIN commandes co ON c.id = co.client_id\n"
                            "GROUP BY c.id, c.nom, c.email\n"
                            "HAVING MAX(co.date) < CURRENT_DATE - INTERVAL '90 days'\n"
                            "    OR MAX(co.date) IS NULL\n"
                            "ORDER BY jours_inactif DESC NULLS LAST;"
                        ),
                        "points_apprentissage": [
                            "JOINs multiples (INNER, LEFT)",
                            "Window functions (RANK, ROW_NUMBER)",
                            "Fonctions de date (INTERVAL, CURRENT_DATE)",
                            "HAVING vs WHERE",
                            "COALESCE pour les valeurs NULL",
                        ],
                    },
                ],
                "erreurs_frequentes": [
                    {
                        "erreur": "Utiliser WHERE au lieu de HAVING pour les agrégats",
                        "cause": "WHERE est évalué avant GROUP BY, ne peut pas filtrer les agrégats",
                        "solution": "HAVING filtre après GROUP BY — utiliser pour COUNT, AVG, SUM...",
                        "exemple_mauvais": "SELECT service, COUNT(*) FROM employes WHERE COUNT(*) > 5 GROUP BY service",
                        "exemple_bon": "SELECT service, COUNT(*) FROM employes GROUP BY service HAVING COUNT(*) > 5",
                    },
                ],
                "bonnes_pratiques": [
                    "Utiliser des alias clairs pour améliorer la lisibilité",
                    "Indenter les requêtes longues (SELECT sur une ligne, FROM sur la suivante)",
                    "Créer des index sur les colonnes fréquemment filtrées/jointes",
                    "Éviter SELECT * en production (spécifier les colonnes)",
                    "Utiliser EXPLAIN ANALYZE pour optimiser les requêtes lentes",
                ],
                "quiz": [
                    {
                        "question": "Quelle est la différence entre INNER JOIN, LEFT JOIN et FULL OUTER JOIN ?",
                        "reponse": "INNER JOIN retourne uniquement les lignes qui correspondent dans les deux tables. LEFT JOIN retourne toutes les lignes de la table gauche + les correspondances de la table droite (NULL si pas de correspondance). FULL OUTER JOIN retourne toutes les lignes des deux tables, avec NULL là où il n'y a pas de correspondance.",
                        "difficulte": "intermediaire",
                    },
                ],
            },
        ],
        "projet_final": {
            "titre": "Base de Données de Plateforme E-learning",
            "description": (
                "Concevoir et implémenter une base de données PostgreSQL complète "
                "pour une plateforme e-learning. Modélisation UML, normalisation 3NF, "
                "requêtes analytiques avancées, procédures stockées, triggers."
            ),
            "fonctionnalites": [
                "Modèle de données normalisé (3NF minimum)",
                "Contraintes d'intégrité (FK, CHECK, UNIQUE)",
                "Procédures stockées pour les opérations métier",
                "Triggers pour l'audit trail automatique",
                "Vues matérialisées pour les rapports",
                "Partitionnement pour les grandes tables",
                "Backup et stratégie de recovery",
            ],
            "technologies": ["PostgreSQL", "pgAdmin", "SQLAlchemy", "Alembic"],
            "duree_estimee": "2 semaines",
        },
        "certification": {
            "nom": "PostgreSQL Associate Certification",
            "organisme": "EDB (EnterpriseDB)",
            "url": "https://www.enterprisedb.com/training/postgres-certification",
            "duree_preparation": "2 mois",
            "format": "Examen théorique + pratique",
        },
    },
}

# Sujets génériques pour toujours avoir du contenu
SUJETS_GENERIQUES = [
    "Machine Learning", "Deep Learning", "Docker", "Kubernetes",
    "Angular", "Vue.js", "TypeScript", "Node.js", "Django",
    "FastAPI", "MongoDB", "Redis", "Git", "Linux", "AWS",
]


def generer_contenu_generique(sujet: str) -> dict:
    """Génère un contenu structuré générique pour tout sujet non listé."""
    return {
        "description": f"{sujet} est une technologie moderne et incontournable dans l'industrie. "
                       f"Sa maîtrise ouvre des portes dans de nombreux secteurs et est très demandée par les employeurs.",
        "marche_travail": f"Les professionnels maîtrisant {sujet} sont très recherchés. "
                          f"Les salaires vont de 40 000 € à 80 000 € selon l'expérience.",
        "chapitres": [
            {
                "titre": f"Fondamentaux de {sujet}",
                "duree_heures": 8,
                "objectifs": [
                    f"Comprendre les concepts de base de {sujet}",
                    f"Installer et configurer l'environnement {sujet}",
                    f"Réaliser les premières opérations en {sujet}",
                    f"Comprendre l'écosystème et la communauté {sujet}",
                ],
                "theorie": (
                    f"{sujet} est conçu pour résoudre des problèmes spécifiques de manière efficace. "
                    f"Comprendre ses principes fondamentaux est la clé pour l'utiliser correctement.\n\n"
                    f"Concepts clés :\n"
                    f"- Architecture de base de {sujet}\n"
                    f"- Composants principaux et leur rôle\n"
                    f"- Flux de données et interactions\n"
                    f"- Outils de développement associés\n"
                    f"- Bonnes pratiques de la communauté"
                ),
                "code_exemples": [
                    {
                        "titre": f"Premier exemple {sujet}",
                        "code": f"# Exemple de base en {sujet}\n# Ce code illustre les concepts fondamentaux\n\n# Configuration initiale\nconfig = {{\n    'sujet': '{sujet}',\n    'version': '1.0',\n    'mode': 'production'\n}}\n\n# Initialisation\ndef initialiser(config):\n    print(f\"Initialisation de {{config['sujet']}} v{{config['version']}}\")\n    return True\n\n# Point d'entrée\nif initialiser(config):\n    print(f\"{{config['sujet']}} démarré avec succès !\")",
                    },
                ],
                "exercices": [
                    {
                        "titre": f"Projet starter {sujet}",
                        "niveau": "debutant",
                        "duree_minutes": 60,
                        "enonce": (
                            f"Créez votre premier projet {sujet} qui démontre les concepts de base :\n"
                            f"1. Configurer l'environnement {sujet}\n"
                            f"2. Créer la structure de projet recommandée\n"
                            f"3. Implémenter une fonctionnalité simple\n"
                            f"4. Tester votre implémentation\n"
                            f"5. Documenter votre code"
                        ),
                        "solution": (
                            f"# Solution projet starter {sujet}\n\n"
                            f"class Projet{sujet.replace(' ', '')}:\n"
                            f"    \"\"\"Projet de démonstration {sujet}.\"\"\"\n\n"
                            f"    def __init__(self, nom):\n"
                            f"        self.nom = nom\n"
                            f"        self.config = {{}}\n"
                            f"        self.initialise = False\n\n"
                            f"    def configurer(self, **kwargs):\n"
                            f"        self.config.update(kwargs)\n"
                            f"        self.initialise = True\n"
                            f"        print(f'Projet {{self.nom}} configuré')\n\n"
                            f"    def executer(self):\n"
                            f"        if not self.initialise:\n"
                            f"            raise RuntimeError('Projet non configuré')\n"
                            f"        print(f'Exécution de {{self.nom}} avec {sujet}')\n"
                            f"        return True\n\n"
                            f"# Utilisation\n"
                            f"projet = Projet{sujet.replace(' ', '')}('Mon Premier Projet')\n"
                            f"projet.configurer(mode='dev', debug=True)\n"
                            f"projet.executer()"
                        ),
                        "points_apprentissage": [
                            f"Configuration de {sujet}",
                            "Structure de projet professionnelle",
                            "Tests et validation",
                            "Documentation du code",
                        ],
                    },
                ],
                "erreurs_frequentes": [
                    {
                        "erreur": f"Mauvaise configuration de {sujet}",
                        "cause": "Ne pas lire la documentation officielle",
                        "solution": f"Toujours consulter la documentation officielle de {sujet}",
                        "exemple_mauvais": "Copier une configuration sans la comprendre",
                        "exemple_bon": f"Lire et adapter la configuration selon les besoins du projet {sujet}",
                    },
                ],
                "bonnes_pratiques": [
                    f"Lire la documentation officielle de {sujet}",
                    "Commencer par les exemples simples",
                    "Versionner son code avec Git",
                    "Écrire des tests dès le début",
                    "Participer à la communauté",
                ],
                "quiz": [
                    {
                        "question": f"Qu'est-ce que {sujet} et pourquoi l'utiliser ?",
                        "reponse": f"{sujet} est une technologie permettant de résoudre des problèmes spécifiques de manière efficace. On l'utilise car elle offre performance, fiabilité et une large communauté de support.",
                        "difficulte": "facile",
                    },
                ],
            },
        ],
        "projet_final": {
            "titre": f"Application complète avec {sujet}",
            "description": f"Développez une application professionnelle complète utilisant {sujet} de bout en bout.",
            "fonctionnalites": [
                f"Implémentation complète des fonctionnalités {sujet}",
                "Tests unitaires et d'intégration",
                "Documentation complète",
                "Déploiement en production",
            ],
            "technologies": [sujet, "Git", "Docker"],
            "duree_estimee": "2 semaines",
        },
        "certification": {
            "nom": f"Certification {sujet}",
            "organisme": "Diverses plateformes (Coursera, Udemy, Pluralsight)",
            "url": f"https://www.google.com/search?q={sujet.replace(' ', '+')}+certification",
            "duree_preparation": "2-3 mois",
            "format": "Examen théorique + projets pratiques",
        },
    }


# ══════════════════════════════════════════════════════════════════════
#  GÉNÉRATEUR DE TEXTE DE FORMATION
# ══════════════════════════════════════════════════════════════════════

def generer_texte_formation(sujet: str, niveau: str, duree: int, contenu: dict) -> str:
    """
    Génère le texte complet d'une formation à partir du contenu structuré.
    Ce texte servira de 'completion' dans le dataset de fine-tuning.
    """
    lignes = []

    # En-tête
    lignes.append(f"# FORMATION COMPLÈTE : {sujet.upper()}")
    lignes.append(f"Niveau : {niveau} | Durée : {duree} jours | Généré le : {datetime.now().strftime('%d/%m/%Y')}")
    lignes.append("")

    # Description
    lignes.append("## PRÉSENTATION")
    lignes.append(contenu["description"])
    lignes.append("")
    lignes.append("### Débouchés et marché du travail")
    lignes.append(contenu["marche_travail"])
    lignes.append("")

    # Chapitres
    for i, chap in enumerate(contenu["chapitres"], 1):
        lignes.append(f"## CHAPITRE {i} : {chap['titre'].upper()}")
        lignes.append(f"Durée estimée : {chap['duree_heures']} heures")
        lignes.append("")

        lignes.append("### Objectifs pédagogiques")
        for obj in chap["objectifs"]:
            lignes.append(f"- {obj}")
        lignes.append("")

        lignes.append("### Théorie et concepts")
        lignes.append(chap["theorie"])
        lignes.append("")

        lignes.append("### Exemples de code")
        for ex in chap["code_exemples"]:
            lignes.append(f"#### {ex['titre']}")
            lignes.append("```")
            lignes.append(ex["code"])
            lignes.append("```")
            lignes.append("")

        lignes.append("### Exercices pratiques")
        for j, exo in enumerate(chap["exercices"], 1):
            lignes.append(f"#### Exercice {i}.{j} : {exo['titre']} ({exo['niveau']}, {exo['duree_minutes']} min)")
            lignes.append(f"**Énoncé :** {exo['enonce']}")
            lignes.append("")
            lignes.append("**Solution :**")
            lignes.append("```")
            lignes.append(exo["solution"])
            lignes.append("```")
            lignes.append("")
            lignes.append("**Points d'apprentissage :**")
            for pt in exo["points_apprentissage"]:
                lignes.append(f"- {pt}")
            lignes.append("")

        lignes.append("### Erreurs fréquentes à éviter")
        for err in chap["erreurs_frequentes"]:
            lignes.append(f"**{err['erreur']}**")
            lignes.append(f"- Cause : {err['cause']}")
            lignes.append(f"- Solution : {err['solution']}")
            lignes.append(f"- Exemple incorrecte : {err['exemple_mauvais']}")
            lignes.append(f"- Exemple correct : {err['exemple_bon']}")
            lignes.append("")

        lignes.append("### Bonnes pratiques")
        for bp in chap["bonnes_pratiques"]:
            lignes.append(f"- {bp}")
        lignes.append("")

        lignes.append("### Quiz du chapitre")
        for k, q in enumerate(chap["quiz"], 1):
            lignes.append(f"**Q{k}. {q['question']}** (Difficulté : {q['difficulte']})")
            lignes.append(f"Réponse : {q['reponse']}")
            lignes.append("")

    # Projet final
    pf = contenu["projet_final"]
    lignes.append("## PROJET FINAL")
    lignes.append(f"### {pf['titre']}")
    lignes.append(pf["description"])
    lignes.append("")
    lignes.append("**Fonctionnalités à implémenter :**")
    for f in pf["fonctionnalites"]:
        lignes.append(f"- {f}")
    lignes.append("")
    lignes.append(f"**Technologies :** {', '.join(pf['technologies'])}")
    lignes.append(f"**Durée estimée :** {pf['duree_estimee']}")
    lignes.append("")

    # Certification
    cert = contenu["certification"]
    lignes.append("## CERTIFICATION RECOMMANDÉE")
    lignes.append(f"**{cert['nom']}** — {cert['organisme']}")
    lignes.append(f"- Durée de préparation : {cert['duree_preparation']}")
    lignes.append(f"- Format : {cert['format']}")
    lignes.append(f"- Plus d'infos : {cert['url']}")

    return "\n".join(lignes)


# ══════════════════════════════════════════════════════════════════════
#  PIPELINE PRINCIPAL
# ══════════════════════════════════════════════════════════════════════

NIVEAUX  = ["debutant", "intermediaire", "avance"]
DUREES   = [3, 5, 7, 10, 14]


def main():
    parser = argparse.ArgumentParser(description="Génère le corpus de formations SkillFlow")
    parser.add_argument("--sujets",  nargs="+", default=list(BASE_CONNAISSANCES.keys()),
                        help="Sujets à générer")
    parser.add_argument("--niveaux", nargs="+", default=NIVEAUX)
    parser.add_argument("--durees",  nargs="+", type=int, default=DUREES)
    parser.add_argument("--output",  default="data/00_raw/corpus",
                        help="Dossier de sortie")
    parser.add_argument("--generiques", action="store_true",
                        help="Inclure les sujets génériques")
    args = parser.parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    sujets = args.sujets
    if args.generiques:
        sujets = sujets + SUJETS_GENERIQUES

    corpus = []
    total = len(sujets) * len(args.niveaux) * len(args.durees)
    compteur = 0

    log.info(f"Génération de {total} formations pour {len(sujets)} sujets")
    log.info(f"Sujets : {sujets}")
    log.info(f"Niveaux : {args.niveaux}")
    log.info(f"Durées : {args.durees} jours")

    for sujet, niveau, duree in product(sujets, args.niveaux, args.durees):
        compteur += 1
        log.info(f"[{compteur}/{total}] {sujet} — {niveau} — {duree}j")

        # Récupérer ou générer le contenu
        contenu = BASE_CONNAISSANCES.get(sujet, generer_contenu_generique(sujet))

        # Générer le texte complet
        texte = generer_texte_formation(sujet, niveau, duree, contenu)

        # Sauvegarder en .txt individuel
        nom_fichier = f"formation_{sujet.lower().replace(' ', '_')}_{niveau}_{duree}j.txt"
        chemin_txt = output_dir / nom_fichier
        chemin_txt.write_text(texte, encoding="utf-8")

        # Ajouter au corpus JSON
        corpus.append({
            "id":       f"{sujet.lower().replace(' ', '_')}_{niveau}_{duree}j",
            "sujet":    sujet,
            "niveau":   niveau,
            "duree":    duree,
            "date":     datetime.now().isoformat(),
            "longueur": len(texte),
            "nb_mots":  len(texte.split()),
            "texte":    texte,
            "chapitres": [c["titre"] for c in contenu["chapitres"]],
        })

    # Sauvegarder le corpus complet
    chemin_corpus = output_dir / "corpus_complet.json"
    with open(chemin_corpus, "w", encoding="utf-8") as f:
        json.dump(corpus, f, ensure_ascii=False, indent=2)

    # Stats
    total_mots = sum(e["nb_mots"] for e in corpus)
    log.info(f"""
╔══════════════════════════════════════════════════════════╗
║  CORPUS GÉNÉRÉ AVEC SUCCÈS !                             ║
╠══════════════════════════════════════════════════════════╣
║  Formations générées : {len(corpus):<6}                          ║
║  Total de mots       : {total_mots:<10}                      ║
║  Fichiers .txt       : {output_dir}
║  Corpus JSON         : {chemin_corpus}
╚══════════════════════════════════════════════════════════╝

Prochaine étape :
  python 02_corpus_vers_jsonl.py --input {output_dir}/corpus_complet.json
    """)


if __name__ == "__main__":
    main()