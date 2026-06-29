import * as React from 'react';
import FormationProgrammeCard from './FormationProgrammeCard';
import FormationHistoriqueCard from './FormationHistoriqueCard';
import { PackageOpen } from 'lucide-react';
import styles from './MesFormationsTab.module.scss';

interface IFormationsListProps {
  formations: any[];
  type: 'programmee' | 'terminee';
  emptyMessage: string;
}

export default function FormationsList({ formations, type, emptyMessage }: IFormationsListProps): JSX.Element {
  if (formations.length === 0) {
    return (
      <div className={styles.emptyState}>
        <PackageOpen size={48} className={styles.emptyIcon} />
        <p className={styles.emptyText}>{emptyMessage}</p>
      </div>
    );
  }

  return (
    <div className={styles.formationsGrid}>
      {formations.map(formation => (
        type === 'programmee' ? (
          <FormationProgrammeCard key={formation.Id} formation={formation} />
        ) : (
          <FormationHistoriqueCard key={formation.Id} formation={formation} />
        )
      ))}
    </div>
  );
}

