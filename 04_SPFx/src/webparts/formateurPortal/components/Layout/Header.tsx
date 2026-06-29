import * as React from 'react';
import { IHeaderProps } from './IHeaderProps';
import styles from './Header.module.scss';

export default function Header({ user }: IHeaderProps): JSX.Element {
  const initiale = user.name.charAt(0).toUpperCase();

  return (
    <header className={styles.header}>
      <div className={styles.logo}>
        <div className={styles.logoIcon}>SF</div>
        <h2 className={styles.logoText}>SkillFlow</h2>
      </div>
      <div className={styles.userInfo}>
        <span className={styles.userEmail}>{user.email}</span>
        <div className={styles.userAvatar} title={user.name}>
          {initiale}
        </div>
      </div>
    </header>
  );
}
