import * as React from 'react';
import { Search, Bell, HelpCircle, Menu, X, Home } from 'lucide-react';
import styles from './UniversalLayout.module.scss';

export interface IUniversalLayoutProps {
  children: React.ReactNode;
  user: { name: string; email: string };
  activeTab: string;
  onTabChange: (tab: string) => void;
  tabItems: Array<{ id: string; label: string; icon: React.ComponentType<Record<string, unknown>> }>;
  portalTitle: string;
  portalSubtitle?: string;
}

export default function UniversalLayout({
  children,
  user,
  activeTab,
  onTabChange,
  tabItems,
  portalTitle,
  portalSubtitle = '',
}: IUniversalLayoutProps): JSX.Element {
  const [sidebarOpen, setSidebarOpen] = React.useState(false);
  const initials = user.name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);
  const activeTabItem = tabItems.find(t => t.id === activeTab) || tabItems[0];
  const TabIcon = activeTabItem?.icon;

  // Close sidebar on tab click
  const handleTabClick = (tabId: string): void => {
    onTabChange(tabId);
    setSidebarOpen(false);
  };

  return (
    <div className={styles.layoutWrapper}>
      {/* ─── SIDEBAR ─── */}
      <aside className={`${styles.sidebar} ${sidebarOpen ? styles.sidebarOpen : ''}`}>
        {/* Logo */}
        <div className={styles.sidebarLogo}>
          <div className={styles.logoIcon}>SF</div>
          <div className={styles.logoText}>
            Skill<em className={styles.logoEm}>Flow</em>
          </div>
        </div>

        {/* Navigation */}
        <nav className={styles.sidebarNav}>
          {tabItems.map(item => {
            const Icon = item.icon;
            const isActive = item.id === activeTab;
            return (
              <button
                key={item.id}
                className={`${styles.navItem} ${isActive ? styles.navItemActive : ''}`}
                onClick={() => handleTabClick(item.id)}
                aria-current={isActive ? 'page' : undefined}
              >
                <Icon size={18} className={styles.navIcon} />
                <span className={styles.navLabel}>{item.label}</span>
              </button>
            );
          })}
        </nav>

        {/* User Info (Bottom) */}
        <div className={styles.sidebarUser}>
          <div className={styles.userAvatar}>{initials}</div>
          <div className={styles.userMeta}>
            <div className={styles.userName}>{user.name}</div>
            <div className={styles.userEmail}>{user.email}</div>
          </div>
        </div>

        {/* Close button (mobile) */}
        <button
          className={styles.sidebarCloseBtn}
          onClick={() => setSidebarOpen(false)}
          aria-label="Fermer le menu"
        >
          <X size={20} />
        </button>
      </aside>

      {/* ─── MAIN CONTENT ─── */}
      <div className={styles.mainWrapper}>
        {/* Top Bar */}
        <header className={styles.topbar}>
          <div className={styles.topbarLeft}>
            <button
              className={styles.menuToggle}
              onClick={() => setSidebarOpen(!sidebarOpen)}
              aria-label="Ouvrir le menu"
            >
              <Menu size={20} />
            </button>

            {TabIcon && <TabIcon size={20} className={styles.topbarIcon} />}
            <div className={styles.topbarTitleGroup}>
              <h1 className={styles.topbarTitle}>{portalTitle}</h1>
              {portalSubtitle && <p className={styles.topbarSubtitle}>{portalSubtitle}</p>}
            </div>
          </div>

          <div className={styles.topbarActions}>
            <button 
              className={styles.iconBtn} 
              aria-label="Retour à l'accueil" 
              title="Retour à l'accueil"
              onClick={() => onTabChange(tabItems[0]?.id)}
              style={{ display: 'flex', alignItems: 'center', gap: '6px', width: 'auto', padding: '0 12px', background: '#F4F7FE', borderRadius: '8px', color: '#1B2559', fontWeight: 600, fontSize: '13px', marginRight: '8px', border: '1px solid #E2E8F0' }}
            >
              <Home size={16} color="#4318FF" />
              Accueil
            </button>
            
            <div className={styles.searchBox}>
              <Search size={16} className={styles.searchIcon} />
              <input
                className={styles.searchInput}
                placeholder="Rechercher..."
                type="text"
              />
            </div>
            <button className={styles.iconBtn} aria-label="Notifications" title="Notifications">
              <Bell size={18} />
              <span style={{ 
                position: 'absolute', 
                top: '6px', 
                right: '6px', 
                background: '#EE5D50', 
                color: 'white', 
                borderRadius: '50%', 
                width: '14px', 
                height: '14px', 
                fontSize: '10px', 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center', 
                fontWeight: 'bold',
                boxShadow: '0 0 0 2px #fff'
              }}>
                3
              </span>
            </button>
            <button className={styles.iconBtn} aria-label="Aide" title="Aide">
              <HelpCircle size={18} />
            </button>
          </div>
        </header>

        {/* Content Area */}
        <main className={styles.content}>{children}</main>
      </div>

      {/* Sidebar Overlay (mobile) */}
      {sidebarOpen && (
        <div
          className={styles.sidebarOverlay}
          onClick={() => setSidebarOpen(false)}
          aria-hidden="true"
        />
      )}
    </div>
  );
}
