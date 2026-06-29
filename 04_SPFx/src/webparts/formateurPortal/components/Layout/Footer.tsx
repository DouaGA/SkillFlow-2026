import * as React from 'react';
import { IFooterProps } from './IFooterProps';
import styles from './Footer.module.scss';

export default function Footer({ version = '1.0' }: IFooterProps): JSX.Element {
  return (
    <footer className={styles.footer}>
      <div className={styles.content}>
        <div className={styles.copyright}>
          © 2026 SkillFlow - Version {version}
        </div>
        <div className={styles.links}>
          <span className={styles.link}>Aide</span>
          <span className={styles.link}>Confidentialité</span>
          <span className={styles.link}>Contact</span>
        </div>
      </div>
    </footer>
  );
}
