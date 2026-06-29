import * as React from 'react';
import { IRecommendationsProps } from './IRecommendationsProps';
import styles from './Recommendations.module.scss';

export default function Recommendations({ recommendations, onDemanderClick }: IRecommendationsProps): JSX.Element {
  return (
    <div className={styles.card}>
      <h3 className={styles.title}>Recommande pour vous</h3>
      {recommendations.map(rec => (
        <div key={rec.id} className={styles.recommendationItem}>
          <div className={styles.recommendationHeader}>
            <span className={styles.recommendationTitle}>{rec.titre}</span>
            <span className={styles.matchBadge}>{rec.score}% match</span>
          </div>
          <p className={styles.reason}>{rec.raison}</p>
          <button
            className={styles.actionButton}
            onClick={() => onDemanderClick?.(rec.id)}
          >
            En savoir plus
          </button>
        </div>
      ))}
    </div>
  );
}
