import * as React from 'react';
import { IWelcomeBannerProps } from './IWelcomeBannerProps';
import styles from './WelcomeBanner.module.scss';

export default function WelcomeBanner({ userName }: IWelcomeBannerProps): JSX.Element {
  const hour = new Date().getHours();
  let greeting = "Bonjour";
  if (hour >= 18) greeting = "Bonsoir";
  else if (hour >= 12) greeting = "Bon après-midi";

  return (
    <div className={styles.banner}>
      <div className={`${styles.blob} ${styles.blob1}`} />
      <div className={`${styles.blob} ${styles.blob2}`} />
      <div className={`${styles.blob} ${styles.blob3}`} />
      <div className={styles.content}>
        <h1 className={styles.title}>
          {greeting}, {userName} ! 👋
        </h1>
        <p className={styles.subtitle}>
          Prêt pour une nouvelle formation ?
        </p>
      </div>
    </div>
  );
}
