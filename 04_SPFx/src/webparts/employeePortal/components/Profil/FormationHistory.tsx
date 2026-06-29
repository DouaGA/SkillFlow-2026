/**
 * FormationHistory - Historique premium des avancements (IAvancement)
 */
import * as React from 'react';
import { 
  Download,
  History,
  CheckCircle2,
  Clock,
  FileText
} from 'lucide-react';
import styles from './Profil.module.scss';
import { type IAvancement } from '../../../../shared/services/EmployeService';

interface IFormationHistoryProps {
  historique: IAvancement[];
}

export default function FormationHistory({ historique }: IFormationHistoryProps): JSX.Element {
  if (historique.length === 0) {
    return (
      <div className={styles.emptyStateSimple} style={{ padding: '40px 20px', border: '1px dashed #e2e8f0', borderRadius: '16px' }}>
        <History size={32} color="#94a3b8" />
        <p style={{ color: '#64748b', fontSize: '14px', marginTop: '12px' }}>Aucun historique d'avancement pour le moment.</p>
      </div>
    );
  }

  const formatDate = (date?: string): string => {
    if (!date) return 'N/A';
    return new Date(date).toLocaleDateString('fr-FR', {
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    });
  };

  return (
    <div className={styles.historyContainer}>
      <div className={styles.sectionHeader} style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <History size={24} color="#F5A623" />
          <h3 className={styles.panelTitle} style={{ fontSize: '20px' }}>Suivi Apprenant</h3>
        </div>
      </div>

      <div className={styles.tableWrapper}>
        <table className={styles.premiumTable}>
          <thead>
            <tr>
              <th style={{ width: '30%' }}>Formation</th>
              <th>Approuvé le</th>
              <th>Débuté le</th>
              <th>Statut</th>
              <th>Résultat</th>
              <th style={{ textAlign: 'center' }}>Rapport</th>
            </tr>
          </thead>
          <tbody>
             {historique.map((item, idx) => (
              <tr key={item.Id || idx}>
                <td className={styles.eventCell}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <div style={{ padding: '8px', background: '#F4F7FE', borderRadius: '10px', color: '#1B2559' }}>
                      <FileText size={18} />
                    </div>
                    <div className={styles.eventMain}>{item.Title}</div>
                  </div>
                </td>
                <td className={styles.dateCell}>{formatDate(item.AdvancementDate)}</td>
                <td className={styles.dateCell}>{formatDate(item.AdvancementDate)}</td>
                <td className={styles.statusCell}>
                   <div style={{ 
                     display: 'flex', alignItems: 'center', gap: '8px', 
                     background: item.TrainingCompleted ? 'rgba(5, 205, 153, 0.1)' : 'rgba(245, 166, 35, 0.1)',
                     padding: '4px 12px', borderRadius: '20px', width: 'fit-content'
                   }}>
                     <span className={styles.statusDot} style={{ background: item.TrainingCompleted ? '#05CD99' : '#F5A623' }} />
                     <span style={{ fontSize: '12px', fontWeight: 800, color: item.TrainingCompleted ? '#05CD99' : '#F5A623' }}>
                        {item.TrainingCompleted ? 'Terminé' : 'En cours'}
                     </span>
                   </div>
                </td>
                <td className={styles.statusCell}>
                   <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                      {item.TrainingCompleted ? (
                        <><CheckCircle2 size={14} color="#05CD99" /> <span style={{ fontWeight: 700, color: '#05CD99' }}>Réussi</span></>
                      ) : (
                        <><Clock size={14} color="#F5A623" /> <span style={{ fontWeight: 700, color: '#F5A623' }}>En cours</span></>
                      )}
                   </div>
                </td>
                <td style={{ textAlign: 'center' }}>
                  <button className={styles.iconBtn} style={{ color: '#F5A623' }} disabled={!item.TrainingCompleted}>
                    <Download size={18} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}




