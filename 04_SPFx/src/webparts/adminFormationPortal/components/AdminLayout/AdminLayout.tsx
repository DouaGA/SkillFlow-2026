import * as React from 'react';
import { useState } from 'react';
import { IAdminLayoutProps } from './IAdminLayoutProps';
import DashboardTab from '../Dashboard/DashboardTab';
import CatalogueManagerTab from '../CatalogueManager/CatalogueManagerTab';
import FormateursTab from '../Formateurs/FormateursTab';
import SessionsTab from '../Sessions/SessionsTab';
import CertificatsTab from '../Certificats/CertificatsTab';
import { BarChart3, BookOpen, Users, Calendar, CheckCircle, Settings } from 'lucide-react';
import styles from './AdminLayout.module.scss';

const tabs = [
  { id: 'dashboard', label: 'Dashboard', icon: BarChart3 },
  { id: 'catalogue', label: 'Formations', icon: BookOpen },
  { id: 'formateurs', label: 'Formateurs', icon: Users },
  { id: 'sessions', label: 'Sessions', icon: Calendar },
  { id: 'certificats', label: 'Certificats', icon: CheckCircle }
];

export default function AdminLayout({ context, user }: IAdminLayoutProps): JSX.Element {
  const [activeTab, setActiveTab] = useState<string>('dashboard');

  return (
    <div className={styles.outer}>
      <div className={styles.window}>
    <div className={styles.portal}>
      <div className={styles.header}>
        <h1 className={styles.headerTitle}><Settings size={28} style={{display: 'inline-block', marginRight: '8px'}} /> Administration Formations</h1>
        <p className={styles.headerSubtitle}>
          {user.name} • {user.email}
        </p>
      </div>

      <div className={styles.navigation}>
        {tabs.map(tab => {
          const IconComponent = tab.icon;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`${styles.tabButton} ${activeTab === tab.id ? styles.active : ''}`}
            >
              <IconComponent size={18} style={{display: 'inline-block', marginRight: '6px'}} /> {tab.label}
            </button>
          );
        })}
      </div>

      <div className={styles.content}>
        {activeTab === 'dashboard' && <DashboardTab />}
        {activeTab === 'catalogue' && <CatalogueManagerTab />}
        {activeTab === 'formateurs' && <FormateursTab />}
        {activeTab === 'sessions' && <SessionsTab />}
        {activeTab === 'certificats' && <CertificatsTab />}
      </div>
    </div>
      </div>
    </div>
  );
}
