import * as React from 'react';
import { useState } from 'react';
import styles from './MainLayout.module.scss';

interface IMainLayoutProps {
  children: React.ReactNode;
  userEmail?: string;
  userName?: string;
  currentPage?: string;
}

export const MainLayout: React.FC<IMainLayoutProps> = ({
  children,
  userEmail = '',
  userName = 'Utilisateur',
  currentPage = 'Accueil'
}) => {
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);

  return (
    <div className={styles.mainLayout}>
      <aside className={`${styles.sidebar} ${!isSidebarOpen ? styles.closed : ''}`}>
        <div className={styles.sidebarHeader}>
          <div className={styles.logo}>
            <span className={styles.logoIcon}>SF</span>
            <span className={styles.logoText}>SkillFlow</span>
          </div>
        </div>

        <nav className={styles.nav}>
          {/* Navigation items inserted per portal */}
        </nav>

        <div className={styles.userCard}>
          <div className={styles.avatar}>{userName.charAt(0).toUpperCase()}</div>
          <div className={styles.userInfo}>
            <div className={styles.userName}>{userName}</div>
            <div className={styles.userEmail}>{userEmail}</div>
          </div>
        </div>
      </aside>

      <main className={styles.mainContent}>
        <header className={styles.topbar}>
          <div className={styles.topbarLeft}>
            <button
              className={styles.toggleBtn}
              onClick={() => setIsSidebarOpen(!isSidebarOpen)}
              aria-label="Toggle sidebar"
            >
              ☰
            </button>
            <span className={styles.pageTitle}>{currentPage}</span>
          </div>

          <div className={styles.topbarRight}>
            <input
              type="text"
              placeholder="Rechercher une formation..."
              className={styles.searchInput}
            />
            <button className={styles.iconBtn} title="Notifications">🔔</button>
            <button className={styles.iconBtn} title="Aide">?</button>
          </div>
        </header>

        <div className={styles.content}>
          {children}
        </div>
      </main>
    </div>
  );
};

export default MainLayout;
