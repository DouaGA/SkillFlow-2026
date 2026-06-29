import * as React from 'react';
import { SPComponentLoader } from '@microsoft/sp-loader';
import './NavHeader.module.scss';

export interface NavHeaderProps {
  context: any;
}

interface NavState {
  activePortal: string;
  activeTab: string;
}

interface NavSubTab {
  id: string;
  label: string;
  icon: string;
}

interface NavPortal {
  id: string;
  label: string;
  color: string;
  icon: string;
  subTabs: NavSubTab[];
}

export default class NavHeader extends React.Component<NavHeaderProps, NavState> {
  private navPortals: NavPortal[] = [
    {
      id: 'employee',
      label: 'Portail Employé',
      color: 'portail-employee',
      icon: '👤',
      subTabs: [
        { id: 'accueil', label: 'Accueil', icon: '🏠' },
        { id: 'demandes', label: 'Mes Demandes', icon: '📋' },
        { id: 'profil', label: 'Mon Profil', icon: '👤' },
        { id: 'validateur', label: 'Vue Validateur', icon: '🎬' }
      ]
    },
    {
      id: 'manager',
      label: 'Portail Manager',
      color: 'portail-manager',
      icon: '👔',
      subTabs: [
        { id: 'validation', label: 'Validation', icon: '✅' },
        { id: 'collaborateurs', label: 'Collaborateurs', icon: '👥' },
        { id: 'rapports', label: 'Rapports', icon: '📊' },
        { id: 'planification', label: 'Planification', icon: '📅' }
      ]
    },
    {
      id: 'rh',
      label: 'Portail RH',
      color: 'portail-rh',
      icon: '📊',
      subTabs: [
        { id: 'dashboard', label: 'Dashboard', icon: '📊' },
        { id: 'publication', label: 'Publication', icon: '📢' },
        { id: 'budget', label: 'Budget & Gestion', icon: '💰' },
        { id: 'suivi', label: 'Suivi Global', icon: '👁️' }
      ]
    },
    {
      id: 'trainer',
      label: 'Portail Formateur',
      color: 'portail-trainer',
      icon: '👨‍🏫',
      subTabs: [
        { id: 'sessions', label: 'Mes Sessions', icon: '📅' },
        { id: 'participants', label: 'Participants', icon: '👥' },
        { id: 'evaluations', label: 'Évaluations', icon: '📝' },
        { id: 'supports', label: 'Upload Supports', icon: '📁' }
      ]
    },
    {
      id: 'admin',
      label: 'Admin',
      color: 'portail-admin',
      icon: '⚙️',
      subTabs: [
        { id: 'configuration', label: 'Configuration', icon: '⚙️' },
        { id: 'utilisateurs', label: 'Utilisateurs', icon: '👥' },
        { id: 'logs', label: 'Logs', icon: '📋' },
        { id: 'securite', label: 'Sécurité', icon: '🔒' }
      ]
    }
  ];

  constructor(props: NavHeaderProps) {
    super(props);
    this.state = {
      activePortal: 'employee',
      activeTab: 'accueil'
    };
  }

  componentDidMount(): void {
    try {
      SPComponentLoader.loadCss('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&display=swap');
    } catch (error) {
      console.error('Error loading CSS:', error);
    }
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo): void {
    console.error('NavHeader component error:', error, errorInfo);
  }

  handlePortalClick = (portalId: string) => {
    const portal = this.navPortals.find(p => p.id === portalId);
    this.setState({
      activePortal: portalId,
      activeTab: portal ? portal.subTabs[0].id : 'accueil'
    });
  }

  handleTabClick = (tabId: string) => {
    this.setState({ activeTab: tabId });
  }

  render(): React.ReactElement<NavHeaderProps> {
    try {
      const { activePortal, activeTab } = this.state;
      const activePortalData = this.navPortals.find(p => p.id === activePortal);

      if (!activePortalData) {
        console.warn('Active portal not found:', activePortal);
      }

      return (
        <div className="beHeaderContainer">
          {/* Main Navigation Row - Portals */}
          <div className="beTabs">
            {/* Logo */}
            <div className="beTabsLogo">
              <div className="beeHexSm">B</div>
              <div className="beTabsBrand">BEE<b>EXPERT</b></div>
            </div>

            {/* Main Portal Buttons */}
            {this.navPortals && this.navPortals.map((portal) => (
              <button
                key={portal.id}
                className={`beTnb bePortal ${activePortal === portal.id ? 'on' : ''}`}
                onClick={() => this.handlePortalClick(portal.id)}
                title={portal.label}
              >
                {portal.icon} {portal.label}
              </button>
            ))}
          </div>

          {/* Sub-Navigation Row - Sub-tabs */}
          {activePortalData && activePortalData.subTabs && (
            <div className="beSubTabs">
              {activePortalData.subTabs.map((subTab) => (
                <button
                  key={subTab.id}
                  className={`beSubTab ${activeTab === subTab.id ? 'active' : ''}`}
                  onClick={() => this.handleTabClick(subTab.id)}
                  title={subTab.label}
                >
                  {subTab.icon} {subTab.label}
                </button>
              ))}
            </div>
          )}
        </div>
      );
    } catch (error) {
      console.error('NavHeader render error:', error);
      return <div style={{ padding: '10px', color: 'red' }}>Error rendering navbar: {String(error)}</div>;
    }
  }
}
