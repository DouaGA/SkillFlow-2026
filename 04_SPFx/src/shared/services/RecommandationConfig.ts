/**
 * RecommandationConfig.ts
 * Configuration centralisée pour l'algorithme de recommandation
 * 
 * Modifiez ces valeurs pour ajuster le comportement du système
 */

export interface IRecommandationConfig {
  // Poids des trois scores (doivent totaliser 1.0)
  weights: {
    contentBased: number;      // Similarité cosinus (gaps matching)
    popularity: number;        // Popularité (note × followers)
    collaborative: number;     // Collaboratif (collègues similaires)
  };

  // Seuils de priorité
  thresholds: {
    haute: number;             // ≥ ce seuil = priorité haute
    moyenne: number;           // ≥ ce seuil = priorité moyenne
    basse: number;             // Reste = priorité basse
  };

  // Paramètres d'affichage
  display: {
    topN: number;              // Nombre de recommandations par défaut
    showGaps: boolean;          // Afficher les gaps identifiés
    animateScores: boolean;     // Animer les barres de score
  };

  // Filtrage des formations
  filtering: {
    minNiveauSimilarite: number;      // Doit avoir au moins X% de match
    minNiveauExperience: 'Junior' | 'Confirmé' | 'Senior'; // Niveau min requis
    excludeAlreadyTaken: boolean;     // Exclure les formations déjà suivies?
  };

  // Caching
  cache: {
    enabled: boolean;           // Activer le cache en mémoire
    ttlSeconds: number;         // Durée de vie du cache (secondes)
  };

  // Logging
  logging: {
    debug: boolean;             // Activer les logs détaillés
    trackMetrics: boolean;      // Tracker les métriques utilisateur
  };
}

/**
 * Configuration par défaut — Optimisée pour SkillFlow
 * 
 * Ces valeurs sont basées sur la cours DataCamp :
 * "Recommender Systems in Python" - Chapitre 4 : Hybrid Approaches
 */
export const DEFAULT_CONFIG: IRecommandationConfig = {
  // Poids des scores (DataCamp recommande 50/30/20 pour hybrid)
  weights: {
    contentBased: 0.5,         // ← 50% (principal signal)
    popularity: 0.3,           // ← 30% (qualité validée)
    collaborative: 0.2         // ← 20% (signal social)
  },

  // Seuils de priorité
  // ✓ Haute : Formation très pertinente (≥60%)
  // ✓ Moyenne : Formation pertinente (≥35%)
  // ✓ Basse : Formation optionnelle (<35%)
  thresholds: {
    haute: 0.60,               // ← Score ≥ 60% = HAUTE
    moyenne: 0.35,             // ← Score ≥ 35% = MOYENNE
    basse: 0.0                 // ← Score < 35% = BASSE
  },

  // Affichage
  display: {
    topN: 5,                   // ← Afficher top 5 par défaut
    showGaps: true,            // ← Montrer les gaps identifiés
    animateScores: true        // ← Animer les barres pour UX
  },

  // Filtrage
  filtering: {
    minNiveauSimilarite: 0.15, // ← Minimum 15% de match
    minNiveauExperience: 'Junior', // ← Pas de restriction niveau
    excludeAlreadyTaken: true  // ← Ne pas recommander formations déjà suivies
  },

  // Cache
  cache: {
    enabled: true,             // ← Activer cache (performance)
    ttlSeconds: 3600           // ← 1 heure TTL
  },

  // Logging
  logging: {
    debug: false,              // ← À true pour debug
    trackMetrics: true         // ← Tracker utilisation
  }
};

/**
 * Configuration optimisée pour PERFORMANCE
 * À utiliser si vous avez beaucoup d'utilisateurs (> 500)
 */
export const PERFORMANCE_CONFIG: IRecommandationConfig = {
  weights: {
    contentBased: 0.5,
    popularity: 0.3,
    collaborative: 0.2
  },
  thresholds: {
    haute: 0.65,               // Seuil plus élevé = moins de recommandations
    moyenne: 0.40,
    basse: 0.0
  },
  display: {
    topN: 3,                   // Moins de recommandations (plus rapide)
    showGaps: false,           // Pas de calcul gaps additionnel
    animateScores: false       // Pas d'animation (plus rapide)
  },
  filtering: {
    minNiveauSimilarite: 0.25, // Plus strict
    minNiveauExperience: 'Junior',
    excludeAlreadyTaken: true
  },
  cache: {
    enabled: true,
    ttlSeconds: 7200           // 2 heures (cache plus long)
  },
  logging: {
    debug: false,
    trackMetrics: false
  }
};

/**
 * Configuration pour RECOMMANDATIONS AGRESSIVES
 * À utiliser pour encourager l'apprentissage continu
 */
export const AGGRESSIVE_CONFIG: IRecommandationConfig = {
  weights: {
    contentBased: 0.6,         // ← Plus de poids au contenu pertinent
    popularity: 0.25,
    collaborative: 0.15
  },
  thresholds: {
    haute: 0.50,               // Seuil plus bas = plus de "haute priorité"
    moyenne: 0.25,
    basse: 0.0
  },
  display: {
    topN: 10,                  // Plus de recommandations
    showGaps: true,
    animateScores: true
  },
  filtering: {
    minNiveauSimilarite: 0.10, // Moins strict
    minNiveauExperience: 'Junior',
    excludeAlreadyTaken: false // ← Recommander même formations suivies
  },
  cache: {
    enabled: true,
    ttlSeconds: 1800           // 30 minutes (cache court)
  },
  logging: {
    debug: true,               // Debug activé
    trackMetrics: true
  }
};

/**
 * Configuration pour RECOMMANDATIONS PRUDENTES
 * À utiliser pour des départements très spécialisés
 */
export const CONSERVATIVE_CONFIG: IRecommandationConfig = {
  weights: {
    contentBased: 0.7,         // ← 70% au contenu (très strict)
    popularity: 0.2,
    collaborative: 0.1
  },
  thresholds: {
    haute: 0.75,               // Très exigeant
    moyenne: 0.50,
    basse: 0.0
  },
  display: {
    topN: 3,
    showGaps: true,
    animateScores: false
  },
  filtering: {
    minNiveauSimilarite: 0.40, // Très strict
    minNiveauExperience: 'Confirmé', // Minimum confirmé
    excludeAlreadyTaken: true
  },
  cache: {
    enabled: true,
    ttlSeconds: 10800          // 3 heures
  },
  logging: {
    debug: false,
    trackMetrics: true
  }
};

/**
 * Configuration pour MODE DEBUG
 * À utiliser pendant développement et tests
 */
export const DEBUG_CONFIG: IRecommandationConfig = {
  weights: {
    contentBased: 0.5,
    popularity: 0.3,
    collaborative: 0.2
  },
  thresholds: {
    haute: 0.60,
    moyenne: 0.35,
    basse: 0.0
  },
  display: {
    topN: 10,
    showGaps: true,
    animateScores: true
  },
  filtering: {
    minNiveauSimilarite: 0.0,  // Aucune restriction
    minNiveauExperience: 'Junior',
    excludeAlreadyTaken: false
  },
  cache: {
    enabled: false,            // Pas de cache (toujours data frais)
    ttlSeconds: 0
  },
  logging: {
    debug: true,               // ← Logs complets
    trackMetrics: true
  }
};

/**
 * Sélectionner la configuration active
 */
export function getConfig(env: 'development' | 'production' | 'aggressive' | 'conservative' = 'production'): IRecommandationConfig {
  const configs: Record<string, IRecommandationConfig> = {
    development: DEBUG_CONFIG,
    production: DEFAULT_CONFIG,
    aggressive: AGGRESSIVE_CONFIG,
    conservative: CONSERVATIVE_CONFIG
  };

  const selected = configs[env] || DEFAULT_CONFIG;

  // Valider les poids
  const totalWeight = selected.weights.contentBased + selected.weights.popularity + selected.weights.collaborative;
  if (Math.abs(totalWeight - 1.0) > 0.01) {
    console.warn(`⚠️  Attention: Les poids ne totalisent pas 1.0 (${totalWeight}). Ils seront normalisés.`);
    const factor = 1.0 / totalWeight;
    selected.weights.contentBased *= factor;
    selected.weights.popularity *= factor;
    selected.weights.collaborative *= factor;
  }

  // Valider les seuils
  if (selected.thresholds.haute <= selected.thresholds.moyenne) {
    console.warn('⚠️  Attention: Seuil haute <= seuil moyenne');
  }

  return selected;
}

/**
 * Utilisation dans RecommandationService.ts
 * 
 * import { getConfig } from './RecommandationConfig';
 * 
 * const config = getConfig('production');
 * const scoreTotal = 
 *   (scoreGap * config.weights.contentBased) +
 *   (scorePopul * config.weights.popularity) +
 *   (scoreCollab * config.weights.collaborative);
 */

/**
 * Résumé des profils de configuration
 * 
 * │ Profil        │ Contenu │ Popularité │ Collab │ Priorité │ Use Case                          │
 * ├───────────────┼─────────┼────────────┼────────┼──────────┼──────────────────────────────────┤
 * │ DEFAULT ✓     │  50%    │    30%     │  20%   │ Équilibr │ Plupart des cas                   │
 * │ PERFORMANCE   │  50%    │    30%     │  20%   │ Élevée   │ 500+ utilisateurs                 │
 * │ AGGRESSIVE    │  60%    │    25%     │  15%   │ Basse    │ Encourager apprentissage          │
 * │ CONSERVATIVE  │  70%    │    20%     │  10%   │ Très h.  │ Spécialisé (médical, aviation)   │
 * │ DEBUG         │  50%    │    30%     │  20%   │ N/A      │ Développement                     │
 */
