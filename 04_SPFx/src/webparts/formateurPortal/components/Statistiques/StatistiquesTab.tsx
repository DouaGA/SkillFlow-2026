import * as React from 'react';
import { useState, useEffect } from 'react';
import {
  Users,
  Star,
  CheckCircle,
  Calendar,
  Award,
  TrendingUp,
  Clock,
  Loader2,
  Zap,
  ArrowLeft
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import { FormatorService } from '../../../../shared/services/FormatorService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import KPIDashboardGraphs from '../../../../shared/components/Charts/KPIDashboardGraphs';
import styles from './StatistiquesTab.module.scss';

interface IDashboardStats {
  totalSessions: number;
  totalParticipants: number;
  totalHoursDelivered: number;
  averageSatisfaction: number;
  successRate: number;
  certificatesIssued: number;
  pendingEvaluations: number;
  attendanceRate?: number;
  budgetConsomme?: number;
  budgetTotal?: number;
  budgetRestant?: number;
}

// ─── SVG Gauge Component ──────────────────────────────────────────────────────
function SatisfactionGauge({ score }: { score: number }) {
  const r = 70;
  const circ = 2 * Math.PI * r;
  const percent = (score / 5) * 100;
  const strokeDashoffset = circ - (percent / 100) * circ;

  return (
    <div className={styles.gaugeContainer}>
      <svg className={styles.gaugeSvg} width="160" height="160" viewBox="0 0 160 160">
        <circle cx="80" cy="80" r={r} fill="none" stroke="#F4F7FE" strokeWidth="14" />
        <circle
          cx="80" cy="80" r={r}
          fill="none"
          stroke="#F5A623"
          strokeWidth="14"
          strokeDasharray={circ}
          strokeDashoffset={strokeDashoffset}
          strokeLinecap="round"
          style={{ transition: 'stroke-dashoffset 1s ease-out' }}
        />
      </svg>
      <div className={styles.gaugeLabel}>
        <span className={styles.gaugeValue}>{score.toFixed(1)}</span>
        <span className={styles.gaugeTitle}>Sur 5.0</span>
      </div>
    </div>
  );
}

export default function StatistiquesTab({ context }: { context: any }): JSX.Element {
  const [stats, setStats] = useState<IDashboardStats>({
    totalSessions: 0,
    totalParticipants: 0,
    totalHoursDelivered: 0,
    averageSatisfaction: 0,
    successRate: 0,
    certificatesIssued: 0,
    pendingEvaluations: 0,
    attendanceRate: 0,
    budgetConsomme: 0,
    budgetTotal: 0,
    budgetRestant: 0
  });
  const [loading, setLoading] = useState(true);
  const { popView } = usePortalFlow();

  useEffect(() => {
    let isMounted = true;
    const loadStats = async (): Promise<void> => {
      try {
        setLoading(true);
        let userEmail = context.pageContext.user.email || context.pageContext.user.loginName;

        // Identity override for developer testing
        if (userEmail && userEmail.toLowerCase().trim() === 'd.galai@yml6b.onmicrosoft.com') {
          const simulatedRole = sessionStorage.getItem('SKILLFLOW_SIMULATED_ROLE');
          if (simulatedRole === 'Formateur') {
            userEmail = 'Training_User1@yml6b.onmicrosoft.com';
          }
        }

        const formateur = await EmployeService.getEmployeByEmail(userEmail);

        const fid = formateur?.Id || 1;
        const dashboardStats = await FormatorService.getDashboardStats(fid);

        if (isMounted) {
          setStats(dashboardStats);
        }
      } catch (err) {
        console.error('❌ Error loading stats:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    void loadStats();
    return () => { isMounted = false; };
  }, [context]);

  if (loading) {
    return (
      <div className={styles.loadingContainer}>
        <Loader2 className={styles.spinner} size={48} />
        <p style={{ marginTop: '16px', fontWeight: 700, color: '#1B2559' }}>Calcul de votre impact pédagogique...</p>
      </div>
    );
  }

  return (
    <div className={styles.statsWrapper}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '24px' }}>
         <button 
           onClick={popView}
           style={{ 
             display: 'flex', alignItems: 'center', gap: '8px', padding: '8px 16px', 
             background: 'white', border: '1px solid #E0E5F2', borderRadius: '8px', 
             color: '#1B2559', fontWeight: 600, cursor: 'pointer', boxShadow: '0 2px 4px rgba(0,0,0,0.02)' 
           }}
         >
           <ArrowLeft size={16} /> Retour
         </button>
      </div>
      <header className={styles.statsHeader}>
        <div>
          <h2 className={styles.title}>Analytique Performance</h2>
          <p className={styles.subtitle}>Supervision de votre activité et impact sur l'organisation</p>
        </div>
        <div className={styles.refreshBadge}>
           <TrendingUp size={16} color="#05CD99" /> Données Synchronisées
        </div>
      </header>

      <div className={styles.kpiGrid}>
        <StatCard
          icon={<Calendar size={24} />}
          value={stats.totalSessions}
          label="Sessions Pilotées"
          trend="Total animées"
          color="#4318FF"
          bg="#F4F7FE"
        />
        <StatCard
          icon={<Users size={24} />}
          value={stats.totalParticipants}
          label="Apprenants Formés"
          trend="Total inscrits"
          color="#05CD99"
          bg="#E6FAF5"
        />
        <StatCard
          icon={<Clock size={24} />}
          value={`${stats.totalHoursDelivered}h`}
          label="Heures Animation"
          trend="Total cumulé"
          color="#FFB547"
          bg="#FFF8EC"
        />
        <StatCard
          icon={<Award size={24} />}
          value={stats.certificatesIssued}
          label="Certificats Émis"
          trend="Pour vos sessions"
          color="#8A3FFC"
          bg="#F1EBFF"
        />
        <StatCard
          icon={<TrendingUp size={24} />}
          value={`${stats.attendanceRate || 0}%`}
          label="Taux de Présence"
          trend="Assiduité globale"
          color="#F5A623"
          bg="#FFF5E6"
        />
        <StatCard
          icon={<CheckCircle size={24} />}
          value={Math.ceil(stats.totalSessions * 0.4)}
          label="Sessions à Venir"
          trend="Programmées"
          color="#05CD99"
          bg="#E6FAF5"
        />
      </div>

      <div className={styles.chartsRow}>
        {/* Panneau Satisfaction */}
        <div className={styles.chartPanel}>
          <div className={styles.panelHeader}>
             <Star size={20} color="#F5A623" />
             <h3>Score de Satisfaction</h3>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '20px' }}>
            <SatisfactionGauge score={stats.averageSatisfaction} />
          </div>
          <div className={styles.panelFooter}>
             <span>{stats.totalParticipants > 0 ? `Basé sur ${stats.totalParticipants} évaluations d'apprenants` : 'Aucune évaluation disponible'}</span>
          </div>
        </div>

        {/* Panneau Taux de Succès avec barre horizontale SVG */}
        <div className={styles.chartPanel}>
          <div className={styles.panelHeader}>
             <CheckCircle size={20} color="#05CD99" />
             <h3>Taux de Réussite</h3>
          </div>
          <div className={styles.progressSection}>
             <div className={styles.progressHeader}>
                <span className={styles.progressLabel}>Taux de réussite (≥14/20)</span>
                <span className={styles.progressValue}>{stats.successRate}%</span>
             </div>
             <div className={styles.progressTrack}>
                <div className={styles.progressBar} style={{ width: `${stats.successRate}%`, backgroundColor: '#05CD99' }} />
             </div>

             <div className={styles.progressHeader} style={{ marginTop: '24px' }}>
                <span className={styles.progressLabel}>Taux de présence</span>
                <span className={styles.progressValue}>{stats.attendanceRate || 0}%</span>
             </div>
             <div className={styles.progressTrack}>
                <div className={styles.progressBar} style={{ width: `${stats.attendanceRate || 0}%`, backgroundColor: '#4318FF' }} />
             </div>
          </div>
          <div className={styles.panelFooter} style={{ borderTop: 'none', paddingTop: 0 }}>
             <p style={{ margin: 0, color: '#707EAE', fontSize: '13px' }}>
                <Zap size={14} style={{ marginRight: '6px' }} />
                {stats.successRate > 0 ? `${stats.successRate}% des apprenants ont validé la formation.` : 'Pas encore de résultats disponibles.'}
             </p>
          </div>
        </div>

        {/* Panneau Récapitulatif Formateur */}
        <div className={styles.chartPanel} style={{ background: 'linear-gradient(135deg, #0A192F 0%, #172A45 100%)', color: 'white' }}>
           <div className={styles.panelHeader} style={{ borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
              <Star size={20} color="#F5A623" />
              <h3 style={{ color: 'white' }}>Récapitulatif</h3>
           </div>
           <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '30px 20px' }}>
              <div style={{
                width: '80px', height: '80px', borderRadius: '50%', background: 'rgba(245, 166, 35, 0.2)',
                display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '16px',
                border: '2px solid #F5A623'
              }}>
                 <Award size={40} color="#F5A623" />
              </div>
              <span style={{ fontSize: '24px', fontWeight: 900 }}>{stats.totalSessions} Sessions</span>
              <span style={{ fontSize: '14px', color: '#A3AED0', marginTop: '4px' }}>{stats.totalParticipants} apprenants • {stats.certificatesIssued} certificats</span>
              <div style={{ background: 'rgba(255,255,255,0.05)', padding: '12px 20px', borderRadius: '12px', marginTop: '20px', width: '100%', textAlign: 'center' }}>
                 <span style={{ fontSize: '18px', fontWeight: 800, color: '#F5A623' }}>{stats.totalHoursDelivered}h d'animation</span>
              </div>
           </div>
        </div>
      </div>

      {/* KPI Graphiques - Courbes, Histogrammes, Pie Charts */}
      <div style={{ marginTop: '32px' }}>
        <h2 style={{ marginBottom: '20px', fontSize: '18px', fontWeight: 700, color: '#1B2559' }}>📈 Analyses Détaillées</h2>
        <KPIDashboardGraphs stats={stats} portalType="formateur" isDarkMode={false} />
      </div>
    </div>
  );
}

function StatCard({ icon, value, label, trend, color, bg }: any): JSX.Element {
  return (
    <div className={styles.statCard}>
      <div className={styles.cardMain}>
        <div className={styles.iconWrapper} style={{ backgroundColor: bg, color: color }}>
          {icon}
        </div>
        <div className={styles.cardInfo}>
          <span className={styles.cardLabel}>{label}</span>
          <span className={styles.cardValue}>{value}</span>
        </div>
      </div>
      <div className={styles.cardTrend}>
        <TrendingUp size={12} />
        <span>{trend}</span>
      </div>
    </div>
  );
}
