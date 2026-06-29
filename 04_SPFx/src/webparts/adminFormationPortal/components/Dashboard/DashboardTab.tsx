import * as React from 'react';
import { LayoutDashboard, LayoutGrid, BookOpen, Users, Settings, ChevronRight, BarChart2, CheckCircle, Calendar, Shield, Activity, AlertTriangle, Download, HelpCircle } from 'lucide-react';
import * as XLSX from 'xlsx';
import styles from '../AdminFormationPortal.module.scss';
import StatsCards from './StatsCards';
import PlotlyDashboard from '../../../../shared/components/Charts/PlotlyDashboard';
import RecentActivities from './RecentActivities';
import { IActivity } from './IRecentActivitiesProps';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import { IntegrationService } from '../../../../shared/services/IntegrationService';
import GuidePdfViewer from '../../../../components/GuidePdfViewer/GuidePdfViewer';

export interface IDashboardTabProps {
  stats?: any;
  activities?: IActivity[];
}

export default function DashboardTab({ stats = {}, activities = [] }: IDashboardTabProps): JSX.Element {
  const { pushView } = usePortalFlow();
  const [showGuideModal, setShowGuideModal] = React.useState(false);
  const [auditStats, setAuditStats] = React.useState<any>(null);
  const [auditLoading, setAuditLoading] = React.useState(true);

  // ── Dynamic Modules Activation ──
  const [activeModules, setActiveModules] = React.useState<any>({
    moduleCatalogue: true,
    moduleSessions: true,
    moduleFormateurs: true,
    moduleCertificats: true,
    moduleApprobations: true,
    moduleAnalytics: true
  });

  const loadActiveModules = () => {
    const savedSettings = localStorage.getItem('skillflow_admin_settings');
    if (savedSettings) {
      try {
        const settings = JSON.parse(savedSettings);
        setActiveModules({
          moduleCatalogue: settings.moduleCatalogue !== false,
          moduleSessions: settings.moduleSessions !== false,
          moduleFormateurs: settings.moduleFormateurs !== false,
          moduleCertificats: settings.moduleCertificats !== false,
          moduleApprobations: settings.moduleApprobations !== false,
          moduleAnalytics: settings.moduleAnalytics !== false
        });
      } catch (e) {}
    }
  };

  React.useEffect(() => {
    loadActiveModules();
    window.addEventListener('skillflow-settings-change', loadActiveModules);
    return () => {
      window.removeEventListener('skillflow-settings-change', loadActiveModules);
    };
  }, []);

  React.useEffect(() => {
    void (async () => {
      try {
        const data = await IntegrationService.getAuditStats();
        setAuditStats(data);
      } catch (err) {
        console.warn('[DashboardTab] Could not load audit stats:', err);
      } finally {
        setAuditLoading(false);
      }
    })();
  }, []);

  // 🔥 EXPORT EXCEL — Dashboard Admin
  const exportToExcel = () => {
    const filename = `Dashboard_Admin_${new Date().toISOString().split('T')[0]}.xlsx`;
    const workbook = XLSX.utils.book_new();

    // Feuille 1 — Synthèse KPIs
    const kpiData = [
      { 'Indicateur': 'Formations totales',     'Valeur': stats.formations ?? 0,         'Unité': 'Formations' },
      { 'Indicateur': 'Sessions',                'Valeur': stats.sessions ?? 0,           'Unité': 'Sessions' },
      { 'Indicateur': 'Formateurs',              'Valeur': stats.formateurs ?? 0,         'Unité': 'Personnes' },
      { 'Indicateur': 'Certificats délivrés',    'Valeur': stats.certificats ?? 0,        'Unité': 'Certificats' },
      { 'Indicateur': 'Inscriptions',            'Valeur': stats.inscriptions ?? 0,       'Unité': 'Participants' },
      { 'Indicateur': 'Certificats en attente',  'Valeur': stats.certificatsAttente ?? 0, 'Unité': 'Certificats' },
      { 'Indicateur': 'Budget du mois',          'Valeur': stats.budgetMois ?? 0,         'Unité': 'DT' }
    ];
    const ws1 = XLSX.utils.json_to_sheet(kpiData);
    ws1['!cols'] = [{ wch: 28 }, { wch: 15 }, { wch: 15 }];
    XLSX.utils.book_append_sheet(workbook, ws1, 'Synthèse KPIs');

    // Feuille 2 — Audit & Sécurité
    if (auditStats) {
      const auditData = [
        { 'Métrique': 'Total transactions',    'Valeur': auditStats.total ?? 0 },
        { 'Métrique': 'Succès',                'Valeur': auditStats.success ?? 0 },
        { 'Métrique': 'Bloquées (Sentinel IA)', 'Valeur': auditStats.blocked ?? 0 },
        { 'Métrique': 'Échecs',                'Valeur': auditStats.failed ?? 0 },
        { 'Métrique': 'Dernières 24h',         'Valeur': auditStats.last24h ?? 0 },
        { 'Métrique': 'Latence moyenne (ms)',  'Valeur': auditStats.avgDuration ?? 0 }
      ];
      const ws2 = XLSX.utils.json_to_sheet(auditData);
      ws2['!cols'] = [{ wch: 28 }, { wch: 15 }];
      XLSX.utils.book_append_sheet(workbook, ws2, 'Audit & Sécurité');
    }

    // Feuille 3 — Activités Récentes
    if (activities && activities.length > 0) {
      const actData = activities.map((a: IActivity) => ({
        'Action':        a.action,
        'Détails':       a.details,
        'Date':          new Date(a.date).toLocaleString('fr-FR'),
        'Utilisateur':   a.user
      }));
      const ws3 = XLSX.utils.json_to_sheet(actData);
      ws3['!cols'] = [{ wch: 30 }, { wch: 30 }, { wch: 22 }, { wch: 22 }];
      XLSX.utils.book_append_sheet(workbook, ws3, 'Activités Récentes');
    }

    XLSX.writeFile(workbook, filename);
    console.log('✅ Export Excel Dashboard Admin:', filename);
  };

  const navTiles = [
    { id: 'approbations', label: 'Approbations', icon: CheckCircle, color: '#05CD99', desc: 'Demandes en attente', disabled: !activeModules.moduleApprobations },
    { id: 'catalogue', label: 'Catalogue', icon: BookOpen, color: '#4318FF', desc: 'Gestion du catalogue global', disabled: !activeModules.moduleCatalogue },
    { id: 'sessions', label: 'Sessions', icon: Calendar, color: '#F5A623', desc: 'Planification des sessions', disabled: !activeModules.moduleSessions },
    { id: 'user-management', label: 'Utilisateurs', icon: Users, color: '#E8610A', desc: 'Gestion des accès', disabled: false },
    { id: 'formateurs', label: 'Formateurs', icon: Users, color: '#1B2559', desc: 'Gestion du staff', disabled: !activeModules.moduleFormateurs },
    { id: 'analytics', label: 'Analytiques & BI', icon: BarChart2, color: '#8b5cf6', desc: 'KPIs & Rapports Power BI', disabled: !activeModules.moduleAnalytics },
    { id: 'settings', label: 'Configuration', icon: Settings, color: '#707EAE', desc: 'Paramètres système', disabled: false }
  ];

  return (
    <div className={styles.dashboardContainer}>
      {/* Header Dashboard Premium */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '16px', justifyContent: 'space-between', alignItems: 'center', marginBottom: '32px' }}>
         <div>
            <h2 style={{ margin: 0, fontSize: '24px', fontWeight: 800, color: '#1B2559', display: 'flex', alignItems: 'center', gap: '12px' }}>
              <LayoutDashboard size={28} color="#F5A623" />
              Pilotage des Formations
            </h2>
            <p style={{ margin: '4px 0 0 0', color: '#707EAE', fontSize: '14px', fontWeight: 500 }}>
              Gestion centralisée et supervision de l&apos;écosystème SkillFlow
            </p>
         </div>

          <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
            <div className={styles.syncBadge} style={{ display: 'flex', gap: '12px', alignItems: 'center', backgroundColor: '#fff', padding: '8px 16px', borderRadius: '20px', border: '1px solid #E0E5F2' }}>
               <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#05CD99', fontSize: '13px', fontWeight: 700 }}>
                 <div style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#05CD99' }}></div>
                 Synchronisation Live
               </div>
               <div style={{ width: '1px', height: '16px', backgroundColor: '#E0E5F2' }}></div>
               <span style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 600 }}>Données SharePoint</span>
            </div>
            <button
              onClick={exportToExcel}
              title="Exporter le tableau de bord en Excel"
              style={{
                background: 'linear-gradient(135deg, #05CD99 0%, #00a86b 100%)',
                color: '#fff',
                border: 'none',
                padding: '10px 18px',
                borderRadius: '20px',
                cursor: 'pointer',
                fontWeight: 700,
                fontSize: '13px',
                display: 'flex',
                gap: '8px',
                alignItems: 'center',
                boxShadow: '0 4px 12px rgba(5,205,153,0.3)',
                transition: 'all 0.3s ease'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.transform = 'translateY(-2px)';
                e.currentTarget.style.boxShadow = '0 6px 18px rgba(5,205,153,0.45)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 4px 12px rgba(5,205,153,0.3)';
              }}
            >
              <Download size={15} />
              Exporter Excel
            </button>
         </div>
      </div>

      {/* Navigation Hub */}
      <div className={styles.navHub}>
        <div className={styles.hubHeader}>
          <LayoutGrid size={18} />
          <h3>Actions de Pilotage</h3>
        </div>
        <div className={styles.hubGrid}>
          {navTiles.map(tile => (
            <button 
              key={tile.id} 
              className={`${styles.hubTile} ${tile.disabled ? styles.disabledTile : ''}`} 
              onClick={() => !tile.disabled && pushView(tile.id)}
              disabled={tile.disabled}
            >
              <div className={styles.tileIcon} style={{ backgroundColor: tile.disabled ? '#F4F7FE' : `${tile.color}15`, color: tile.color }}>
                <tile.icon size={22} />
              </div>
              <div className={styles.tileInfo}>
                <span className={styles.tileLabel}>{tile.label}</span>
                <span className={styles.tileDesc}>{tile.desc}</span>
              </div>
              {!tile.disabled && <ChevronRight size={18} className={styles.tileArrow} />}
            </button>
          ))}
        </div>
      </div>

      <StatsCards stats={stats} />

      <PlotlyDashboard stats={stats} />

      {/* ═══ AUDIT & SÉCURITÉ PANEL ═══ */}
      <div style={{
        marginTop: '32px',
        background: 'linear-gradient(135deg, #111C44 0%, #1B2559 100%)',
        borderRadius: '24px',
        padding: '32px',
        color: 'white',
        position: 'relative',
        overflow: 'hidden'
      }}>
        {/* Decorative background */}
        <div style={{ position: 'absolute', top: '-30px', right: '-30px', width: '150px', height: '150px', background: 'rgba(67, 24, 255, 0.2)', borderRadius: '50%', filter: 'blur(30px)' }}></div>
        <div style={{ position: 'absolute', bottom: '-20px', left: '30%', width: '100px', height: '100px', background: 'rgba(5, 205, 153, 0.15)', borderRadius: '50%', filter: 'blur(20px)' }}></div>

        <div style={{ position: 'relative', zIndex: 1 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '24px' }}>
            <div style={{ background: 'rgba(255,255,255,0.1)', padding: '14px', borderRadius: '16px', backdropFilter: 'blur(10px)' }}>
              <Shield size={28} color="#05CD99" />
            </div>
            <div>
              <h3 style={{ margin: 0, fontSize: '20px', fontWeight: 800, letterSpacing: '-0.3px' }}>
                Journal de Sécurité & Audit
              </h3>
              <p style={{ margin: '4px 0 0 0', opacity: 0.7, fontSize: '13px' }}>
                Traçabilité des transactions — Liste SharePoint <code style={{ background: 'rgba(255,255,255,0.1)', padding: '2px 6px', borderRadius: '4px', fontSize: '11px' }}>IntegrationLogs</code>
              </p>
            </div>
          </div>

          {auditLoading ? (
            <div style={{ textAlign: 'center', padding: '30px', opacity: 0.6 }}>
              Chargement du journal d'audit...
            </div>
          ) : auditStats ? (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: '16px' }}>
              {/* Total Transactions */}
              <div style={{ background: 'rgba(255,255,255,0.08)', borderRadius: '16px', padding: '20px', backdropFilter: 'blur(10px)', border: '1px solid rgba(255,255,255,0.1)' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                  <Activity size={18} color="#A3AED0" />
                  <span style={{ fontSize: '12px', fontWeight: 600, color: '#A3AED0', textTransform: 'uppercase' }}>Transactions</span>
                </div>
                <div style={{ fontSize: '32px', fontWeight: 800 }}>{auditStats.total}</div>
                <div style={{ fontSize: '11px', color: '#A3AED0', marginTop: '4px' }}>total enregistrées</div>
              </div>

              {/* Success */}
              <div style={{ background: 'rgba(5, 205, 153, 0.12)', borderRadius: '16px', padding: '20px', border: '1px solid rgba(5, 205, 153, 0.2)' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                  <CheckCircle size={18} color="#05CD99" />
                  <span style={{ fontSize: '12px', fontWeight: 600, color: '#05CD99', textTransform: 'uppercase' }}>Succès</span>
                </div>
                <div style={{ fontSize: '32px', fontWeight: 800, color: '#05CD99' }}>{auditStats.success}</div>
                <div style={{ fontSize: '11px', color: '#A3AED0', marginTop: '4px' }}>validées avec succès</div>
              </div>

              {/* Blocked */}
              <div style={{ background: 'rgba(245, 166, 35, 0.12)', borderRadius: '16px', padding: '20px', border: '1px solid rgba(245, 166, 35, 0.2)' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                  <AlertTriangle size={18} color="#F5A623" />
                  <span style={{ fontSize: '12px', fontWeight: 600, color: '#F5A623', textTransform: 'uppercase' }}>Bloquées</span>
                </div>
                <div style={{ fontSize: '32px', fontWeight: 800, color: '#F5A623' }}>{auditStats.blocked}</div>
                <div style={{ fontSize: '11px', color: '#A3AED0', marginTop: '4px' }}>par Sentinel IA</div>
              </div>

              {/* Failed */}
              <div style={{ background: 'rgba(232, 97, 10, 0.12)', borderRadius: '16px', padding: '20px', border: '1px solid rgba(232, 97, 10, 0.2)' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                  <AlertTriangle size={18} color="#E8610A" />
                  <span style={{ fontSize: '12px', fontWeight: 600, color: '#E8610A', textTransform: 'uppercase' }}>Échecs</span>
                </div>
                <div style={{ fontSize: '32px', fontWeight: 800, color: '#E8610A' }}>{auditStats.failed}</div>
                <div style={{ fontSize: '11px', color: '#A3AED0', marginTop: '4px' }}>erreurs détectées</div>
              </div>

              {/* Last 24h */}
              <div style={{ background: 'rgba(67, 24, 255, 0.15)', borderRadius: '16px', padding: '20px', border: '1px solid rgba(67, 24, 255, 0.25)' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                  <Activity size={18} color="#7551FF" />
                  <span style={{ fontSize: '12px', fontWeight: 600, color: '#7551FF', textTransform: 'uppercase' }}>Dernières 24h</span>
                </div>
                <div style={{ fontSize: '32px', fontWeight: 800, color: '#7551FF' }}>{auditStats.last24h}</div>
                <div style={{ fontSize: '11px', color: '#A3AED0', marginTop: '4px' }}>transactions récentes</div>
              </div>

              {/* Avg Duration */}
              <div style={{ background: 'rgba(255,255,255,0.08)', borderRadius: '16px', padding: '20px', border: '1px solid rgba(255,255,255,0.1)' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                  <Activity size={18} color="#A3AED0" />
                  <span style={{ fontSize: '12px', fontWeight: 600, color: '#A3AED0', textTransform: 'uppercase' }}>Latence moy.</span>
                </div>
                <div style={{ fontSize: '32px', fontWeight: 800 }}>{auditStats.avgDuration}<span style={{ fontSize: '14px', fontWeight: 600, opacity: 0.6 }}>ms</span></div>
                <div style={{ fontSize: '11px', color: '#A3AED0', marginTop: '4px' }}>temps de réponse</div>
              </div>
            </div>
          ) : (
            <div style={{ textAlign: 'center', padding: '20px', opacity: 0.5, fontSize: '13px' }}>
              Aucune donnée d'audit disponible. Les transactions seront journalisées automatiquement.
            </div>
          )}

          {/* Systems breakdown */}
          {auditStats && auditStats.bySystems && Object.keys(auditStats.bySystems).length > 0 && (
            <div style={{ marginTop: '20px', display: 'flex', flexWrap: 'wrap', gap: '10px' }}>
              {Object.entries(auditStats.bySystems).map(([sys, count]) => (
                <div key={sys} style={{
                  background: 'rgba(255,255,255,0.06)',
                  padding: '8px 16px',
                  borderRadius: '20px',
                  fontSize: '12px',
                  fontWeight: 700,
                  border: '1px solid rgba(255,255,255,0.1)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px'
                }}>
                  <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: sys === 'Sentinel' ? '#05CD99' : sys === 'SharePoint' ? '#4318FF' : '#F5A623' }}></span>
                  {sys}: <span style={{ color: '#05CD99' }}>{count as number}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      <div style={{ marginTop: '32px' }}>
        <RecentActivities activities={activities} />
      </div>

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
              (e.target as HTMLButtonElement).style.transform = 'scale(1.05)';
              (e.target as HTMLButtonElement).style.boxShadow = '0 4px 12px rgba(0,0,0,0.2)';
            }}
            onMouseLeave={(e) => {
              (e.target as HTMLButtonElement).style.transform = 'scale(1)';
              (e.target as HTMLButtonElement).style.boxShadow = 'none';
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
        guideTitle="Guide Complet SkillFlow - Administrateur"
        guidePath="./guides_pdf/Guide_SkillFlow_Administrator_Enhanced.pdf"
        roleType="admin"
      />
    </div>
  );
}
