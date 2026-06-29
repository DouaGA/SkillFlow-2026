/**
 * PortalNavBar.tsx
 * Barre de navigation pour les portals avec onglets/tabs
 */

import * as React from 'react';
import { usePortalFlow } from '../../context/PortalFlowContext';
import styles from './PortalNavBar.module.scss';

export interface INavTab {
  id: string;
  label: string;
  icon?: React.ReactNode;
}

interface IPortalNavBarProps {
  tabs: INavTab[];
}

export const PortalNavBar: React.FC<IPortalNavBarProps> = ({ tabs }) => {
  const { currentView, pushView } = usePortalFlow();

  return (
    <nav className={styles.navBar}>
      <div className={styles.navContainer}>
        {tabs.map(tab => (
          <button
            key={tab.id}
            className={`${styles.navTab} ${currentView === tab.id ? styles.navTabActive : ''}`}
            onClick={() => pushView(tab.id)}
            title={tab.label}
          >
            {tab.icon && <span className={styles.navIcon}>{tab.icon}</span>}
            <span className={styles.navLabel}>{tab.label}</span>
          </button>
        ))}
      </div>
    </nav>
  );
};

export default PortalNavBar;
