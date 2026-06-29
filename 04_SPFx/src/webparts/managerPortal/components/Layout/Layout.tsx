import * as React from 'react';
import { Search, Bell, HelpCircle } from 'lucide-react';
// import ChatbotButton from '../Chatbot/ChatbotButton'; // TODO: Enable when Chatbot is ready for this portal
import styles from './Layout.module.scss';

interface ILayoutProps {
  children: React.ReactNode;
  user: { name: string; email: string };
  activeTab: string;
  onTabChange: (tab: string) => void;
}

const TAB_TITLES: Record<string, string> = {
  approbations: 'Approbations',
  equipe:       'Mon Équipe',
  budget:       'Budget',
  analytics:    'Analytics',
};

export default function Layout({ children, user, activeTab, onTabChange }: ILayoutProps): JSX.Element {
  const initials = user.name.split(' ').map((n: string) => n[0]).join('').toUpperCase().slice(0, 2);

  return (
    <div className={styles.outer}>
      {/* ── SIDEBAR ── */}
      <aside className={styles.sidebar}>
        {/* Logo */}
        <div className={styles.sidebarLogo}>
          <div className={styles.logoIcon}>SF</div>
          <div className={styles.logoText}>Skill<em className={styles.logoEm}>Flow</em></div>
        </div>

        {/* User info */}
        <div className={styles.sidebarUser}>
          <div className={styles.userAvatar}>{initials}</div>
          <div className={styles.userMeta}>
            <div className={styles.userName}>{user.name}</div>
            <div className={styles.userRole}>Manager</div>
          </div>
        </div>
      </aside>

      {/* ── MAIN AREA ── */}
      <div className={styles.mainWrapper}>
        {/* Topbar */}
        <div className={styles.topbar}>
          <h1 className={styles.topTitle}>{TAB_TITLES[activeTab] || 'SkillFlow'}</h1>
          <div className={styles.topActions}>
            <div className={styles.searchBox}>
              <Search size={18} />
              <input className={styles.searchInput} placeholder="Rechercher..." />
            </div>
            <button className={styles.iconBtn} aria-label="Notifications">
              <Bell size={20} />
              <span className={styles.notificationDot}></span>
            </button>
            <button className={styles.iconBtn} aria-label="Aide">
              <HelpCircle size={20} />
            </button>
          </div>
        </div>

        {/* Page content */}
        <main className={styles.main}>
          {children}
        </main>
      </div>

      {/* Floating Chatbot - TODO: Enable when Chatbot is ready for this portal */}
      {/* <ChatbotButton urlIA="http://localhost:8000" /> */}
    </div>
  );
}
