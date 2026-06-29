import * as React from 'react';
import { 
  Clock, 
  Star, 
  ArrowRight, 
  Zap, 
  Target,
  Users,
  MessageCircle,
  Briefcase,
  Layers,
  Shield,
  Palette
} from 'lucide-react';
import styles from './FormationCard.module.scss';
import { type IFormation } from '../../../../shared/services/FormationService';

interface IFormationCardProps {
  formation: IFormation;
  onClick: () => void;
  formateurNom?: string;
}

export default function FormationCard({ formation, onClick, formateurNom }: IFormationCardProps): JSX.Element {
  const { 
    Title, 
    Description, 
    Domaine, 
    Niveau, 
    DureeJours, 
    Prix, 
    PlacesDisponibles 
  } = formation;
  // Mapping des icônes et couleurs par domaine
  const getDomaineStyle = (dom: string) => {
    const d = dom?.toLowerCase() || '';
    if (d.includes('info') || d.includes('dev') || d.includes('cyber')) 
      return { icon: <Shield size={32} />, bg: '#E0E7FF', color: '#4338CA' };
    if (d.includes('manage') || d.includes('rh') || d.includes('leader')) 
      return { icon: <Users size={32} />, bg: '#FFEDD5', color: '#EA580C' };
    if (d.includes('soft') || d.includes('commun')) 
      return { icon: <MessageCircle size={32} />, bg: '#F3E8FF', color: '#9333EA' };
    if (d.includes('business') || d.includes('vent') || d.includes('marketing')) 
      return { icon: <Briefcase size={32} />, bg: '#ECFDF5', color: '#059669' };
    if (d.includes('design') || d.includes('art')) 
      return { icon: <Palette size={32} />, bg: '#FCE7F3', color: '#DB2777' };
    
    return { icon: <Layers size={32} />, bg: '#F1F5F9', color: '#475569' };
  };

  const domaineStyle = getDomaineStyle(Domaine);

  const placesStatusClass = (PlacesDisponibles || 0) > 5 ? styles.success : styles.danger;
  
  // Fake rating for the premium look (could be real if you add it to SP)
  const rating = 4.8;

  return (
    <div className={styles.premiumCard} onClick={onClick}>
      {/* Visual Header with Blob Icon */}
      <div 
        className={styles.cardHero} 
        style={{ '--card-accent-bg': domaineStyle.bg } as React.CSSProperties}
      >
        <div className={styles.categoryBadge}>{Domaine || 'SkillFlow'}</div>
        <div 
          className={styles.iconBlob}
          style={{ '--card-accent-color': domaineStyle.color } as React.CSSProperties}
        >
          {domaineStyle.icon}
        </div>
        <div className={styles.ratingBadge}>
          <Star size={12} fill="#F5A623" color="#F5A623" />
          {rating}
        </div>
      </div>

      <div className={styles.cardBody}>
        <h3 className={styles.cardTitle}>{Title}</h3>
        <p className={styles.cardDesc}>
          {Description && Description.length > 110
            ? `${Description.substring(0, 110)}...`
            : Description || 'Aucune description disponible.'}
        </p>

        <div className={styles.metaGrid}>
          <div className={styles.metaItem}>
            <Clock size={16} />
            <span>{DureeJours} Jours</span>
          </div>
          <div className={styles.metaItem}>
            <Zap size={16} />
            <span>{Niveau}</span>
          </div>
          <div className={styles.metaItem}>
            <Target size={16} />
            <span className={placesStatusClass}>{PlacesDisponibles} places</span>
          </div>
          <div className={styles.metaItem} style={{ gridColumn: 'span 3', borderTop: '1px solid #f1f5f9', paddingTop: '8px', marginTop: '4px' }}>
            <Users size={16} />
            <span style={{ fontWeight: 700, color: formateurNom && formateurNom !== 'Non assigné' ? '#4338CA' : '#707EAE' }}>
              Formateur: {formateurNom || 'Non assigné'}
            </span>
          </div>
        </div>
      </div>

      <div className={styles.cardFooter}>
        <div className={styles.priceTag}>
           <span className={styles.currency}>DT</span>
           <span className={styles.amount}>{Prix?.toLocaleString()}</span>
        </div>
        <button className={styles.actionBtn}>
          Détails <ArrowRight size={16} />
        </button>
      </div>
    </div>
  );
}

