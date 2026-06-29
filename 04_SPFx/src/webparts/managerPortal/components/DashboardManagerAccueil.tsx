/**
 * DashboardManagerAccueil.tsx
 * Page d'accueil Manager avec navigation par boutons
 */

import * as React from 'react';
import { ChevronRight, TrendingUp, BarChart3, CheckCircle, Lightbulb, Clock, PieChart, FileText } from 'lucide-react';
import styles from './DashboardManagerAccueil.module.scss';

interface IDashboardManagerAccueilProps {
  onNavigate?: (tab: string) => void;
}

export default function DashboardManagerAccueil(props: IDashboardManagerAccueilProps): JSX.Element {
  const navItems = [
    {
      id: 'analytics',
      title: 'Dashboards',
      desc: 'Analyser les performances d\'équipe',
      icon: <BarChart3 size={32} />,
      color: '#05CD99',
      accent: 'rgba(5, 205, 153, 0.1)'
    },
    {
      id: 'approbations',
      title: 'Approbations',
      desc: 'Valider les demandes de formation',
      icon: <CheckCircle size={32} />,
      color: '#4318FF',
      accent: 'rgba(67, 24, 255, 0.1)'
    },
    {
      id: 'talent',
      title: 'Gestion du Talent',
      desc: 'Développer vos collaborateurs',
      icon: <Lightbulb size={32} />,
      color: '#F5A623',
      accent: 'rgba(245, 166, 35, 0.1)'
    },
    {
      id: 'historique',
      title: 'Suivi & Historique',
      desc: 'Consulter l\'état des formations d\'équipe',
      icon: <Clock size={32} />,
      color: '#0A192F',
      accent: 'rgba(10, 25, 47, 0.1)'
    },
    {
      id: 'budget',
      title: 'Budget',
      desc: 'Gérer les allocations budgétaires',
      icon: <PieChart size={32} />,
      color: '#00D4FF',
      accent: 'rgba(0, 212, 255, 0.1)'
    },
    {
      id: 'creation',
      title: 'Créer une Formation',
      desc: 'Proposer une nouvelle formation',
      icon: <FileText size={32} />,
      color: '#9B59B6',
      accent: 'rgba(155, 89, 182, 0.1)'
    }
  ];

  return (
    <div className={styles.accueil}>
      {/* Hero Section */}
      <div className={styles.welcomeCard}>
        <div className={styles.welcomeContent}>
          <div className={styles.badgeWrapper}>
            <span className={styles.statusBadge}><TrendingUp size={12} /> Portail Manager — 2026</span>
          </div>
          <h1 className={styles.welcomeTitle}>Bienvenue, Manager</h1>
          <p className={styles.welcomeText}>
            Gérez efficacement la formation et le développement de votre équipe. 
            Explorez les outils disponibles ci-dessous.
          </p>
        </div>
        <div className={styles.welcomeActions}>
        </div>
        <div className={styles.welcomeVisual}>
          <BarChart3 size={140} color="rgba(255,255,255,0.15)" />
        </div>
      </div>

      {/* Navigation Grid */}
      <section className={styles.navSection}>
        <h2 className={styles.sectionTitle}>Accédez à vos outils</h2>
        <div className={styles.navGrid}>
          {navItems.map((item) => (
            <button
              key={item.id}
              className={styles.navCard}
              onClick={() => props.onNavigate?.(item.id)}
              style={{ 
                borderLeftColor: item.color,
                '--hover-bg': item.accent
              } as React.CSSProperties}
            >
              <div className={styles.navCardIcon} style={{ color: item.color }}>
                {item.icon}
              </div>
              <div className={styles.navCardContent}>
                <h3 className={styles.navCardTitle}>{item.title}</h3>
                <p className={styles.navCardDesc}>{item.desc}</p>
              </div>
              <ChevronRight size={20} className={styles.navCardArrow} />
            </button>
          ))}
        </div>
      </section>

      {/* Quick Actions */}
      <section className={styles.quickActionsSection}>
        <h2 className={styles.sectionTitle}>Actions rapides</h2>
        <div className={styles.quickActions}>
          <button className={styles.quickActionBtn} onClick={() => props.onNavigate?.('approbations')}>
            <span className={styles.qaLabel}>Traiter les approbations</span>
            <span className={styles.qaBadge}>2</span>
          </button>
          <button className={styles.quickActionBtn} onClick={() => props.onNavigate?.('analytics')}>
            <span className={styles.qaLabel}>Consulter les stats</span>
            <span className={styles.qaBadge}>!</span>
          </button>
          <button className={styles.quickActionBtn} onClick={() => props.onNavigate?.('talent')}>
            <span className={styles.qaLabel}>Développer mon équipe</span>
            <span className={styles.qaBadge}>+</span>
          </button>
        </div>
      </section>
    </div>
  );
}
