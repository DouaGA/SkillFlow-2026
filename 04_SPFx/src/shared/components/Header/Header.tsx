import * as React from 'react';
import styles from './Header.module.scss';

interface IHeaderProps {
  user: { name: string; email: string };
  pageTitle?: string;
}

import { User } from 'lucide-react';

export const Header: React.FC<IHeaderProps> = ({ user, pageTitle = 'SkillFlow' }) => {
  const [showMenu, setShowMenu] = React.useState(false);

  return (
    <div className={styles.header}>
      <div className={styles.userSection}>
        <div className={styles.userInfo}>
          <div className={styles.userName}>{user.name}</div>
          <div className={styles.userEmail}>{user.email}</div>
        </div>
        <div className={styles.userMenuContainer}>
          <button
            className={styles.avatar}
            onClick={() => setShowMenu(!showMenu)}
            type="button"
            aria-label="Menu utilisateur"
          >
            <User size={20} color="#F5A623" />
          </button>
          {showMenu && (
            <div className={styles.dropdown}>
              <button className={styles.dropdownItem} type="button">
                ⚙️ Paramètres
              </button>
              <button className={styles.dropdownItem} type="button">
                🔐 Sécurité
              </button>
              <hr className={styles.divider} />
              <button className={styles.dropdownItem} type="button">
                🚪 Déconnexion
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Header;
