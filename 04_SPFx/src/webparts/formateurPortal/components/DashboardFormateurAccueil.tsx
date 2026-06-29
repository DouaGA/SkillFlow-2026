/**
 * DashboardFormateurAccueil.tsx
 * Page d'accueil Formateur avec navigation par boutons
 * Affiche des données RÉELLES depuis SharePoint (sessions, participants, propositions)
 */

import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { ChevronRight, TrendingUp, Calendar, Users, FileText, BookOpen, PieChart, Sparkles, HelpCircle, Download, Loader2, Clock, Award, AlertCircle } from 'lucide-react';
import styles from './DashboardFormateurAccueil.module.scss';
import GuidePdfViewer from '../../../components/GuidePdfViewer/GuidePdfViewer';
import { SessionService, ISession } from '../../../shared/services/SessionService';
import { EmployeService } from '../../../shared/services/EmployeService';
import { SharePointContext } from '../../../shared/context/SharePointContext';
import { PnPService } from '../../../shared/services/PnPService';

interface IDashboardFormateurAccueilProps {
  onNavigate?: (tab: string) => void;
  context?: any;
}

interface IFormateurDashboardData {
  sessionsCount: number;
  sessionsThisMonth: number;
  pendingProposals: ISession[];
  totalParticipants: number;
  completedSessions: number;
  userName: string;
}

export default function DashboardFormateurAccueil(props: IDashboardFormateurAccueilProps): JSX.Element {
  const [showGuideModal, setShowGuideModal] = useState(false);
  const [loading, setLoading] = useState(true);
  const { initialized, userProfile } = useContext(SharePointContext);
  const [dashData, setDashData] = useState<IFormateurDashboardData>({
    sessionsCount: 0,
    sessionsThisMonth: 0,
    pendingProposals: [],
    totalParticipants: 0,
    completedSessions: 0,
    userName: 'Formateur'
  });

  useEffect(() => {
    let isMounted = true;
    const loadDashboardData = async () => {
      if (!initialized) return;
      try {
        setLoading(true);

        // Get formateur profile
        const spUser = userProfile || (props.context?.pageContext?.user);
        let email = spUser?.Email || spUser?.email || spUser?.loginName;
        let displayName = spUser?.Title || spUser?.displayName || 'Formateur';

        // Identity override for developer testing
        if (email && email.toLowerCase().trim() === 'd.galai@yml6b.onmicrosoft.com') {
          const simulatedRole = sessionStorage.getItem('SKILLFLOW_SIMULATED_ROLE');
          if (simulatedRole === 'Formateur') {
            email = 'Training_User1@yml6b.onmicrosoft.com';
            displayName = 'doua galai';
          }
        }
        
        let fetchedProfile = null;
        if ((!userProfile || !userProfile.Id || userProfile.Email.toLowerCase().trim() === 'd.galai@yml6b.onmicrosoft.com') && email) {
          fetchedProfile = await EmployeService.getEmployeByEmail(email);
        }
        
        const mySkillFlowId = userProfile?.Id || fetchedProfile?.Id || 0;
        const myName = userProfile?.Title || fetchedProfile?.Title || displayName;

        // Fetch all sessions
        const allSessions = await SessionService.getAllSessions(true);
        
        let spUserId = 0;
        try {
          const currentSpUser = await PnPService.getCurrentUser();
          spUserId = currentSpUser?.Id || 0;
        } catch (e) {
          spUserId = (spUser as any)?.Id || (spUser as any)?.id || 0;
        }

        // Filter sessions for this formateur
        const mySessions = allSessions.filter(s => {
          const isMySFId = mySkillFlowId > 0 && ((s.FormateurId === mySkillFlowId) || ((s as any).TrainerId === mySkillFlowId));
          const isMySPId = spUserId > 0 && ((s.FormateurId === spUserId) || ((s as any).TrainerId === spUserId));
          const isMyName = s.FormateurNom && myName && s.FormateurNom.toLowerCase().includes(myName.toLowerCase());
          return isMySFId || isMySPId || isMyName;
        });

        // Calculate stats
        const now = new Date();
        const currentMonth = now.getMonth();
        const currentYear = now.getFullYear();

        const sessionsThisMonth = mySessions.filter(s => {
          if (!s.DateDebut) return false;
          const d = new Date(s.DateDebut);
          return d.getMonth() === currentMonth && d.getFullYear() === currentYear;
        }).length;

        const pendingProposals = mySessions.filter(s => s.Statut === 'Proposée');

        const completedSessions = mySessions.filter(s => {
          const st = (s.Statut || '').toLowerCase();
          return st === 'terminée' || st === 'completed';
        }).length;

        const totalParticipants = mySessions.reduce((acc, s) => acc + (s.PlacesOccupees || 0), 0);

        if (isMounted) {
          setDashData({
            sessionsCount: mySessions.length,
            sessionsThisMonth,
            pendingProposals,
            totalParticipants,
            completedSessions,
            userName: myName.split(' ')[0] || 'Formateur'
          });
        }
      } catch (err) {
        console.error('[DashboardFormateur] Error loading data:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    void loadDashboardData();
    return () => { isMounted = false; };
  }, [initialized, userProfile]);

  const navItems = [
    {
      id: 'planning',
      title: 'Planification',
      desc: 'Gérer votre planning de formations',
      icon: <Calendar size={32} />,
      color: '#05CD99',
      accent: 'rgba(5, 205, 153, 0.1)'
    },
    {
      id: 'participants',
      title: 'Participants',
      desc: 'Gérer les présences et évaluations',
      icon: <Users size={32} />,
      color: '#4318FF',
      accent: 'rgba(67, 24, 255, 0.1)'
    },
    {
      id: 'supports',
      title: 'Supports',
      desc: 'Créer et gérer les supports pédagogiques',
      icon: <FileText size={32} />,
      color: '#F5A623',
      accent: 'rgba(245, 166, 35, 0.1)'
    },

    {
      id: 'analytics',
      title: 'Statistiques',
      desc: 'Analyser les performances et feedback',
      icon: <PieChart size={32} />,
      color: '#FF6B6B',
      accent: 'rgba(255, 107, 107, 0.1)'
    },
    {
      id: 'aigenerator',
      title: 'Générateur IA',
      desc: 'Créer des supports avec l\'IA',
      icon: <Sparkles size={32} />,
      color: '#9333EA',
      accent: 'rgba(147, 51, 234, 0.1)'
    }
  ];

  return (
    <div className={styles.accueil}>
      {/* Hero Section */}
      <div className={styles.welcomeCard}>
        <div className={styles.welcomeContent}>
          <div className={styles.badgeWrapper}>
            <span className={styles.statusBadge}><TrendingUp size={12} /> Portail Formateur — 2026</span>
          </div>
          <h1 className={styles.welcomeTitle}>
            Bienvenue, {loading ? 'Formateur' : dashData.userName}
          </h1>
          <p className={styles.welcomeText}>
            Gérez vos formations et suivez l'engagement de vos participants. 
            Explorez les outils disponibles ci-dessous.
          </p>
        </div>
        <div className={styles.welcomeVisual}>
          <BookOpen size={140} color="rgba(255,255,255,0.15)" />
        </div>
      </div>

      {/* KPI Stats Row */}
      <section style={{ marginBottom: '32px' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px' }}>
          <div style={{
            background: 'white', borderRadius: '20px', padding: '24px',
            border: '1px solid #E0E5F2', boxShadow: '0 4px 12px rgba(0,0,0,0.02)',
            display: 'flex', alignItems: 'center', gap: '16px'
          }}>
            <div style={{
              width: '48px', height: '48px', borderRadius: '14px',
              background: '#F4F7FE', display: 'flex', alignItems: 'center', justifyContent: 'center'
            }}>
              <Calendar size={22} color="#4318FF" />
            </div>
            <div>
              <div style={{ fontSize: '24px', fontWeight: 900, color: '#1B2559' }}>
                {loading ? <Loader2 size={20} style={{ animation: 'spin 1s linear infinite' }} /> : dashData.sessionsCount}
              </div>
              <div style={{ fontSize: '13px', fontWeight: 600, color: '#A3AED0' }}>Sessions totales</div>
            </div>
          </div>

          <div style={{
            background: 'white', borderRadius: '20px', padding: '24px',
            border: '1px solid #E0E5F2', boxShadow: '0 4px 12px rgba(0,0,0,0.02)',
            display: 'flex', alignItems: 'center', gap: '16px'
          }}>
            <div style={{
              width: '48px', height: '48px', borderRadius: '14px',
              background: '#E6FAF5', display: 'flex', alignItems: 'center', justifyContent: 'center'
            }}>
              <Clock size={22} color="#05CD99" />
            </div>
            <div>
              <div style={{ fontSize: '24px', fontWeight: 900, color: '#1B2559' }}>
                {loading ? <Loader2 size={20} style={{ animation: 'spin 1s linear infinite' }} /> : dashData.sessionsThisMonth}
              </div>
              <div style={{ fontSize: '13px', fontWeight: 600, color: '#A3AED0' }}>Ce mois-ci</div>
            </div>
          </div>

          <div style={{
            background: 'white', borderRadius: '20px', padding: '24px',
            border: '1px solid #E0E5F2', boxShadow: '0 4px 12px rgba(0,0,0,0.02)',
            display: 'flex', alignItems: 'center', gap: '16px'
          }}>
            <div style={{
              width: '48px', height: '48px', borderRadius: '14px',
              background: '#FFF5E6', display: 'flex', alignItems: 'center', justifyContent: 'center'
            }}>
              <Users size={22} color="#F5A623" />
            </div>
            <div>
              <div style={{ fontSize: '24px', fontWeight: 900, color: '#1B2559' }}>
                {loading ? <Loader2 size={20} style={{ animation: 'spin 1s linear infinite' }} /> : dashData.totalParticipants}
              </div>
              <div style={{ fontSize: '13px', fontWeight: 600, color: '#A3AED0' }}>Participants</div>
            </div>
          </div>

          <div style={{
            background: 'white', borderRadius: '20px', padding: '24px',
            border: '1px solid #E0E5F2', boxShadow: '0 4px 12px rgba(0,0,0,0.02)',
            display: 'flex', alignItems: 'center', gap: '16px'
          }}>
            <div style={{
              width: '48px', height: '48px', borderRadius: '14px',
              background: '#F1EBFF', display: 'flex', alignItems: 'center', justifyContent: 'center'
            }}>
              <Award size={22} color="#8A3FFC" />
            </div>
            <div>
              <div style={{ fontSize: '24px', fontWeight: 900, color: '#1B2559' }}>
                {loading ? <Loader2 size={20} style={{ animation: 'spin 1s linear infinite' }} /> : dashData.completedSessions}
              </div>
              <div style={{ fontSize: '13px', fontWeight: 600, color: '#A3AED0' }}>Terminées</div>
            </div>
          </div>
        </div>
      </section>

      {/* Pending Proposals Section — only show if there are pending proposals */}
      {!loading && dashData.pendingProposals.length > 0 && (
        <section className={styles.proposalsSection} style={{ marginBottom: '32px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <h2 className={styles.sectionTitle} style={{ margin: 0 }}>Propositions en attente</h2>
            <span style={{ fontSize: '12px', fontWeight: 600, color: '#EE5D50', backgroundColor: '#FFF5F5', padding: '4px 12px', borderRadius: '20px', border: '1px solid #FED7D7' }}>
              {dashData.pendingProposals.length} action{dashData.pendingProposals.length > 1 ? 's' : ''} requise{dashData.pendingProposals.length > 1 ? 's' : ''}
            </span>
          </div>
          
          <div className={styles.proposalsAlert} style={{ 
            background: 'linear-gradient(135deg, #FF6B6B 0%, #EE5D50 100%)', 
            borderRadius: '20px', 
            padding: '24px', 
            color: 'white', 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'space-between',
            boxShadow: '0 10px 25px rgba(238, 93, 80, 0.25)'
          }}>
            <div>
              <h3 style={{ margin: '0 0 8px 0', fontSize: '18px', fontWeight: 800 }}>
                <AlertCircle size={18} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                {dashData.pendingProposals.length} session{dashData.pendingProposals.length > 1 ? 's' : ''} en attente de validation
              </h3>
              <div style={{ margin: 0, opacity: 0.9, fontSize: '14px' }}>
                {dashData.pendingProposals.slice(0, 3).map((s, i) => (
                  <span key={s.Id}>
                    {i > 0 ? ' • ' : ''}
                    {s.FormationTitre || s.Title}
                  </span>
                ))}
                {dashData.pendingProposals.length > 3 && <span> et {dashData.pendingProposals.length - 3} autre(s)</span>}
              </div>
            </div>
            <button 
              onClick={() => props.onNavigate?.('planning')}
              style={{ 
                background: 'white', 
                color: '#EE5D50', 
                border: 'none', 
                padding: '12px 24px', 
                borderRadius: '12px', 
                fontWeight: 800, 
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                whiteSpace: 'nowrap',
                flexShrink: 0
              }}
            >
              Voir les demandes <ChevronRight size={18} />
            </button>
          </div>
        </section>
      )}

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
          <button className={styles.quickActionBtn} onClick={() => props.onNavigate?.('planning')}>
            <span className={styles.qaLabel}>Voir mon planning</span>
            <span className={styles.qaBadge}>{loading ? '…' : dashData.sessionsThisMonth}</span>
          </button>
          <button className={styles.quickActionBtn} onClick={() => props.onNavigate?.('participants')}>
            <span className={styles.qaLabel}>Gérer les participants</span>
            <span className={styles.qaBadge}>{loading ? '…' : dashData.totalParticipants}</span>
          </button>
          <button className={styles.quickActionBtn} onClick={() => props.onNavigate?.('analytics')}>
            <span className={styles.qaLabel}>Voir les stats</span>
            <span className={styles.qaBadge}>{loading ? '…' : dashData.completedSessions}</span>
          </button>
        </div>
      </section>

      {/* Guide d'Utilisation en bas de page */}
      <div style={{ marginTop: '32px', background: 'linear-gradient(135deg, #1B2559 0%, #001f3f 100%)', borderRadius: '16px', padding: '24px', color: 'white', border: '1px solid rgba(255,255,255,0.1)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '20px', flexWrap: 'wrap' }}>
          <div style={{ flex: 1, minWidth: '250px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
              <HelpCircle size={24} color="#F5A623" />
              <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 'bold' }}>Besoin d'aide ?</h3>
            </div>
            <p style={{ margin: 0, fontSize: '14px', opacity: 0.9 }}>
              Consultez notre guide complet pour maîtriser toutes les fonctionnalités de votre espace SkillFlow Formateur.
            </p>
          </div>
          <button
            onClick={() => setShowGuideModal(true)}
            style={{
              padding: '12px 24px',
              background: 'white',
              color: '#1B2559',
              border: 'none',
              borderRadius: '8px',
              fontWeight: 'bold',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              whiteSpace: 'nowrap',
              transition: 'all 0.3s ease',
              fontSize: '14px',
              boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
            }}
            onMouseEnter={(e) => {
              (e.target as HTMLButtonElement).style.transform = 'scale(1.05)';
              (e.target as HTMLButtonElement).style.boxShadow = '0 6px 16px rgba(0,0,0,0.2)';
            }}
            onMouseLeave={(e) => {
              (e.target as HTMLButtonElement).style.transform = 'scale(1)';
              (e.target as HTMLButtonElement).style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
            }}
          >
            <Download size={18} />
            📖 Lire le Guide Formateur
          </button>
        </div>
      </div>

      {/* Guide PDF Modal */}
      <GuidePdfViewer
        isOpen={showGuideModal}
        onDismiss={() => setShowGuideModal(false)}
        guideTitle="Guide d'Utilisation - Espace Formateur"
        guidePath="./guides_pdf/Guide_SkillFlow_Trainer_Enhanced.pdf"
        roleType="trainer"
      />
    </div>
  );
}
