import * as React from 'react';
import { Sun, Moon } from 'lucide-react';
import { useTheme } from '../../context/ThemeContext';
import styles from './ThemeToggle.module.scss';

export const ThemeToggle: React.FC = () => {
  const { theme, toggleTheme } = useTheme();

  return (
    <button 
      className={`${styles.toggle} ${theme === 'dark' ? styles.dark : styles.light}`}
      onClick={toggleTheme}
      title={theme === 'light' ? 'Activer le mode sombre' : 'Activer le mode clair'}
      aria-label="Changer le thème"
    >
      <div className={styles.track}>
        <div className={styles.thumb}>
          {theme === 'light' ? (
            <Sun size={14} className={styles.icon} />
          ) : (
            <Moon size={14} className={styles.icon} />
          )}
        </div>
      </div>
    </button>
  );
};

export default ThemeToggle;
