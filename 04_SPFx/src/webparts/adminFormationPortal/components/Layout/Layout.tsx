// import ChatbotButton from '../Chatbot/ChatbotButton'; // TODO: Enable when Chatbot is ready for this portal
import styles from './Layout.module.scss';
import * as React from 'react';
import { Search, Bell, HelpCircle, BarChart3, BookOpen, Users, Calendar, FileCheck, Settings } from 'lucide-react';

export interface ILayoutProps {
  children: React.ReactNode;
  user: { name: string; email: string };
  activeTab: string;
  onTabChange: (tab: string) => void;
}

const TAB_TITLES: Record<string, { label: string; icon: React.ComponentType<any> }> = {
  dashboard: { label: 'Dashboard Administrateur', icon: BarChart3 },
  catalogue: { label: 'Gestion des Formations', icon: BookOpen },
  formateurs: { label: 'Gestion des Formateurs', icon: Users },
  sessions: { label: 'Calendrier des Sessions', icon: Calendar },
  certificats: { label: 'Validation des Certificats', icon: FileCheck },
  settings: { label: 'Paramètres Système', icon: Settings }
};

export default function Layout({ children, user, activeTab, onTabChange }: ILayoutProps): JSX.Element {
  const initials = user.name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);
  const tabInfo = TAB_TITLES[activeTab] || { label: 'SkillFlow', icon: BarChart3 };
  const TabIcon = tabInfo.icon;

  return (
    <div className={styles.outer}>
      <aside className={styles.sidebar}>
        <div className={styles.sidebarLogo}>
          <div className={styles.logoIcon}>SF</div>
          <div className={styles.logoText}>Skill<em className={styles.logoEm}>Flow</em></div>
        </div>
        <div className={styles.sidebarUser}>
          <div className={styles.userAvatar}>{initials}</div>
          <div className={styles.userMeta}>
            <div className={styles.userName}>{user.name}</div>
            <div className={styles.userRole}>Administrateur</div>
          </div>
        </div>
      </aside>

      <div className={styles.mainWrapper}>
        <div className={styles.topbar}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <TabIcon size={24} />
            <h1 className={styles.topTitle}>{tabInfo.label}</h1>
          </div>
          <div className={styles.topActions}>
            <div className={styles.searchBox}>
              <Search size={18} />
              <input className={styles.searchInput} placeholder="Rechercher..." />
            </div>
            <button className={styles.iconBtn} aria-label="Notifications">
              <Bell size={20} />
            </button>
            <button className={styles.iconBtn} aria-label="Aide">
              <HelpCircle size={20} />
            </button>
          </div>
        </div>
        <main className={styles.main}>
          {children}
        </main>
      </div>
      {/* <ChatbotButton urlIA="http://localhost:8000" /> */}
    </div>
  );
}
