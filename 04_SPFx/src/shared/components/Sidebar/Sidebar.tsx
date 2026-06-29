import * as React from 'react';
import {
  Home, BookOpen, FileText, Calendar, User, 
  CheckCircle, Zap, Users, Lock, BarChart3,
  CheckCircle2, DollarSign, Bookmark, Star, TrendingUp,
  Grid, Clock, Award, Settings, Clipboard
} from 'lucide-react';
import styles from './Sidebar.module.scss';

// Icon mapping
const iconMap: { [key: string]: React.ReactNode } = {
  home: <Home size={18} />,
  catalogue: <BookOpen size={18} />,
  mesdemandes: <FileText size={18} />,
  mesformations: <BookOpen size={18} />,
  calendrier: <Calendar size={18} />,
  monprofil: <User size={18} />,
  validations: <CheckCircle size={18} />,
  workflows: <Zap size={18} />,
  suiviemployes: <Users size={18} />,
  gestionacces: <Lock size={18} />,
  analytics: <BarChart3 size={18} />,
  approbations: <CheckCircle2 size={18} />,
  budget: <DollarSign size={18} />,
  creerformation: <Clipboard size={18} />,
  rapports: <TrendingUp size={18} />,
  planning: <Calendar size={18} />,
  presence: <CheckCircle size={18} />,
  evaluations: <Star size={18} />,
  ressources: <Bookmark size={18} />,
  statistiques: <TrendingUp size={18} />,
  dashboard: <Grid size={18} />,
  formateurs: <Users size={18} />,
  sessions: <Clock size={18} />,
  certificats: <Award size={18} />,
  settings: <Settings size={18} />,
};

export interface ISidebarItem {
  id: string;
  label: string;
  icon?: string;
}

interface ISidebarProps {
  activeItem: string;
  onItemClick: (item: string) => void;
  navItems?: ISidebarItem[];
  espaceItems?: ISidebarItem[];
}

export const Sidebar: React.FC<ISidebarProps> = ({ 
  activeItem, 
  onItemClick,
  navItems = [
    { id: 'accueil', label: 'Accueil' },
    { id: 'catalogue', label: 'Catalogue' },
    { id: 'mesdemandes', label: 'Mes Demandes' },
  ],
  espaceItems = [
    { id: 'monprofil', label: 'Mon Profil' },
  ]
}) => {

  return (
    <div className={styles.sidebar}>
      <div className={styles.logo}>
        <span className={styles.logoIcon}>SF</span>
        <span className={styles.logoText}>SkillFlow</span>
      </div>

      <nav className={styles.nav}>
        <div className={styles.navSection}>
          <div className={styles.navSectionTitle}>NAVIGATION</div>
          {navItems.map(item => (
            <button
              key={item.id}
              className={`${styles.navItem} ${activeItem === item.id ? styles.active : ''}`}
              onClick={() => onItemClick(item.id)}
              type="button"
            >
              <span className={styles.navIcon}>{iconMap[item.id]}</span>
              <span>{item.label}</span>
            </button>
          ))}
        </div>

        <div className={styles.navSection}>
          <div className={styles.navSectionTitle}>MON ESPACE</div>
          {espaceItems.map(item => (
            <button
              key={item.id}
              className={`${styles.navItem} ${activeItem === item.id ? styles.active : ''}`}
              onClick={() => onItemClick(item.id)}
              type="button"
            >
              <span className={styles.navIcon}>{iconMap[item.id]}</span>
              <span>{item.label}</span>
            </button>
          ))}
        </div>
      </nav>
    </div>
  );
};
