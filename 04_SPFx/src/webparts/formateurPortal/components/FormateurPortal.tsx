import * as React from 'react';
import { PortalFlowProvider, usePortalFlow } from '../../../shared/context/PortalFlowContext';
import { IFormateurPortalProps } from './IFormateurPortalProps';
import DashboardFormateurAccueil from './DashboardFormateurAccueil';
import PlanningTab from './Planning/PlanningTab';
import PresenceTab from './Presence/PresenceTab';
import EvaluationsTab from './Evaluations/EvaluationsTab';
import CertificatsTab from './Certificats/CertificatsTab';
import RessourcesTab from './Ressources/RessourcesTab';
import CatalogueTab from './Catalogue/CatalogueTab';
import AIGeneratorTab from './AIGenerator/AIGeneratorTab';
import StatistiquesTab from './Statistiques/StatistiquesTab';
import styles from './FormateurPortal.module.scss';
import { Users, ClipboardList, Award } from 'lucide-react';

import { PortalLayoutV2 } from '../../../shared/components/LayoutV2/PortalLayoutV2';

import { FormatorService } from '../../../shared/services/FormatorService';

export default function FormateurPortal(props: IFormateurPortalProps): JSX.Element {
  return (
    <PortalFlowProvider initialView="accueil">
      <FormateurPortalContent {...props} />
    </PortalFlowProvider>
  );
}

function FormateurPortalContent(props: IFormateurPortalProps): JSX.Element {
  const { currentView, pushView } = usePortalFlow();
  const [activeParticipantSubTab, setActiveParticipantSubTab] = React.useState<'presence' | 'evaluations' | 'certificats'>('presence');
  const [isAuthorized, setIsAuthorized] = React.useState<boolean | null>(null);
  const [userProfile, setUserProfile] = React.useState<any>(null);
  const spUser = props.context?.pageContext?.user;

  React.useEffect(() => {
    // Initialiser les listes SharePoint au démarrage du portail
    FormatorService.initializeList().catch(err => console.error("Error auto-initializing lists:", err));
    
    const checkAccess = async () => {
      const email = spUser?.email;
      const name = spUser?.displayName;
      if (email) {
        const { EmployeService } = await import('../../../shared/services/EmployeService');
        const isTrainer = await EmployeService.isFormateur(email, name);
        const profile = await EmployeService.getEmployeByEmail(email, name);
        setIsAuthorized(isTrainer);
        setUserProfile(profile);
      } else {
        setIsAuthorized(false);
      }
    };
    checkAccess();
  }, [spUser]);

  if (isAuthorized === null) {
    return <div style={{ padding: '40px', textAlign: 'center' }}>Vérification des accès Formateur...</div>;
  }

  if (isAuthorized === false) {
    return (
      <div style={{ padding: '40px', textAlign: 'center', background: '#fff', borderRadius: '16px', margin: '20px' }}>
        <h2 style={{ color: '#F59E0B' }}>Accès Réservé aux Formateurs</h2>
        <p>Vous n'êtes pas identifié comme formateur dans SkillFlow.</p>
        <p>Rôle détecté : <strong>{userProfile?.Role || 'Employé'}</strong></p>
      </div>
    );
  }

  const getPageTitle = (view: string): string => {
    switch (view) {
      case 'accueil':      return 'Portail Formateur';
      case 'planning':     return 'Mon Planning Formateur';
      case 'participants': return 'Suivi des Participants';
      case 'supports':     return 'Supports & Ressources';
      case 'catalogue':    return 'Catalogue Formations';
      case 'analytics':    return 'Mes Statistiques';
      case 'aigenerator':  return 'Générateur IA';
      default:             return 'Portail Formateur';
    }
  };

  return (
    <PortalLayoutV2
      title={getPageTitle(currentView)}
      user={{
        name: spUser?.displayName || 'Formateur',
        role: 'Portail Formateur'
      }}
    >
      <div className={styles.formateurWrapper}>
        <div className={styles.mainArea}>
            {currentView === 'accueil' && <DashboardFormateurAccueil onNavigate={pushView} context={props.context} />}

            {currentView === 'planning' && <PlanningTab context={props.context} />}

            {currentView === 'participants' && (
              <div style={{ animation: 'fadeIn 0.5s ease-out' }}>
                <div className={styles.subTabBar}>
                  <button
                    className={`${styles.subTab} ${activeParticipantSubTab === 'presence' ? styles.subTabActive : ''}`}
                    onClick={() => setActiveParticipantSubTab('presence')}
                  >
                    <Users size={14} style={{ marginRight: '6px' }} />
                    Présence
                  </button>
                  <button
                    className={`${styles.subTab} ${activeParticipantSubTab === 'evaluations' ? styles.subTabActive : ''}`}
                    onClick={() => setActiveParticipantSubTab('evaluations')}
                  >
                    <ClipboardList size={14} style={{ marginRight: '6px' }} />
                    Évaluations
                  </button>
                  <button
                    className={`${styles.subTab} ${activeParticipantSubTab === 'certificats' ? styles.subTabActive : ''}`}
                    onClick={() => setActiveParticipantSubTab('certificats')}
                  >
                    <Award size={14} style={{ marginRight: '6px' }} />
                    Certificats
                  </button>
                </div>

                <div style={{ animation: 'fadeIn 0.4s ease-out' }}>
                  {activeParticipantSubTab === 'presence' && <PresenceTab context={props.context} />}
                  {activeParticipantSubTab === 'evaluations' && <EvaluationsTab context={props.context} />}
                  {activeParticipantSubTab === 'certificats' && <CertificatsTab context={props.context} />}
                </div>
              </div>
            )}

            {currentView === 'supports' && <RessourcesTab context={props.context} />}
            {currentView === 'catalogue' && <CatalogueTab context={props.context} />}
            {currentView === 'analytics' && <StatistiquesTab context={props.context} />}
            {currentView === 'aigenerator' && <AIGeneratorTab />}
        </div>
      </div>
    </PortalLayoutV2>
  );
}
