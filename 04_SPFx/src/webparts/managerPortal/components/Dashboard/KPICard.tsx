import * as React from 'react';
import styles from './KPICard.module.scss';

interface IKPICardProps {
  icon?: React.ReactNode;
  title: string;
  value: string | number;
  subtitle?: string;
  color?: 'blue' | 'green' | 'gold' | 'red' | 'purple';
  progressBar?: number; // 0-100
  onClick?: () => void;
  className?: string;
}

const KPICard: React.FC<IKPICardProps> = ({
  icon,
  title,
  value,
  subtitle,
  color = 'blue',
  progressBar,
  onClick,
  className
}) => {
  return (
    <div
      className={`${styles.card} ${styles[`color-${color}`]} ${className || ''}`}
      onClick={onClick}
      role={onClick ? 'button' : undefined}
      tabIndex={onClick ? 0 : undefined}
    >
      {icon && <div className={styles.icon}>{icon}</div>}

      <div className={styles.content}>
        <h3 className={styles.title}>{title}</h3>
        <div className={styles.value}>{value}</div>
        {subtitle && <p className={styles.subtitle}>{subtitle}</p>}
      </div>

      {progressBar !== undefined && (
        <div className={styles.progressBar}>
          <div className={styles.progressFill} style={{ width: `${progressBar}%` }} />
          <span className={styles.progressText}>{progressBar}%</span>
        </div>
      )}
    </div>
  );
};

export default KPICard;
