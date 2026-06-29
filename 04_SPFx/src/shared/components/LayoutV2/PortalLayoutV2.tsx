import * as React from 'react';
import { usePortalFlow } from '../../context/PortalFlowContext';
import { ArrowLeft, ChevronUp, Home } from 'lucide-react';
import styles from './PortalLayoutV2.module.scss';

interface IPortalLayoutV2Props {
  children: React.ReactNode;
  user: { name: string; role: string; avatar?: string };
  title: string;
}

export const PortalLayoutV2: React.FC<IPortalLayoutV2Props> = ({ children, user, title }) => {
  const { viewStack, popView, goHome } = usePortalFlow();
  const [showScrollTop, setShowScrollTop] = React.useState(false);
  const contentRef = React.useRef<HTMLDivElement>(null);

  const homeTitles = [
    'Tableau de Bord', 
    'Portail Manager', 
    'Portail RH', 
    'Portail Formateur', 
    'Administration - Hub Global', 
    'Portail Administration', 
    'SkillFlow'
  ];
  const showBack = viewStack.length > 1 || !homeTitles.includes(title);

  const handleBack = () => {
    if (viewStack.length > 1) {
      popView();
    } else {
      goHome();
    }
  };

  const handleScroll = () => {
    if (contentRef.current) {
      setShowScrollTop(contentRef.current.scrollTop > 300);
    }
  };

  const scrollToTop = () => {
    if (contentRef.current) {
      contentRef.current.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  // Initials for avatar fallback
  const initials = user.name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);


  return (
    <div className={styles.container}>
      {/* ─── MINIMALIST HEADER ─── */}
      <header className={styles.header}>
        <div className={styles.headerLeft}>
          {showBack && (
            <button
              className={styles.backBtn}
              onClick={handleBack}
              aria-label="Retour"
              title="Retour"
            >
              <ArrowLeft size={18} />
              <span>Retour</span>
            </button>
          )}
          <h1 className={styles.pageTitle}>{title}</h1>
        </div>

        <div className={styles.userSection}>
          {showBack && (
            <button
              onClick={goHome}
              title="Retour à l'accueil"
              style={{ display: 'flex', alignItems: 'center', gap: '6px', width: 'auto', padding: '6px 12px', background: '#F4F7FE', borderRadius: '8px', color: '#1B2559', fontWeight: 600, fontSize: '13px', marginRight: '16px', border: '1px solid #E2E8F0', cursor: 'pointer' }}
            >
              <Home size={16} color="#4318FF" />
              Accueil
            </button>
          )}
          <div className={styles.userInfo}>
            <div className={styles.userName}>{user.name}</div>
            <div className={styles.userRoleBadge}>{user.role}</div>
          </div>
          <div className={styles.avatarCircle}>
            {user.avatar ? (
              <img 
                src={user.avatar} 
                alt={user.name} 
                onError={(e) => {
                  (e.target as HTMLImageElement).style.display = 'none';
                  (e.target as HTMLImageElement).parentElement!.innerHTML = `<span>${initials}</span>`;
                }}
              />
            ) : <span>{initials}</span>}
          </div>
        </div>
      </header>

      {/* ─── MAIN CONTENT ─── */}
      <main 
        className={styles.contentArea} 
        onScroll={handleScroll}
        ref={contentRef}
      >
        <div className={styles.innerContent}>
          {children}
        </div>

        {/* Floating Back to Top Button */}
        {showScrollTop && (
          <button 
            className={styles.scrollTopBtn} 
            onClick={scrollToTop}
            aria-label="Retour en haut"
          >
            <ChevronUp size={24} />
          </button>
        )}
      </main>
    </div>
  );
};

export default PortalLayoutV2;
