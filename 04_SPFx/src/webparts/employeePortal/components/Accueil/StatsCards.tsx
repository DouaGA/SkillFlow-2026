import * as React from 'react';
import { IStatsCardsProps } from './IStatsCardsProps';
import { BookOpen, Award, DollarSign } from 'lucide-react';
import styles from './StatsCards.module.scss';

export default function StatsCards(props: IStatsCardsProps): JSX.Element {
  const pourcentageUtilise = Math.round((1 - props.budgetRestant / props.budgetTotal) * 100);
  const isBudgetWarning = pourcentageUtilise > 80;

  return (
    <div className={styles.grid}>
      <div className={styles.card}>
        <span className={styles.icon}><BookOpen size={32} /></span>
        <div className={styles.value}>{props.formationsSuivies}</div>
        <div className={styles.label}>Formations suivies</div>
      </div>
      <div className={styles.card}>
        <span className={styles.icon}><Award size={32} /></span>
        <div className={styles.value}>{props.certifications}</div>
        <div className={styles.label}>Certifications</div>
      </div>
      <div className={styles.card}>
        <span className={styles.icon}><DollarSign size={32} /></span>
        <div className={styles.value}>{props.budgetRestant} DT</div>
        <div className={styles.label}>Budget restant</div>
        <div className={styles.budgetBar}>
          <div
            className={`${styles.budgetFill} ${isBudgetWarning ? styles.budgetFillWarning : styles.budgetFillNormal}`}
            style={{ width: `${pourcentageUtilise}%` }}
          />
        </div>
      </div>
    </div>
  );
}
