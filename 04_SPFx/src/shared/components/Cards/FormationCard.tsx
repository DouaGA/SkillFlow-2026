import * as React from 'react';
import styles from './FormationCard.module.scss';

interface IFormationCardProps {
  title: string;
  description: string;
  domain?: string;
  level?: string;
  price?: number;
  duration?: number;
  seats?: number;
  rating?: number;
  onClick?: () => void;
  onEnroll?: () => void;
}

export const FormationCard: React.FC<IFormationCardProps> = ({
  title,
  description,
  domain,
  level,
  price,
  duration,
  seats,
  rating,
  onClick,
  onEnroll
}) => {
  return (
    <div className={styles.card} onClick={onClick}>
      <div className={styles.header}>
        <h3 className={styles.title}>{title}</h3>
        {rating && <div className={styles.rating}>⭐ {rating.toFixed(1)}</div>}
      </div>

      <p className={styles.description}>{description}</p>

      <div className={styles.tags}>
        {domain && <span className={styles.tag}>{domain}</span>}
        {level && <span className={styles.tag}>{level}</span>}
      </div>

      <div className={styles.footer}>
        <div className={styles.info}>
          {duration && <span>📅 {duration}j</span>}
          {price && <span>💰 {price}€</span>}
          {seats && <span>👥 {seats} places</span>}
        </div>
        {onEnroll && (
          <button className={styles.enrollBtn} onClick={(e) => {
            e.stopPropagation();
            onEnroll();
          }}>
            S&apos;inscrire
          </button>
        )}
      </div>
    </div>
  );
};

export default FormationCard;
