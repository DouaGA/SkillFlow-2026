import * as React from 'react';
import styles from './StatCard.module.scss';

interface IStatCardProps {
  icon?: React.ReactNode | string;
  label: string;
  value: string | number;
  color?: 'primary' | 'secondary' | 'success' | 'warning' | 'danger' | 'info';
  trend?: 'up' | 'down';
  trendValue?: string;
}

export const StatCard: React.FC<IStatCardProps> = ({
  icon,
  label,
  value,
  color = 'primary',
  trend,
  trendValue
}) => {
  return (
    <div className={`${styles.statCard} ${styles[color]}`}>
      {icon && <div className={styles.icon}>{icon}</div>}
      <div className={styles.content}>
        <div className={styles.label}>{label}</div>
        <div className={styles.value}>{value}</div>
        {trend && trendValue && (
          <div className={`${styles.trend} ${styles[trend]}`}>
            {trend === 'up' ? '↑' : '↓'} {trendValue}
          </div>
        )}
      </div>
    </div>
  );
};

export default StatCard;
