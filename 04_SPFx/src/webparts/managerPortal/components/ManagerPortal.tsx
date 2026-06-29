import * as React from 'react';
import { PortalFlowProvider, usePortalFlow } from '../../../shared/context/PortalFlowContext';
import { IManagerPortalProps } from './IManagerPortalProps';

import DashboardManagerAccueil from './DashboardManagerAccueil';
import AnalyticsTab from './Analytics/AnalyticsTab';
import BudgetTab from './Budget/BudgetTab';
import CreationFormationTab from './CreationFormationTab';
import TalentDashboardTab from './Talent/TalentDashboardTab';
import HistoriqueTab from './Historique/HistoriqueTab';
import ApprobationsFluxTab from './Approbations/ApprobationsFluxTab';
import EquipeTab from './Equipe/EquipeTab';
import PropositionsTab from './Propositions/PropositionsTab';
import GuidePdfViewer from '../../../components/GuidePdfViewer/GuidePdfViewer';
import styles from './ManagerPortal.module.scss';

import { PortalLayoutV2 } from '../../../shared/components/LayoutV2/PortalLayoutV2';

export default function ManagerPortal(props: IManagerPortalProps): JSX.Element {
  return (
    <PortalFlowProvider initialView="accueil">
      <ManagerPortalContent {...props} />
    </PortalFlowProvider>
  );
}

function ManagerPortalContent(props: IManagerPortalProps): JSX.Element {
  const { currentView, pushView } = usePortalFlow();
  const [isAuthorized, setIsAuthorized] = React.useState<boolean | null>(null);
  const [userProfile, setUserProfile] = React.useState<any>(null);
  const [showGuideModal, setShowGuideModal] = React.useState(false);
  const spUser = props.context?.pageContext?.user;

  React.useEffect(() => {
    const checkAccess = async () => {
      const email = spUser?.email;
      const name = spUser?.displayName;
      if (email) {
        const { EmployeService } = await import('../../../shared/services/EmployeService');
        const isManager = await EmployeService.isManager(email, name);
        const profile = await EmployeService.getEmployeByEmail(email, name);
        setIsAuthorized(isManager);
        setUserProfile(profile);
      } else {
        setIsAuthorized(false);
      }
    };
    checkAccess();
  }, [spUser]);

  if (isAuthorized === null) {
    return <div style={{ padding: '40px', textAlign: 'center' }}>Vérification des accès Manager...</div>;
  }

  if (isAuthorized === false) {
    return (
      <div style={{ padding: '40px', textAlign: 'center', background: '#fff', borderRadius: '16px', margin: '20px' }}>
        <h2 style={{ color: '#FF4D4D' }}>Accès Réservé aux Managers</h2>
        <p>Vous n'êtes pas identifié comme manager dans SkillFlow.</p>
        <p>Rôle détecté : <strong>{userProfile?.Role || 'Employé'}</strong></p>
      </div>
    );
  }

  const getPageTitle = (view: string): string => {
    switch (view) {
      case 'accueil':      return 'Portail Manager';
      case 'analytics':    return 'Tableau de Bord Managérial';
      case 'approbations': return 'Validations Équipe';
      case 'talent':       return 'Pilotage des Talents & Gaps';
      case 'historique':   return 'Suivi & Historique';
      case 'budget':       return 'Budget & Financement';
      case 'creation':     return 'Nouveau Module de Formation';
      case 'equipe':       return 'Gestion de l\'Équipe';
      case 'propositions': return 'Mes Propositions';
      default:             return 'Portail Manager';
    }
  };

  return (
    <PortalLayoutV2
      title={getPageTitle(currentView)}
      user={{
        name: spUser?.displayName || 'Manager',
        role: 'Pilote des Talents v2.0'
      }}
    >
      <main className={styles.mainArea}>
        <div className={styles.tabContent}>
          {currentView === 'accueil' && <DashboardManagerAccueil onNavigate={pushView} />}
          {currentView === 'analytics' && <AnalyticsTab context={props.context} />}
          {currentView === 'talent' && <TalentDashboardTab context={props.context} />}
          {currentView === 'historique' && <HistoriqueTab context={props.context} />}
          {currentView === 'approbations' && <ApprobationsFluxTab context={props.context} />}
          {currentView === 'budget' && <BudgetTab context={props.context} />}
          {currentView === 'creation' && <CreationFormationTab context={props.context} />}
          {currentView === 'equipe' && <EquipeTab />}
          {currentView === 'propositions' && <PropositionsTab context={props.context} />}
        </div>

        {/* Guide Manager - Footer section */}
        <div className={styles.guideContainer}>
          <div className={styles.guideContent}>
            <div className={styles.guideIcon}>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"></path>
                <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"></path>
              </svg>
            </div>
            <div className={styles.guideText}>
              <h3>Guide du Manager</h3>
              <p>Consultez le guide complet pour maîtriser toutes les fonctionnalités du portail.</p>
            </div>
          </div>
          <button className={styles.guideBtn} onClick={() => setShowGuideModal(true)}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: '8px' }}>
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
              <polyline points="7 10 12 15 17 10"></polyline>
              <line x1="12" y1="15" x2="12" y2="3"></line>
            </svg>
            Consulter le Guide
          </button>
        </div>

        {/* Guide PDF Modal */}
        <GuidePdfViewer
          isOpen={showGuideModal}
          onDismiss={() => setShowGuideModal(false)}
          guideTitle="Guide d'Utilisation - Espace Manager"
          guidePath="./guides_pdf/Guide_SkillFlow_Manager_Enhanced.pdf"
          roleType="manager"
        />
      </main>
    </PortalLayoutV2>
  );
}
