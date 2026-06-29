import * as React from 'react';
import styles from './StatsCard.module.scss';

interface IStatsCardProps {
  title: string;
  value: string | number;
  icon: React.ReactNode;
  trend?: number;
  color?: 'gold' | 'navy' | 'teal' | 'success' | 'danger';
}

export const StatsCard: React.FC<IStatsCardProps> = ({ 
  title, 
  value, 
  icon, 
  trend, 
  color = 'gold' 
}) => {
  return (
    <div className={`${styles.card} ${styles[color]}`}>
      <div className={styles.icon}>{icon}</div>
      <div className={styles.content}>
        <div className={styles.value}>{value}</div>
        <div className={styles.title}>{title}</div>
        {trend !== undefined && (
          <div className={`${styles.trend} ${trend >= 0 ? styles.positive : styles.negative}`}>
            {trend >= 0 ? `+${trend}%` : `${trend}%`}
          </div>
        )}
      </div>
    </div>
  );
};

export default StatsCard;
