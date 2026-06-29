#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Quick test - Crée 1 formation enrichie d'exemple
"""

import json
from pathlib import Path

# Exemple de formation enrichie complète
FORMATION_TEST = {
    "titre": "Intelligence Artificielle - Fondamentaux",
    "description": "Formation complète sur les fondamentaux de l'IA moderne",
    "objectifs": [
        "Comprendre les concepts clés de l'IA",
        "Maîtriser les applications pratiques",
        "Appliquer l'IA dans des projets réels",
        "Reconnaître les limitations et éthique de l'IA"
    ],
    "niveau": "Débutant",
    "duree_estimee_heures": 12,
    "domaine": "ia_data",
    "enrichie": True,
    "version_enrichie": "v2",
    "ressources": [
        {"type": "documentation", "url": "https://www.deeplearning.ai/", "titre": "Deep Learning.AI"},
        {"type": "cours", "url": "https://fast.ai/", "titre": "Fast.AI"},
        {"type": "github", "url": "https://github.com/topics/artificial-intelligence", "titre": "GitHub AI Projects"}
    ],
    "chapitres": [
        {
            "titre": "Chapitre 1: Introduction à l'IA",
            "description": "Découvrez ce qu'est l'IA, son histoire et ses applications",
            "sections": [
                {
                    "titre": "Qu'est-ce que l'IA?",
                    "contenu": "L'Intelligence Artificielle (IA) est la simulation de l'intelligence humaine par des systèmes informatiques. Cela inclut l'apprentissage à partir de données, la reconnaissance de motifs, la compréhension du langage naturel et la prise de décision. L'IA moderne repose sur des algorithmes d'apprentissage automatique (machine learning) et des réseaux de neurones profonds (deep learning) qui peuvent traiter des millions de données pour identifier des patterns complexes.",
                    "concepts_clés": [
                        "Intelligence Artificielle: Simulation de l'intelligence humaine par des machines",
                        "Machine Learning: Apprentissage automatique à partir de données",
                        "Deep Learning: Apprentissage utilisant des réseaux de neurones multicouches",
                        "Données: Le carburant de l'IA moderne",
                        "Algorithmes: Les méthodes pour traiter et apprendre à partir des données",
                        "Neural Networks: Structures inspirées du cerveau humain",
                        "Supervised Learning: Apprentissage avec données étiquetées",
                        "Unsupervised Learning: Découverte de patterns sans étiquettes"
                    ],
                    "exemples": [
                        {
                            "titre": "Reconnaissance faciale",
                            "description": "Les systèmes IA actuels peuvent reconnaître les visages avec une précision de 99%. C'est utilisé par Facebook, Apple Face ID, et les systèmes de sécurité aéroportuaire."
                        },
                        {
                            "titre": "Recommandations Netflix",
                            "description": "Netflix utilise l'IA pour analyser vos préférences et recommander des contenus personnalisés. Le moteur d'IA examine des millions de patterns de visionnage."
                        },
                        {
                            "titre": "ChatGPT et GPT-4",
                            "description": "Ces modèles peuvent générer du texte cohérent, répondre à des questions et coder. Ils ont été entraînés sur des milliards de mots."
                        },
                        {
                            "titre": "Diagnostic médical par IA",
                            "description": "L'IA peut détecter les cancers sur les images IRM avec une précision similaire ou supérieure aux radiologues."
                        },
                        {
                            "titre": "Voitures autonomes",
                            "description": "Tesla, Waymo et autres utilisent l'IA pour la perception, la décision et la conduite autonome."
                        }
                    ],
                    "cas_d_usage": [
                        "E-commerce: Recommandations de produits personnalisées augmentant les ventes de 20-30%",
                        "Santé: Diagnostic assisté augmentant la précision et réduisant les délais d'attente",
                        "Finance: Détection de fraude en temps réel protégeant billions de dollars",
                        "Manufacturing: Maintenance prédictive réduisant les temps d'arrêt de 50%"
                    ],
                    "pieges_courants": [
                        "Croire que l'IA est magique: C'est juste des math et des données",
                        "Sous-estimer l'importance de la qualité des données",
                        "Oublier que l'IA hérite les biais des données d'entraînement",
                        "Ignorer l'éthique et la responsabilité dans les systèmes IA",
                        "Attendre des résultats sans assez de données d'entraînement"
                    ],
                    "bonnes_pratiques": [
                        "Commencer simple avant de compliquer: linéaire avant neural",
                        "Toujours valider avec des données de test indépendantes",
                        "Documenter les décisions et les limitations du modèle",
                        "Maintenir la transparence avec les utilisateurs",
                        "Mettre à jour régulièrement les modèles avec nouvelles données"
                    ],
                    "points_clés": [
                        "L'IA n'est pas nouvelle mais les capacités ont explosé avec le deep learning",
                        "Les données de qualité sont plus importantes que les algorithmes complexes",
                        "L'IA amplifie à la fois les bonnes et les mauvaises décisions",
                        "La compréhension des limitations est essentielle",
                        "L'IA et l'humain ensemble donnent de meilleurs résultats"
                    ]
                },
                {
                    "titre": "Histoire et évolution de l'IA",
                    "contenu": "L'IA a une histoire riche qui remonte aux années 1950. Le voyage a commencé avec le test de Turing en 1950, proposant que si une machine pouvait converser de manière indistinguishable d'un humain, elle serait intelligente. Les premières décennies ont vu des optimismes exagérés ('AI est juste au coin de la rue') suivis de 'hivers IA' quand les attentes n'étaient pas satisfaites. La révolution moderne a commencé avec le deep learning vers 2012 avec AlexNet gagnant ImageNet, suivi par la vague des transformers avec BERT et Attention is All You Need en 2017.",
                    "concepts_clés": [
                        "Test de Turing: Critère de l'intelligence artificielle par Turing",
                        "Hiver IA: Périodes où l'IA était less hyped par manque de progrès",
                        "Boom du Machine Learning: 2010-2012 avec emergence du deep learning",
                        "ImageNet Challenge: Benchmark qui a transformé la vision par ordinateur",
                        "Transformers: Architecture révolutionnaire pour le traitement du langage",
                        "Era du Deep Learning: 2012-aujourd'hui avec réseaux profonds"
                    ],
                    "exemples": [
                        {"titre": "1997 - Deep Blue", "description": "IBM Deep Blue bat Kasparov au échecs, montrant que les machines pouvaient battre les humains au jeu complexe"},
                        {"titre": "2011 - IBM Watson", "description": "Watson gagne Jeopardy! en traitant le langage naturel complexe et l'ambiguïté"},
                        {"titre": "2012 - AlexNet", "description": "Révolutionne la vision par ordinateur avec un réseau neuronal profond, baissant les erreurs de 26% à 15%"},
                        {"titre": "2016 - AlphaGo", "description": "DeepMind AlphaGo bat le champion Go Lee Sedol, considéré plus complexe que les échecs"}
                    ],
                    "cas_d_usage": [
                        "Comprendre d'où on vient pour prédire où on va dans l'IA",
                        "Apprendre des erreurs passées (hivers IA) pour éviter l'overhype"
                    ],
                    "pieges_courants": [
                        "Penser que l'IA d'aujourd'hui a la conscience",
                        "Croire que l'IA singularité est imminente sans preuve"
                    ],
                    "bonnes_pratiques": [
                        "Rester skeptique des claims trop optimistes sur l'IA",
                        "Apprendre l'histoire pour comprendre les cycles de l'IA"
                    ],
                    "points_clés": [
                        "L'IA a cyclé entre hype et déception plusieurs fois",
                        "2012 marque vraiment le début de l'IA moderne avec le deep learning",
                        "Chaque avancée majeure a demandé: données + algorithmes + puissance de calcul"
                    ]
                }
            ]
        },
        {
            "titre": "Chapitre 2: Machine Learning Fondamentaux",
            "description": "Les bases du machine learning et comment les modèles apprennent",
            "sections": [
                {
                    "titre": "Apprentissage supervisé vs non-supervisé",
                    "contenu": "Le machine learning se divise en deux catégories principales. L'apprentissage supervisé utilise des données étiquetées - nous savons la réponse correcte pour chaque exemple. Par exemple, si nous voulons construire un classifier de spam email, nous avons besoin d'exemples de mails avec labels 'spam' ou 'non-spam'. L'apprentissage non-supervisé cherche à trouver des patterns dans les données sans labels. Par exemple, clustering pour grouper les clients similaires.",
                    "concepts_clés": [
                        "Apprentissage Supervisé: Apprendre à partir de données étiquetées",
                        "Apprentissage Non-Supervisé: Découvrir des patterns sans labels",
                        "Classification: Prédire une catégorie (spam/pas spam)",
                        "Régression: Prédire un nombre continu (prix, température)",
                        "Clustering: Grouper données similaires ensemble",
                        "Overfitting: Mémoriser au lieu d'apprendre les patterns généralisables",
                        "Underfitting: Modèle trop simple pour capturer les patterns",
                        "Validation croisée: Tester la performance sur données indépendantes"
                    ],
                    "exemples": [
                        {"titre": "Classification d'emails", "description": "Spam detector utilisant classification supervisée sur des millions de mails étiquetés"},
                        {"titre": "Prédiction de prix immobilier", "description": "Régression utilisant des features comme la location, taille, pour prédire le prix"},
                        {"titre": "Segmentation client", "description": "Clustering non-supervisé pour grouper les clients par comportement d'achat"}
                    ],
                    "cas_d_usage": [
                        "Modèles supervisés: Quand vous avez besoin de prédictions précises et avez des labels",
                        "Modèles non-supervisés: Quand vous explorez des données ou cherchez des patterns inconnus"
                    ],
                    "pieges_courants": [
                        "Utiliser les mêmes données pour entraîner ET valider (data leakage)",
                        "Oublier que les modèles amplifient les biais dans les données d'entraînement"
                    ],
                    "bonnes_pratiques": [
                        "Toujours splitez vos données: entraînement (70%), validation (15%), test (15%)",
                        "Utilisez la validation croisée pour une estimation plus robuste"
                    ],
                    "points_clés": [
                        "Supervisé = avez les réponses correctes",
                        "Non-supervisé = découvrez les patterns vous-même",
                        "La qualité de vos données dépasse la complexité du modèle",
                        "Toujours valider sur des données jamais vues par le modèle"
                    ]
                }
            ]
        }
    ]
}

if __name__ == "__main__":
    output_dir = Path("data/dataset_skillflow/formations_enriched/ia_data")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = output_dir / "formation_ia_fondamentaux_enriched.json"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(FORMATION_TEST, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Formation test créée: {output_file}")
    print(f"📊 Chapitre: {len(FORMATION_TEST['chapitres'])}")
    print(f"📄 Sections: {sum(len(c.get('sections', [])) for c in FORMATION_TEST['chapitres'])}")
    print(f"\n🚀 Relancez Streamlit pour voir la formation dans l'onglet '📚 Formations Enrichies'")
