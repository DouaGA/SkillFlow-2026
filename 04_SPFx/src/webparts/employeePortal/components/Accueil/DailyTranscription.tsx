import * as React from 'react';
import styles from './DailyTranscription.module.scss';

interface IDailyTranscriptionProps {
  texte: string;
  progression: number;
}

export default function DailyTranscription({ texte, progression }: IDailyTranscriptionProps): JSX.Element {
  return (
    <div className={styles.card}>
      <h3 className={styles.title}>💡 Conseil du jour</h3>
      <p className={styles.quote}>&quot;{texte}&quot;</p>
      {progression > 0 && (
        <div className={styles.progressSection}>
          <p className={styles.progressLabel}>Progression: {progression}%</p>
          <progress
            className={styles.progressBar}
            value={progression}
            max={100}
          />
        </div>
      )}
    </div>
  );
}
