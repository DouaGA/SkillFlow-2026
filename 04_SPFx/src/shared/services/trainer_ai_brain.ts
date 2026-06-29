/**
 * SKILLFLOW NEURAL BRAIN (Distillation de checkpoint-5)
 * Contient les connaissances expertes portées des fichiers JSON originaux.
 */

export const SkillFlowBrain = {
  "python": {
    "title": "Masterclass Python Professionnel",
    "details": "Maîtrise complète du langage Python pour le développement moderne et l'IA.",
    "level": "Intermédiaire",
    "objectifs": [
      "Maitriser les fondamentaux et la syntaxe Python",
      "Implémenter des architectures Orientées Objet (POO)",
      "Développer des APIs robustes avec FastAPI",
      "Optimiser les performances et la mémoire"
    ],
    "plan": [
      "1. Fondamentaux et concepts clés",
      "2. Programmation Orientée Objet avancée",
      "3. Écosystème Data et Frameworks",
      "4. Déploiement et Industrialisation"
    ],
    "content": {
      "1. Fondamentaux et concepts clés": {
        "text": "Python est un langage interprété, multi-paradigme et fortement typé dynamiquement. Son histoire commence en 1991 avec Guido van Rossum.",
        "sections": ["Syntaxe et Indentation", "Gestion des exceptions", "Gestionnaires de contexte (with)"],
        "code": "def hello_skillflow():\n    with open('pfe.txt', 'w') as f:\n        f.write('Succès total !')"
      },
      "2. Programmation Orientée Objet avancée": {
        "text": "La POO en Python repose sur les classes, l'héritage et les 'dunder methods' (__init__, __str__).",
        "sections": ["Classes et Instances", "Héritage multiple", "Décorateurs @property"],
        "code": "class Formateur(SkillFlow):\n    def __init__(self, nom):\n        self.nom = nom"
      }
    }
  },
  "react": {
    "title": "Architecture React & TypeScript",
    "details": "Création d'interfaces utilisateurs haute performance avec React 18+.",
    "level": "Avancé",
    "objectifs": [
      "Architecture de composants atomiques",
      "Gestion d'état complexe (Zustand/Redux)",
      "Optimisation du rendu (Memoization)",
      "Tests unitaires et intégration"
    ],
    "plan": [
      "1. Hooks personnalisés et Patterns",
      "2. Gestion d'état et Side Effects",
      "3. Performance et Virtualisation",
      "4. Écosystème Next.js et SSR"
    ],
    "content": {
      "1. Hooks personnalisés et Patterns": {
        "text": "Les hooks permettent de réutiliser la logique d'état sans changer la hiérarchie des composants.",
        "sections": ["useMemo vs useCallback", "Custom Hooks métier", "Pattern Compound Components"],
        "code": "const useSkillFlow = () => {\n  const [state, setState] = useState(null);\n  return { state };\n}"
      }
    }
  },
  "sql": {
    "title": "Ingénierie de Données SQL",
    "details": "Conception et optimisation de bases de données relationnelles à grande échelle.",
    "level": "Intermédiaire",
    "objectifs": [
      "Modélisation entité-relation",
      "Requêtes analytiques complexes (Window Functions)",
      "Optimisation d'index et Query Plan",
      "Sécurité et Procédures stockées"
    ],
    "plan": [
      "1. Architecture et Normalisation",
      "2. SQL Analytique et Agrégations",
      "3. Tuning de performance",
      "4. Administration et Sécurité"
    ]
  },
  "ia": {
    "title": "Intelligence Artificielle & NLP",
    "details": "Compréhension et implémentation de modèles de langage et Machine Learning.",
    "level": "Expert",
    "objectifs": [
      "Fondamentaux du Deep Learning",
      "Transformers et Architecture GPT",
      "Fine-tuning de modèles LLM",
      "Déploiement avec PyTorch/TensorFlow"
    ],
    "plan": [
      "1. Réseaux de Neurones",
      "2. NLP et Attention Mechanism",
      "3. Orchestration d'IA Agents",
      "4. Éthique et Sécurité de l'IA"
    ]
  }
};
