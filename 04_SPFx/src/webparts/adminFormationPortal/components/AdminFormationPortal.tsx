// @ts-nocheck
import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { SharePointProvider, SharePointContext } from '../../../shared/context/SharePointContext';
import { PortalFlowProvider, usePortalFlow } from '../../../shared/context/PortalFlowContext';
import { PortalLayoutV2 } from '../../../shared/components/LayoutV2/PortalLayoutV2';
import CatalogueManagerTab from './CatalogueManager/CatalogueManagerTab';
import SessionsTab from './Sessions/SessionsTab';
import CertificatsTab from './Certificats/CertificatsTab';
import FormateursTab from './Formateurs/FormateursTab';
import SettingsTab from './Settings/SettingsTab';
import DashboardTab from './Dashboard/DashboardTab';

import ApprouvationFormationsTab from './ApprouvationFormations/ApprouvationFormationsTab';
import { Plus, ArrowLeft, Shield } from 'lucide-react';
import styles from './AdminFormationPortal.module.scss';
import { UserManagementTab } from './UserManagement/UserManagementTab';
import { AdminGuard } from '../../../shared/components/AdminGuard/AdminGuard';
import { DashboardService } from '../../../shared/services/DashboardService';
import { ApprobationService } from '../../../shared/services/ApprobationService';
import { SessionService } from '../../../shared/services/SessionService';
import { FormateursService } from '../../../shared/services/FormateursService';
import { CertificatService } from '../../../shared/services/CertificatService';
import AnalyticsTab from './Analytics/AnalyticsTab';
import { IActivity } from './Dashboard/IRecentActivitiesProps';
import { RoleSimulator } from '../../../shared/components/Admin/RoleSimulator';


interface IAdminFormationPortalProps {
  context: any;
}

export default function AdminFormationPortal(props: IAdminFormationPortalProps): JSX.Element {
  const [theme, setTheme] = useState<'light' | 'dark'>('light');

  useEffect(() => {
    const applyTheme = (themeValue: string) => {
      setTheme(themeValue as any);
      if (themeValue === 'dark') {
        document.body.classList.add('skillflow-dark-mode');
      } else {
        document.body.classList.remove('skillflow-dark-mode');
      }
    };

    // Initialisation au chargement
    const savedSettings = localStorage.getItem('skillflow_admin_settings');
    if (savedSettings) {
      try {
        const settings = JSON.parse(savedSettings);
        applyTheme(settings.theme === 'dark' ? 'dark' : 'light');
      } catch (e) {}
    }

    // Écouteur pour les changements de thème en temps réel
    const handleThemeChange = (e: any) => {
      applyTheme(e.detail === 'dark' ? 'dark' : 'light');
    };

    window.addEventListener('skillflow-theme-change', handleThemeChange);
    
    return () => {
      window.removeEventListener('skillflow-theme-change', handleThemeChange);
    };
  }, []);

  return (
    <SharePointProvider context={props.context}>
      <PortalFlowProvider initialView="dashboard">
        <AdminGuard>
          <div data-theme={theme} className={styles.adminFormationPortal}>
             <AdminFormationPortalContent {...props} theme={theme} />
          </div>
        </AdminGuard>
      </PortalFlowProvider>
    </SharePointProvider>
  );
}

function AdminFormationPortalContent(props: IAdminFormationPortalProps & { theme: string }): JSX.Element {
  const { currentView, pushView } = usePortalFlow();
  const { initialized } = useContext(SharePointContext);

  // ── Live KPI State ──────────────────────────────────────────────────────────
  const [dashboardData, setDashboardData] = useState<any>(null);
  const [recentActivities, setRecentActivities] = useState<IActivity[]>([]);
  const [loadingKPIs, setLoadingKPIs] = useState(false);

  // ── Dynamic Modules Activation ──
  const [activeModules, setActiveModules] = useState<any>({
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

  useEffect(() => {
    loadActiveModules();
    window.addEventListener('skillflow-settings-change', loadActiveModules);
    return () => {
      window.removeEventListener('skillflow-settings-change', loadActiveModules);
    };
  }, []);

  const renderViewWithGuard = (moduleKey: string, component: JSX.Element) => {
    if (!activeModules[moduleKey]) {
      return (
        <div style={{
          background: 'white', borderRadius: '24px', padding: '60px 40px',
          border: '1px solid #E0E5F2', textAlign: 'center', boxShadow: '0 10px 30px rgba(0,0,0,0.02)',
          display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
          animation: 'fadeIn 0.3s ease-out'
        }}>
          <div style={{
            background: '#FFEBEB', color: '#EE5D50', padding: '20px',
            borderRadius: '24px', marginBottom: '24px', display: 'flex', alignItems: 'center', justifyContent: 'center'
          }}>
            <Shield size={40} />
          </div>
          <h2 style={{ margin: '0 0 12px 0', fontSize: '24px', fontWeight: 800, color: '#1B2559' }}>
            Module désactivé
          </h2>
          <p style={{ margin: '0 0 32px 0', color: '#A3AED0', fontSize: '15px', fontWeight: 500, maxWidth: '460px', lineHeight: '1.6' }}>
            Ce module a été temporairement désactivé par l'administrateur dans les paramètres globaux du système.
          </p>
          <button
            onClick={() => pushView('settings')}
            style={{
              padding: '14px 28px', border: 'none', borderRadius: '14px',
              background: '#4318FF', color: 'white', fontWeight: 700, fontSize: '15px',
              cursor: 'pointer', boxShadow: '0 10px 25px rgba(67, 24, 255, 0.25)',
              transition: 'all 0.2s'
            }}
          >
            Aller aux paramètres
          </button>
        </div>
      );
    }
    return component;
  };

  useEffect(() => {
    if (!initialized) return;
    void loadDashboardData();
  }, [initialized]);

  const loadDashboardData = async () => {
    try {
      setLoadingKPIs(true);

      // Parallel: fetch dashboard KPIs + recent activities
      const [data, approbations, sessionsRaw, formateursData, certificatsStats] = await Promise.all([
        DashboardService.getDashboardData().catch(() => null),
        ApprobationService.getAll().catch(() => []),
        SessionService.getAll().catch(() => []),
        FormateursService.getAll().catch(() => []),
        CertificatService.getCertificatStats().catch(() => null)
      ]);

      setDashboardData({
        ...data,
        formateurs: formateursData ? formateursData.length : 0,
        certificatsTotal: certificatsStats ? certificatsStats.total : 0,
        certificatsAttente: certificatsStats ? certificatsStats.en_attente : 0
      });

      // Build recent activities list from real SharePoint data ─────────────
      const activities: IActivity[] = [];
      let idx = 0;

      // From approbations — last 3
      const recentAppros = [...approbations]
        .sort((a, b) => new Date(b.Created || '').getTime() - new Date(a.Created || '').getTime())
        .slice(0, 3);
      recentAppros.forEach(app => {
        activities.push({
          id: idx++,
          action: app.Statut === 'Approuvee' ? 'Formation approuvée' : app.Statut === 'Rejetee' ? 'Formation rejetée' : 'Demande en attente',
          details: app.FormationTitre || 'Formation',
          date: app.Created || new Date().toISOString(),
          user: app.ManagerNom || 'Admin',
          color: app.Statut === 'Approuvee' ? '#05CD99' : app.Statut === 'Rejetee' ? '#F84F31' : '#F5A623'
        });
      });

      // From sessions — last 2
      const recentSessions = [...sessionsRaw]
        .sort((a, b) => new Date(b.Created || '').getTime() - new Date(a.Created || '').getTime())
        .slice(0, 2);
      recentSessions.forEach(s => {
        activities.push({
          id: idx++,
          action: s.Statut === 'Terminée' ? 'Session terminée' : 'Session confirmée',
          details: s.FormationTitre || s.Titre || 'Session',
          date: s.DateDebut || s.Created || new Date().toISOString(),
          user: s.FormateurNom || 'Formateur',
          color: s.Statut === 'Terminée' ? '#4318FF' : '#05CD99'
        });
      });

      setRecentActivities(activities);
    } catch (err) {
      console.error('[AdminPortal] Error loading dashboard data:', err);
    } finally {
      setLoadingKPIs(false);
    }
  };

  // ── User info ───────────────────────────────────────────────────────────────
  const spUser = props.context?.pageContext?.user;
  const user = {
    name: spUser?.displayName || 'Administrateur',
    role: 'Portail Admin Formation'
  };

  // ── Build stats object from live DashboardService data ─────────────────────
  const dashboardStats = {
    formations: dashboardData?.formations?.totalFormations ?? 0,
    sessions: dashboardData?.sessions?.totalSessions ?? 0,
    formateurs: dashboardData?.formateurs ?? 0,
    certificats: dashboardData?.certificatsTotal ?? 0,
    inscriptions: dashboardData?.sessions?.totalParticipants ?? 0,
    certificatsAttente: dashboardData?.certificatsAttente ?? 0,
    budgetMois: dashboardData?.budget?.budgetTotal ?? 0,
    // Extra KPI fields for Analytics tab
    approbations: dashboardData?.approbations,
    budget: dashboardData?.budget,
    sessionKPIs: dashboardData?.sessions,
    formationKPIs: dashboardData?.formations
  };

  const getPageTitle = (view: string): string => {
    switch (view) {
      case 'dashboard':      return 'Administration - Hub Global';
      case 'approbations':   return 'Approbation des Formations';
      case 'catalogue':      return 'Gestion des Formations';
      case 'sessions':       return 'Gestion des Sessions';
      case 'certificats':    return 'Gestion des Certificats';
      case 'formateurs':     return 'Gestion des Formateurs';
      case 'settings':       return 'Paramètres Système';
      case 'user-management':return 'Gestion des Utilisateurs';
      case 'analytics':      return 'Analytiques & Rapports';
      case 'powerbi':         return 'Power BI — Tableau de Bord';
      default:               return 'Portail Administration';
    }
  };

  return (
    <PortalLayoutV2
      title={getPageTitle(currentView)}
      user={user}
    >

      <div className={styles.contentArea}>
        {currentView === 'dashboard'  && <DashboardTab stats={dashboardStats} activities={recentActivities} />}
        {currentView === 'approbations' && renderViewWithGuard('moduleApprobations', <ApprouvationFormationsTab context={props.context} />)}
        {currentView === 'catalogue'   && renderViewWithGuard('moduleCatalogue', <CatalogueManagerTab />)}
        {currentView === 'sessions'    && renderViewWithGuard('moduleSessions', <SessionsTab />)}
        {currentView === 'certificats' && renderViewWithGuard('moduleCertificats', <CertificatsTab />)}
        {currentView === 'formateurs'  && renderViewWithGuard('moduleFormateurs', <FormateursTab />)}
        {currentView === 'settings'    && <SettingsTab />}
        {currentView === 'user-management' && <UserManagementTab context={props.context} />}
        {currentView === 'analytics'   && renderViewWithGuard('moduleAnalytics', (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '32px' }}>
            <AnalyticsTab stats={dashboardStats} />
          </div>
        ))}
      </div>
    </PortalLayoutV2>
  );
}
