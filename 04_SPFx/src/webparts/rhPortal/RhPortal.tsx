import * as React from 'react';
import { IRhPortalProps } from './IRhPortalProps';
import { PortalFlowProvider, usePortalFlow } from '../../shared/context/PortalFlowContext';
import { PortalLayoutV2 } from '../../shared/components/LayoutV2/PortalLayoutV2';
import DashboardRHAccueil from './components/DashboardRHAccueil';
import ValidationsTab from './components/Validations/ValidationsTab';
import CatalogueManagerTab from './components/CatalogueManager/CatalogueManagerTab';
import PowerBIEmbed from '../../shared/components/PowerBIEmbed/PowerBIEmbed';
import SuiviEmployesTab from './components/SuiviEmployes/SuiviEmployesTab';
import DashboardRHTab from './components/Dashboard/DashboardRHTab';
import BudgetRHTab from './components/Budget/BudgetRHTab';
import SessionsTab from './components/Sessions/SessionsTab';
import { PieChart, CheckCircle, LayoutDashboard, Users } from 'lucide-react';
import styles from './RhPortal.module.scss';


export default function RhPortal(props: IRhPortalProps): JSX.Element {
  return (
    <PortalFlowProvider initialView="accueil">
      <RhPortalContent {...props} />
    </PortalFlowProvider>
  );
}

function RhPortalContent(props: IRhPortalProps): JSX.Element {
  const { currentView, pushView } = usePortalFlow();
  const [isAuthorized, setIsAuthorized] = React.useState<boolean | null>(null);
  const [userProfile, setUserProfile] = React.useState<any>(null);
  const spUser = props.context?.pageContext?.user;

  React.useEffect(() => {
    const checkAccess = async () => {
      const email = spUser?.email;
      const name = spUser?.displayName;
      if (email) {
        const { EmployeService } = await import('../../shared/services/EmployeService');
        const isRH = await EmployeService.isRH(email, name);
        const profile = await EmployeService.getEmployeByEmail(email, name);
        setIsAuthorized(isRH);
        setUserProfile(profile);
      } else {
        setIsAuthorized(false);
      }
    };
    checkAccess();
  }, [spUser]);

  if (isAuthorized === null) {
    return <div className={styles.loading}>Vérification des accès...</div>;
  }

  if (isAuthorized === false) {
    return (
      <div className={styles.accessDenied}>
        <div className={styles.deniedCard}>
          <h2>Accès Non Autorisé</h2>
          <p>Désolé, ce portail est réservé aux administrateurs et responsables RH.</p>
          <p>Votre rôle actuel : <strong>{userProfile?.Role || 'Employé'}</strong></p>
        </div>
      </div>
    );
  }

  const getPageTitle = (view: string): string => {
    switch (view) {
      case 'accueil':     return 'Portail RH';
      case 'dashboard':   return 'Tableau de Bord RH';
      case 'validations': return 'Validations';
      case 'catalogue':   return 'Catalogue Formations';
      case 'analytics':   return 'Analytics & Rapports';
      case 'suivi':       return 'Suivi Employés';
      case 'budget':      return 'Budget Formation';
      case 'sessions':    return 'Gestion des Sessions';
      default:            return 'Portail RH';
    }
  };

  return (
    <PortalLayoutV2
      title={getPageTitle(currentView)}
      user={{
        name: spUser?.displayName || 'Responsable RH',
        role: 'Portail RH'
      }}
    >
      <div className={styles.rhWrapper}>
        <div className={styles.contentArea}>
          {currentView === 'accueil'     && <DashboardRHAccueil onNavigate={pushView} />}
          {currentView === 'dashboard'   && <DashboardRHTab />}
          {currentView === 'validations' && <ValidationsTab context={props.context} />}
          {currentView === 'catalogue'   && <CatalogueManagerTab />}
          {currentView === 'analytics'   && (
            <PowerBIEmbed 
              configSection="RH_ANALYTICS" 
              theme="RH" 
              title="Intelligence RH & Dashboards"
              icons={{
                ROI: PieChart,
                GPEC: CheckCircle,
                SATISFACTION: Users,
                STRATEGIQUE: LayoutDashboard
              }}
            />
          )}
          {currentView === 'suivi'      && <SuiviEmployesTab context={props.context} />}
          {currentView === 'budget'     && <BudgetRHTab />}
          {currentView === 'sessions'   && <SessionsTab context={props.context} />}
        </div>
      </div>
    </PortalLayoutV2>
  );
}