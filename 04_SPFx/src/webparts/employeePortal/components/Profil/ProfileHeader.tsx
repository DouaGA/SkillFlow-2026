import * as React from 'react';
import { useContext } from 'react';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { 
  Mail, 
  MapPin, 
  Calendar, 
  Briefcase, 
  DollarSign,
  ShieldCheck,
  Camera,
  User
} from 'lucide-react';
import styles from './Profil.module.scss';

export default function ProfileHeader(): JSX.Element {
  const { userProfile } = useContext(SharePointContext);

  if (!userProfile) return <div className={styles.headerSkeleton}></div>;

  const formatDate = (date?: string): string => {
    if (!date) return 'N/A';
    return new Date(date).toLocaleDateString('fr-FR', {
      day: 'numeric',
      month: 'long',
      year: 'numeric'
    });
  };

  return (
    <div className={styles.profileHeaderCard}>
      {/* Background Pattern / Hero */}
      <div className={styles.headerHero}>
        <div className={styles.heroOverlay}></div>
        <button className={styles.editProfileBtn}>
          <Camera size={14} /> Modifier la photo
        </button>
      </div>

      <div className={styles.headerContentWrapper}>
        {/* Avatar Section - Icône Lucide uniquement (pas de photo) */}
        <div className={styles.avatarContainer}>
          <div className={styles.initialsAvatar} style={{display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'linear-gradient(135deg, #14B8A6 0%, #0D9488 100%)'}}>
            <User size={64} color="white" />
          </div>
        </div>

        {/* Info Grid */}
        <div className={styles.profileMainInfo}>
          <div className={styles.nameSection}>
            <h1 className={styles.profileName}>{userProfile.Title}</h1>
            <div className={styles.verifiedBadge}>
              <ShieldCheck size={14} /> Profil Vérifié
            </div>
          </div>
          
          <div className={styles.profileMetaGrid}>
            <div className={styles.metaItem}>
              <Mail size={16} className={styles.metaIcon} />
              <span>{userProfile.Email}</span>
            </div>
            <div className={styles.metaItem}>
              <Briefcase size={16} className={styles.metaIcon} />
              <span>{userProfile.Departement || 'Département non défini'}</span>
            </div>
            <div className={styles.metaItem}>
              <MapPin size={16} className={styles.metaIcon} />
              <span>Alight MEA Hub</span>
            </div>
            <div className={styles.metaItem}>
              <Calendar size={16} className={styles.metaIcon} />
              <span>Membre depuis le {formatDate(userProfile.StartDate)}</span>
            </div>
          </div>
        </div>

        {/* Premium Badge / Stats */}
        <div className={styles.budgetBadgeCard}>
          <div className={styles.budgetText}>Budget Formation 2026</div>
          <div className={styles.budgetAmount}>
            <DollarSign size={24} />
            {userProfile.BudgetAnnuel?.toLocaleString() || '0'}
          </div>
          <div className={styles.budgetProgressContainer}>
             <div 
               className={styles.budgetProgressBar} 
               style={{ width: `${((userProfile.BudgetConsomme || 0) / (userProfile.BudgetAnnuel || 1)) * 100}%` }}
             ></div>
          </div>
          <div className={styles.budgetDetail}>
            Consommé: {userProfile.BudgetConsomme || 0} €
          </div>
        </div>
      </div>
    </div>
  );
}
