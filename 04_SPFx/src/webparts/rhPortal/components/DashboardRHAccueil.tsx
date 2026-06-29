/**
 * DashboardRHAccueil.tsx
 * Page d'accueil RH avec navigation par boutons (comme EmployeePortal)
 */

import * as React from 'react';
import { useState } from 'react';
import { ChevronRight, LayoutDashboard, CheckCircle, BookOpen, Users, DollarSign, PieChart, TrendingUp, Users2, Calendar, Award, HelpCircle, Download } from 'lucide-react';
import styles from './DashboardRHAccueil.module.scss';
import GuidePdfViewer from '../../../components/GuidePdfViewer/GuidePdfViewer';

interface IDashboardRHAccueilProps {
  onNavigate?: (tab: string) => void;
  context?: any;
}

interface IKPIData {
  totalEmployees: number;
  totalInscriptions: number;
  successRate: number;
  activeSessions: number;
}

export default function DashboardRHAccueil(props: IDashboardRHAccueilProps): JSX.Element {
  const [showGuideModal, setShowGuideModal] = useState(false);
  const [kpiData] = useState<IKPIData>({
    totalEmployees: 10,
    totalInscriptions: 30,
    successRate: 100,
    activeSessions: 14
  });

  const navItems = [
    {
      id: 'validations',
      title: 'Validations',
      desc: 'Approuver les demandes de formation',
      icon: <CheckCircle size={32} />,
      color: '#05CD99',
      accent: 'rgba(5, 205, 153, 0.1)'
    },
    {
      id: 'catalogue',
      title: 'Catalogue',
      desc: 'Gérer les formations disponibles',
      icon: <BookOpen size={32} />,
      color: '#4318FF',
      accent: 'rgba(67, 24, 255, 0.1)'
    },
    {
      id: 'suivi',
      title: 'Suivi Employés',
      desc: 'Suivre la progression des employés',
      icon: <Users size={32} />,
      color: '#F5A623',
      accent: 'rgba(245, 166, 35, 0.1)'
    },
    {
      id: 'budget',
      title: 'Budget',
      desc: 'Gérer les budgets de formation',
      icon: <DollarSign size={32} />,
      color: '#0A192F',
      accent: 'rgba(10, 25, 47, 0.1)'
    },
    {
      id: 'analytics',
      title: 'Analytics',
      desc: 'Rapports et statistiques RH',
      icon: <PieChart size={32} />,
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
            <span className={styles.statusBadge}><TrendingUp size={12} /> Portail RH — 2026</span>
          </div>
          <h1 className={styles.welcomeTitle}>Bienvenue dans votre Portail RH</h1>
          <p className={styles.welcomeText}>
            Gérez efficacement les formations, validations et budgets de votre organisation. 
            Découvrez les outils disponibles ci-dessous.
          </p>
        </div>
        <div className={styles.welcomeVisual}>
          <LayoutDashboard size={140} color="rgba(255,255,255,0.15)" />
        </div>
      </div>

      {/* KPI Cards Section */}
      <section className={styles.kpiSection}>
        <div className={styles.kpiGrid}>
          {/* Effectif Total */}
          <div className={`${styles.kpiCard} ${styles.kpiPurple}`}>
            <div className={styles.kpiIcon} style={{ backgroundColor: 'rgba(67, 24, 255, 0.2)' }}>
              <Users2 size={28} color="#4318FF" />
            </div>
            <div className={styles.kpiContent}>
              <div className={styles.kpiValue}>{kpiData.totalEmployees}</div>
              <div className={styles.kpiLabel}>Effectif Total</div>
            </div>
          </div>

          {/* Inscriptions */}
          <div className={`${styles.kpiCard} ${styles.kpiGreen}`}>
            <div className={styles.kpiIcon} style={{ backgroundColor: 'rgba(5, 205, 153, 0.2)' }}>
              <Calendar size={28} color="#05CD99" />
            </div>
            <div className={styles.kpiContent}>
              <div className={styles.kpiValue}>{kpiData.totalInscriptions}</div>
              <div className={styles.kpiLabel}>Inscriptions</div>
            </div>
          </div>

          {/* Taux de Réussite */}
          <div className={`${styles.kpiCard} ${styles.kpiOrange}`}>
            <div className={styles.kpiIcon} style={{ backgroundColor: 'rgba(245, 166, 35, 0.2)' }}>
              <Award size={28} color="#F5A623" />
            </div>
            <div className={styles.kpiContent}>
              <div className={styles.kpiValue}>{kpiData.successRate}%</div>
              <div className={styles.kpiLabel}>Taux de Réussite</div>
            </div>
          </div>

          {/* Sessions Actives */}
          <div className={`${styles.kpiCard} ${styles.kpiRed}`}>
            <div className={styles.kpiIcon} style={{ backgroundColor: 'rgba(238, 93, 80, 0.2)' }}>
              <TrendingUp size={28} color="#EE5D50" />
            </div>
            <div className={styles.kpiContent}>
              <div className={styles.kpiValue}>{kpiData.activeSessions}</div>
              <div className={styles.kpiLabel}>Sessions Actives</div>
            </div>
          </div>
        </div>
      </section>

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
          <button className={styles.quickActionBtn} onClick={() => props.onNavigate?.('validations')}>
            <span className={styles.qaLabel}>Traiter les demandes</span>
            <span className={styles.qaBadge}>3</span>
          </button>
          <button className={styles.quickActionBtn} onClick={() => props.onNavigate?.('analytics')}>
            <span className={styles.qaLabel}>Voir les statistiques</span>
            <span className={styles.qaBadge}>!</span>
          </button>
        </div>
      </section>

      {/* Guide d'Utilisation */}
      <div style={{ marginTop: '32px', background: 'linear-gradient(135deg, #4318FF 0%, #2D1B69 100%)', borderRadius: '16px', padding: '24px', color: 'white' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '20px', flexWrap: 'wrap' }}>
          <div style={{ flex: 1, minWidth: '250px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
              <HelpCircle size={24} />
              <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 'bold' }}>Besoin d'aide?</h3>
            </div>
            <p style={{ margin: 0, fontSize: '14px', opacity: 0.9 }}>
              Consultez notre guide complet pour maîtriser tous les onglets et fonctionnalités de SkillFlow
            </p>
          </div>
          <button
            onClick={() => setShowGuideModal(true)}
            style={{
              padding: '12px 24px',
              background: 'white',
              color: '#4318FF',
              border: 'none',
              borderRadius: '6px',
              fontWeight: 'bold',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              whiteSpace: 'nowrap',
              transition: 'all 0.3s ease',
              fontSize: '14px',
            }}
            onMouseEnter={(e) => {
              (e.currentTarget as HTMLButtonElement).style.transform = 'scale(1.05)';
              (e.currentTarget as HTMLButtonElement).style.boxShadow = '0 4px 12px rgba(0,0,0,0.2)';
            }}
            onMouseLeave={(e) => {
              (e.currentTarget as HTMLButtonElement).style.transform = 'scale(1)';
              (e.currentTarget as HTMLButtonElement).style.boxShadow = 'none';
            }}
          >
            <Download size={18} />
            📖 Lire le Guide Complet
          </button>
        </div>
      </div>

      {/* Guide PDF Modal */}
      <GuidePdfViewer
        isOpen={showGuideModal}
        onDismiss={() => setShowGuideModal(false)}
        guideTitle="Guide d'Utilisation - Espace RH"
        guidePath="./guides_pdf/Guide_SkillFlow_HR_Enhanced.pdf"
        roleType="hr"
      />
    </div>
  );
}
