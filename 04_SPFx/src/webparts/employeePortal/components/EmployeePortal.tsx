import * as React from 'react';
import { useContext } from 'react';
import { PortalFlowProvider, usePortalFlow } from '../../../shared/context/PortalFlowContext';
import Accueil from './Accueil/Accueil';
const styles: any = {};
import Catalogue from './Catalogue/CatalogueNew';
import MesDemandesNew from './Demandes/MesDemandesNew';
import HistoriqueDemandes from './Demandes/HistoriqueDemandes';
import Profil from './Profil/Profil';
import Calendrier from './Calendrier/Calendrier';
import MesFormationsTab from './MesFormations/MesFormationsTab';
import ValidationDemandes from './Demandes/ValidationDemandes';
import EmployeeAnalyticsTab from './Analytics/EmployeeAnalyticsTab';
import { SharePointProvider, SharePointContext } from '../../../shared/context/SharePointContext';
import { PortalLayoutV2 } from '../../../shared/components/LayoutV2/PortalLayoutV2';
import Chatbot from './Chatbot/Chatbot';
import BudgetTab from './Budget/BudgetTab';

interface IEmployeePortalProps {
  context: any;
}

export default function EmployeePortal(props: IEmployeePortalProps): JSX.Element {
  return (
    <SharePointProvider context={props.context}>
      <PortalFlowProvider initialView="accueil">
        <EmployeePortalContent {...props} />
      </PortalFlowProvider>
    </SharePointProvider>
  );
}

function EmployeePortalContent(props: IEmployeePortalProps): JSX.Element {
  const { userProfile, initialized } = useContext(SharePointContext);
  const { currentView, pushView } = usePortalFlow();

  // GARDE DE RÔLE : Si l'utilisateur est identifié avec un rôle "supérieur" (Manager, RH, Formateur),
  // on cache le portail employé pour éviter d'encombrer la page (sauf pour les Admins).
  if (initialized && userProfile && userProfile.Role !== 'Employe' && userProfile.Role !== 'Admin') {
    console.log(`🚫 [EmployeePortal] Role ${userProfile.Role} detected. Hiding Employee view.`);
    return <></>; 
  }

  const getPageTitle = (view: string): string => {
    switch (view) {
      case 'accueil': return 'Tableau de Bord';
      case 'catalogue': return 'Catalogue Formations';
      case 'mesdemandes': return 'Mes Demandes';
      case 'historique': return 'Historique des Demandes d\'Équipe';
      case 'mesformations': return 'Mes Formations';
      case 'calendrier': return 'Calendrier';
      case 'monprofil': return 'Mon Espace';
      case 'validation': return 'Validation Manager';
      case 'budget': return 'Budget & Récompenses';
      case 'analytics': return 'Mes Statistiques';
      default: return 'SkillFlow';
    }
  };

  return (
    <PortalLayoutV2
      title={getPageTitle(currentView)}
      user={{
        name: userProfile?.Title || 'Utilisateur',
        role: userProfile?.Role ? `Profil ${userProfile.Role}` : 'Portail Employé'
      }}
    >

      <div className={styles.tabContent}>
        {currentView === 'accueil' && <Accueil onNavigate={pushView} />}
        {currentView === 'catalogue' && <Catalogue />}
        {currentView === 'mesdemandes' && <MesDemandesNew />}
        {currentView === 'historique' && <HistoriqueDemandes />}
        {currentView === 'mesformations' && <MesFormationsTab userId={props.context?.pageContext?.user?.email || ''} />}
        {currentView === 'calendrier' && <Calendrier />}
        {currentView === 'monprofil' && <Profil />}
        {currentView === 'validation' && <ValidationDemandes />}
        {currentView === 'budget' && <BudgetTab context={props.context} />}
        {currentView === 'analytics' && <EmployeeAnalyticsTab context={props.context} />}
      </div>

      {/* CHATBOT IA LOCAL */}
      <Chatbot context={props.context} />
    </PortalLayoutV2>

  );
}
