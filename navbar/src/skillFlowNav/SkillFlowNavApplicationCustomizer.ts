import { Log } from '@microsoft/sp-core-library';
import { BaseApplicationCustomizer, PlaceholderContent, PlaceholderName } from '@microsoft/sp-application-base';
import * as ReactDOM from 'react-dom';
import * as React from 'react';
import { ISkillFlowNavApplicationCustomizerProperties } from './ISkillFlowNavApplicationCustomizerProperties';

// PnP SP Imports
import { spfi, SPFx } from "@pnp/sp";
import "@pnp/sp/webs";
import "@pnp/sp/lists";
import "@pnp/sp/items";

const LOG_SOURCE: string = 'SkillFlowNavApplicationCustomizer';

// ============================================================
// INLINE NAVIGATION DATA
// ============================================================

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

interface NavState {
  activePortal: string;
  activeTab: string;
  userRole: string;
  isLoading: boolean;
}

const NAV_PORTALS: NavPortal[] = [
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

// ============================================================
// INLINE REACT COMPONENT
// ============================================================

class NavHeaderComponent extends React.Component<any, NavState> {
  constructor(props: any) {
    super(props);
    this.state = {
      activePortal: 'employee',
      activeTab: 'accueil',
      userRole: props.role || 'Employe',
      isLoading: false
    };
  }

  public componentDidUpdate(prevProps: any): void {
    if (prevProps.role !== this.props.role) {
      this.setState({ userRole: this.props.role });
    }
  }

  componentDidMount(): void {
    try {
      const link = document.createElement('link');
      link.href = 'https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&display=swap';
      link.rel = 'stylesheet';
      document.head.appendChild(link);
    } catch (error) {
      console.error('Error loading CSS:', error);
    }
  }

  handlePortalClick = (portalId: string) => {
    const portal = NAV_PORTALS.find(p => p.id === portalId);
    this.setState({
      activePortal: portalId,
      activeTab: portal ? portal.subTabs[0].id : 'accueil'
    });
  }

  handleTabClick = (tabId: string) => {
    this.setState({ activeTab: tabId });
  }

  render(): React.ReactElement<any> {
    try {
      const { activePortal, activeTab } = this.state;
      const activePortalData = NAV_PORTALS.find(p => p.id === activePortal);

      return React.createElement(
        'div',
        { className: 'beHeaderContainer' },
        React.createElement(
          'div',
          { className: 'beTabs' },
          React.createElement(
            'div',
            { className: 'beTabsLogo' },
            React.createElement('div', { className: 'beeHexSm' }, 'S'),
            React.createElement(
              'div',
              { className: 'beTabsBrand' },
              'SKILL',
              React.createElement('b', null, 'FLOW')
            )
          ),
          NAV_PORTALS.filter(portal => {
            const role = this.state.userRole;
            if (role === 'Admin') return true;
            
            switch (portal.id) {
              case 'admin':    return role === 'Admin';
              case 'rh':       return role === 'RH';
              case 'manager':  return role === 'Manager';
              case 'trainer':  return role === 'Formateur';
              case 'employee': return true; // Everyone can see employee portal by default or role === 'Employe'
              default:         return false;
            }
          }).map((portal) =>
            React.createElement(
              'button',
              {
                key: portal.id,
                className: `beTnb bePortal ${activePortal === portal.id ? 'on' : ''}`,
                onClick: () => this.handlePortalClick(portal.id),
                title: portal.label
              },
              `${portal.icon} ${portal.label}`
            )
          )
        ),
        activePortalData && activePortalData.subTabs
          ? React.createElement(
              'div',
              { className: 'beSubTabs' },
              activePortalData.subTabs.map((subTab) =>
                React.createElement(
                  'button',
                  {
                    key: subTab.id,
                    className: `beSubTab ${activeTab === subTab.id ? 'active' : ''}`,
                    onClick: () => this.handleTabClick(subTab.id),
                    title: subTab.label
                  },
                  `${subTab.icon} ${subTab.label}`
                )
              )
            )
          : null
      );
    } catch (error) {
      console.error('NavHeader render error:', error);
      return React.createElement('div', { style: { padding: '10px', color: 'red' } }, `Error: ${String(error)}`);
    }
  }
}

// ============================================================
// APPLICATION CUSTOMIZER
// ============================================================

export default class SkillFlowNavApplicationCustomizer extends BaseApplicationCustomizer<ISkillFlowNavApplicationCustomizerProperties> {
  private headerPlaceholder: PlaceholderContent | undefined;

  public async onInit(): Promise<void> {
    try {
      Log.info(LOG_SOURCE, 'Initializing SkillFlow Navigation');

      // Initialize PnP
      const sp = spfi().using(SPFx(this.context));
      
      // Get User Role
      let role = 'Employe';
      try {
        const userEmail = this.context.pageContext.user.email;
        
        // Check for simulated role first (to stay in sync with main app)
        const simRole = localStorage.getItem('sf_simulated_role');
        if (simRole) {
          role = simRole;
          console.log(`[SkillFlowNav] Using simulated role: ${role}`);
        } else {
          // Real check from SharePoint list
          const items = await sp.web.lists.getByTitle("Employes").items
            .filter(`Email eq '${userEmail}'`)
            .select("Role")();
            
          if (items && items.length > 0) {
            role = items[0].Role || 'Employe';
            console.log(`[SkillFlowNav] User role detected: ${role}`);
          }
        }
      } catch (err) {
        console.error('[SkillFlowNav] Error fetching user role:', err);
      }

      setTimeout(() => {
        this.setupNavBar(role);
      }, 100);

      return Promise.resolve();
    } catch (error) {
      Log.error(LOG_SOURCE, error as Error);
      return Promise.resolve();
    }
  }

  private setupNavBar(role: string): void {
    try {
      // Priority 1: Replace suiteBarDelta
      const suiteBarDelta = document.getElementById('suiteBarDelta');
      if (suiteBarDelta) {
        Log.info(LOG_SOURCE, 'Found suiteBarDelta - replacing');
        this.replaceSuiteBar(suiteBarDelta, role);
        return;
      }

      // Priority 2: Find SuiteNavPlaceholder
      const suiteNavPlaceholder = document.getElementById('SuiteNavPlaceholder');
      if (suiteNavPlaceholder) {
        Log.info(LOG_SOURCE, 'Found SuiteNavPlaceholder - rendering');
        this.renderNavbarInDiv(suiteNavPlaceholder, role);
        return;
      }

      // Priority 3: Use placeholder provider
      if (this.context?.placeholderProvider) {
        this.headerPlaceholder = this.context.placeholderProvider.tryCreateContent(
          PlaceholderName.Top,
          { onDispose: this.onDispose.bind(this) }
        );

        if (this.headerPlaceholder && this.headerPlaceholder.domElement) {
          this.renderNavbarInDiv(this.headerPlaceholder.domElement, role);
        }
      }
    } catch (error) {
      Log.error(LOG_SOURCE, error as Error);
    }
  }

  private replaceSuiteBar(suiteBarElement: HTMLElement, role: string): void {
    try {
      // Hide default bar
      suiteBarElement.style.display = 'none';

      // Create wrapper
      const navWrapper = document.createElement('div');
      navWrapper.id = 'SkillFlowNavBar_Container';
      navWrapper.style.width = '100%';
      navWrapper.style.margin = '0';
      navWrapper.style.padding = '0';

      // Insert before hidden bar
      if (suiteBarElement.parentElement) {
        suiteBarElement.parentElement.insertBefore(navWrapper, suiteBarElement);
      }

      // Render navbar
      const navElement = React.createElement(NavHeaderComponent, { role });
      ReactDOM.render(navElement, navWrapper);

      Log.info(LOG_SOURCE, 'Successfully replaced suiteBarDelta');
    } catch (error) {
      Log.error(LOG_SOURCE, error as Error);
    }
  }

  private renderNavbarInDiv(targetDiv: HTMLElement, role: string): void {
    try {
      const navElement = React.createElement(NavHeaderComponent, { role });
      ReactDOM.render(navElement, targetDiv);
      Log.info(LOG_SOURCE, 'NavBar rendered successfully');
    } catch (error) {
      Log.error(LOG_SOURCE, error as Error);
    }
  }

  protected onDispose(): void {
    Log.info(LOG_SOURCE, 'Disposing SkillFlow Navigation');
    if (this.headerPlaceholder?.domElement) {
      ReactDOM.unmountComponentAtNode(this.headerPlaceholder.domElement);
    }

    const container = document.getElementById('SkillFlowNavBar_Container');
    if (container) {
      ReactDOM.unmountComponentAtNode(container);
    }
  }
}

