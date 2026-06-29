import * as React from 'react';
import { useState, useEffect, useContext, useMemo } from 'react';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { DemandeService } from '../../../../shared/services/DemandeService';
import { CertificatService } from '../../../../shared/services/CertificatService';
import { FormationService } from '../../../../shared/services/FormationService';
import { PnPService } from '../../../../shared/services/PnPService';
import { RecommandationService, IRecommandation } from '../../../../shared/services/RecommandationService';
import {
  Clock,
  BookOpen,
  Bot,
  ChevronRight,
  Sparkles,
  Zap,
  Award,
  TrendingUp,
  LayoutGrid,
  CheckCircle,
  FileText,
  MousePointer2,
  Star,
  Activity,
  Wallet,
  HelpCircle,
  Download
} from 'lucide-react';
import styles from './Accueil.module.scss';
import { type IDemande } from '../../../../shared/services/DemandeService';
import GuidePdfViewer from '../../../../components/GuidePdfViewer/GuidePdfViewer';

interface IAccueilProps {
  onNavigate?: (tab: string) => void;
}

export default function Accueil(props: IAccueilProps): JSX.Element {
  const { userProfile, initialized } = useContext(SharePointContext);
  const [demandes, setDemandes] = useState<IDemande[]>([]);
  const [certifCount, setCertifCount] = useState(0);

  const [loading, setLoading] = useState(true);
  const [progress, setProgress] = useState(0);
  const [realRecos, setRealRecos] = useState<IRecommandation[]>([]);
  const [showGuideModal, setShowGuideModal] = useState(false);

  const loadData = async (): Promise<void> => {
    if (!initialized || !userProfile?.Email) return;

    try {
      const userId = userProfile.Id || 0;
      const userEmail = userProfile.Email;

      const [userDemandes, userCertifs, , userInscriptions] = await Promise.all([
        DemandeService.getDemandesByEmploye(userId, userEmail),
        CertificatService.getCertificatsByEmploye(userId, userEmail),
        FormationService.getAcceptedFormations(),
        PnPService.queryList('SessionParticipants', { filter: `EmployeIdId eq ${userId} or EmployeId eq ${userId}` })
      ]);

      setDemandes(userDemandes || []);
      setCertifCount(userCertifs.length || 0);

      // Calculate Progress: (Inscriptions where Status is 'Attended' or 'Completed') / Target (5 per year)
      const attended = userInscriptions.filter((ins: any) =>
        ins.Status === 'Attended' || ins.Status === 'Completed' || ins.Present === true
      ).length;
      const target = 5;
      const prog = Math.min(100, Math.round((attended / target) * 100));
      setProgress(prog || 0);

      // Charger les vraies recommandations via l'IA
      try {
        const recos = await RecommandationService.recommander(userId, 3);
        setRealRecos(recos || []);
      } catch (e) {
        console.warn('Erreur chargement recommandations:', e);
      }
    } catch (err) {
      console.error('❌ [Accueil] Error loading dashboard data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    // Initial load
    void loadData();
  }, [initialized, userProfile?.Id, userProfile?.Email]);

  // IA Recommendations Engine
  const recommendedItems = useMemo(() => {
    if (!realRecos.length) return [];

    return realRecos.map((reco, idx) => ({
      id: reco.formation.Id,
      title: reco.formation.Title,
      category: reco.formation.Domaine || 'FORMATION',
      match: `${Math.round(reco.scoreTotal * 100)}%`,
      icon: idx === 0 ? '⚛️' : (idx === 1 ? '🤖' : '🎯'),
      desc: reco.raison || (reco.formation.Description ? (reco.formation.Description.substring(0, 80) + '...') : ''),
      priority: reco.priorite || 'Basse'
    }));
  }, [realRecos]);

  const userName = userProfile?.Title ? userProfile.Title.split(' ')[0] : 'Collaborateur';
  const pendingCount = (demandes || []).filter(d => ['Soumise', 'Approuvee_Manager', 'En attente RH'].includes(d.Status as any)).length;
  const approvedCount = (demandes || []).filter(d => d.Status === 'Acceptee' || d.Status === 'Approuvee_RH').length;

  // Budget calculations
  const totalSpent = (demandes || []).filter(d => d.Status === 'Acceptee').reduce((sum, d) => sum + (d.BudgetDemande || 0), 0);
  const totalConsumed = userProfile?.BudgetConsomme || totalSpent;
  const remainingBudget = Math.max(0, (userProfile?.BudgetAnnuel || 0) - totalConsumed);

  if (loading && !demandes.length) {
    return (
      <div className={styles.loader}>
        <Zap className={styles.spin} size={48} color="#F5A623" />
        <p style={{ marginTop: '16px', fontWeight: 700, color: '#1B2559' }}>Prélèvement de vos performances...</p>
      </div>
    );
  }

  return (
    <div className={styles.accueil}>

      {/* Hero Section */}
      <div className={styles.welcomeCard}>
        <div className={styles.welcomeContent}>
          <div className={styles.badgeWrapper}>
            <span className={styles.statusBadge}><Sparkles size={12} /> Objectifs BeeExpert — {new Date().getFullYear()}</span>
          </div>
          <h1 className={styles.welcomeTitle}>Ravi de vous revoir, {userName} !</h1>
          <p className={styles.welcomeText}>
            Votre parcours d'apprentissage est en bonne voie. Vous avez atteint <strong>{progress}%</strong> de vos objectifs annuels.
            {progress >= 80 ? ' Excellent travail !' : ' Continuez sur cette lancée !'}
          </p>
          <div className={styles.welcomeButtons}>
            <button
              className={styles.btnPrimary}
              onClick={() => props.onNavigate?.('catalogue')}
            >
              Explorer le catalogue <ChevronRight size={18} />
            </button>
            <button
              className={styles.btnSecondary}
              onClick={() => props.onNavigate?.('mesformations')}
            >
              Reprendre ma formation
            </button>
          </div>
        </div>
        <div className={styles.welcomeVisual}>
          <Bot size={140} color="rgba(255,255,255,0.15)" />
        </div>
      </div>

      {/* KPI Stats */}
      <div className={styles.statsGrid}>
        <StatItem icon={<Clock size={22} />} label="En attente" value={pendingCount} color="#F5A623" bg="rgba(245, 166, 35, 0.1)" />
        <StatItem icon={<CheckCircle size={22} />} label="Validées" value={approvedCount} color="#05CD99" bg="rgba(5, 205, 153, 0.1)" />
        <StatItem icon={<TrendingUp size={22} />} label="Budget Consommé" value={`${totalConsumed.toLocaleString()} DT`} color="#FF5151" bg="rgba(255, 81, 81, 0.1)" />
        <StatItem icon={<Zap size={22} />} label="Budget Restant" value={`${remainingBudget.toLocaleString()} DT`} color="#4318FF" bg="rgba(67, 24, 255, 0.1)" />
        <StatItem icon={<Award size={22} />} label="Certifications" value={certifCount} color="#0A192F" bg="rgba(10, 25, 47, 0.1)" />
      </div>

      {/* AI Recommendations */}
      <section className={styles.recoSection}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
          <div className={styles.actionIconContainer} style={{ background: '#F5A623', color: 'white' }}>
            <TrendingUp size={20} />
          </div>
          <h2 className={styles.panelTitle}>Suggéré pour vous par BeeIntelligence</h2>
        </div>

        <div className={styles.recoGrid}>
          {recommendedItems.length > 0 ? (
            recommendedItems.map((reco) => (
              <div key={reco.id} className={`${styles.recoCard} ${reco.priority === 'Haute' ? styles.recoHigh : (reco.priority === 'Moyenne' ? styles.recoMed : '')}`}>
                <div className={styles.recoBgIcon}>{reco.icon}</div>
                <div className={styles.recoBadge}>
                  <Zap size={10} /> {reco.category}
                </div>
                <div className={styles.priorityIndicator}>{reco.priority}</div>
                <h3 className={styles.recoTitle}>{reco.title}</h3>
                <p className={styles.recoDesc}>{reco.desc}</p>
                <div className={styles.recoMeta}>
                  <div className={styles.recoMatch}>
                    <Star size={14} fill="#05CD99" stroke="none" /> Match {reco.match}
                  </div>
                  <button className={styles.recoAction} onClick={() => props.onNavigate?.('catalogue')}>Détails</button>
                </div>
              </div>
            ))
          ) : (
            <div style={{ color: '#A3AED0', gridColumn: '1 / -1', padding: '40px', textAlign: 'center' }}>
              Synchronisation des recommandations en cours...
            </div>
          )}
        </div>
      </section>

      {/* Bottom Layout */}
      <div style={{ display: 'grid', gridTemplateColumns: 'minmax(300px, 1fr) 2fr', gap: '24px', marginTop: '48px' }}>
        <div className={styles.cardPanel}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
            <LayoutGrid size={18} color="#1B2559" />
            <h3 className={styles.panelTitle}>Accès rapides</h3>
          </div>
          <div className={styles.actionsList}>
            <QuickAction label="Mes inscriptions" icon={BookOpen} onClick={() => props.onNavigate?.('mesformations')} />
            <QuickAction label="Nouveau catalogue" icon={Sparkles} onClick={() => props.onNavigate?.('catalogue')} />
            <QuickAction label="Suivi de mes demandes" icon={FileText} onClick={() => props.onNavigate?.('mesdemandes')} />
            <QuickAction label="Mes Statistiques" icon={TrendingUp} onClick={() => props.onNavigate?.('analytics')} />
            <QuickAction label="Mon budget & Récompenses" icon={Wallet} onClick={() => props.onNavigate?.('budget')} />
            <QuickAction label="Mon profil de compétences" icon={Award} onClick={() => props.onNavigate?.('monprofil')} />
          </div>
        </div>

        <div className={styles.cardPanel}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <Activity size={18} color="#1B2559" />
              <h3 className={styles.panelTitle}>Activités Récentes</h3>
            </div>
            <button className={styles.textBtn} onClick={() => props.onNavigate?.('mesdemandes')}>Consulter l'historique</button>
          </div>

          <div className={styles.activityList}>
            {demandes.length === 0 ? (
              <div className={styles.emptyStateContainer}>
                <MousePointer2 size={32} />
                <p>Aucune activité récente pour le moment.</p>
              </div>
            ) : (
              demandes.slice(0, 4).map((d, i) => (
                <div key={i} className={styles.activityItem}>
                  <div className={styles.activityIcon}>
                    <FileText size={20} />
                  </div>
                  <div className={styles.activityDetails}>
                    <div style={{ fontWeight: 800, fontSize: '15px' }}>{d.FormationTitre || d.Title}</div>
                    <div style={{ fontSize: '13px', color: '#707EAE' }}>{d.DateSoumission ? new Date(d.DateSoumission).toLocaleDateString() : '—'}</div>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <div className={`${styles.statusDot} ${(styles as any)[(d.Status || '').toLowerCase().replace(' ', '')] || styles.soumise}`}></div>
                    <span style={{ fontSize: '12px', fontWeight: 800, textTransform: 'uppercase' }}>{d.Status}</span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Guide d'Utilisation en bas de page */}
      <div style={{ marginTop: '32px', background: 'linear-gradient(135deg, #1B2559 0%, #001f3f 100%)', borderRadius: '16px', padding: '24px', color: 'white', border: '1px solid rgba(255,255,255,0.1)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '20px', flexWrap: 'wrap' }}>
          <div style={{ flex: 1, minWidth: '250px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
              <HelpCircle size={24} color="#F5A623" />
              <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 'bold' }}>Besoin d'aide ?</h3>
            </div>
            <p style={{ margin: 0, fontSize: '14px', opacity: 0.9 }}>
              Consultez notre guide complet pour maîtriser toutes les fonctionnalités de votre espace SkillFlow Employé.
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
            📖 Lire le Guide Employé
          </button>
        </div>
      </div>

      {/* Guide PDF Modal */}
      <GuidePdfViewer
        isOpen={showGuideModal}
        onDismiss={() => setShowGuideModal(false)}
        guideTitle="Guide d'Utilisation - Espace Employé"
        guidePath="./guides_pdf/Guide_SkillFlow_Employee_Enhanced.pdf"
        roleType="employee"
      />
    </div>
  );
}

function StatItem({ icon, label, value, color, bg }: any) {
  return (
    <div className={styles.cardPanel} style={{ padding: '24px', display: 'flex', gap: '16px', alignItems: 'center' }}>
      <div style={{ width: '48px', height: '48px', borderRadius: '14px', background: bg, color: color, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        {icon}
      </div>
      <div>
        <div style={{ fontSize: '22px', fontWeight: 900 }}>{value}</div>
        <div style={{ fontSize: '12px', fontWeight: 700, color: '#A3AED0', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{label}</div>
      </div>
    </div>
  );
}

function QuickAction({ label, icon: Icon, onClick }: any) {
  return (
    <button className={styles.actionItem} onClick={onClick}>
      <div className={styles.actionIconContainer}>
        <Icon size={18} />
      </div>
      <span>{label}</span>
      <ChevronRight size={16} className={styles.arrow} />
    </button>
  );
}
