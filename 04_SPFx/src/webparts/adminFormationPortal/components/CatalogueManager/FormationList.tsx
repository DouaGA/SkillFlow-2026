/**
 * FormationList - Version BeeExpert Premium pour le Portail Admin
 */
import * as React from 'react';
import { IFormationListProps } from './IFormationListProps';
import { 
  Edit2, 
  Trash2, 
  BookOpen, 
  Database,
  Clock,
  Layers,
  CheckCircle
} from 'lucide-react';
import styles from './FormationList.module.scss';

export default function FormationList({ formations, onEdit, onDelete, onApprove }: IFormationListProps): JSX.Element {
  if (formations.length === 0) {
    return (
      <div className={styles.listContainer} style={{ textAlign: 'center', padding: '100px 40px', borderStyle: 'dashed' }}>
        <div style={{ backgroundColor: '#EEF2FB', width: '80px', height: '80px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 24px' }}>
          <Database size={40} color="#A3AED0" />
        </div>
        <h3 style={{ margin: 0, color: '#1B2559', fontSize: '20px', fontWeight: 800 }}>Référentiel vide</h3>
        <p style={{ margin: '12px 0 0 0', color: '#707EAE', fontWeight: 500, maxWidth: '300px', marginInline: 'auto' }}>
          Aucun module n'a été trouvé dans le catalogue global.
        </p>
      </div>
    );
  }

  return (
    <div className={styles.listContainer}>
      <div style={{ overflowX: 'auto' }}>
        <table className={styles.premiumTable}>
          <thead>
            <tr>
              <th style={{ paddingLeft: '32px' }}>Formation & Référence</th>
              <th>Catégorie / Niveau</th>
              <th>Configuration</th>
              <th>Tarification</th>
              <th>Statut</th>
              <th style={{ paddingRight: '32px', textAlign: 'right' }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {formations.map((f, idx) => (
              <tr key={f.Id || idx}>
                <td style={{ paddingLeft: '32px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                    <div style={{ 
                      backgroundColor: f.Actif ? 'rgba(245, 166, 35, 0.1)' : '#EEF2FB', 
                      padding: '12px', borderRadius: '16px', border: `1px solid ${f.Actif ? 'rgba(245, 166, 35, 0.2)' : '#E0E5F2'}` 
                    }}>
                      <BookOpen size={20} color={f.Actif ? '#F5A623' : '#A3AED0'} />
                    </div>
                    <div>
                      <div style={{ fontWeight: 800, color: '#1B2559', fontSize: '15px' }}>{f.Title}</div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginTop: '4px' }}>
                         <span style={{ fontSize: '11px', color: '#707EAE', fontWeight: 700, fontFamily: 'monospace', backgroundColor: '#EEF2FB', padding: '2px 8px', borderRadius: '6px' }}>
                           {f.Code}
                         </span>
                      </div>
                    </div>
                  </div>
                </td>
                <td>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#2D3869', fontWeight: 700, fontSize: '13px' }}>
                    <Layers size={14} color="#A3AED0" /> {f.Domaine}
                  </div>
                  <div style={{ color: '#707EAE', fontSize: '12px', marginTop: '6px', fontWeight: 500 }}>{f.Niveau}</div>
                </td>
                <td>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#1B2559', fontWeight: 700, fontSize: '13px' }}>
                    <Clock size={14} color="#A3AED0" /> {f.DureeJours} Jours
                  </div>
                  <div style={{ color: '#707EAE', fontSize: '12px', marginTop: '6px', fontWeight: 500 }}>Max: {f.PlacesDisponibles} pers.</div>
                </td>
                <td>
                   <div style={{ display: 'flex', alignItems: 'flex-start', flexDirection: 'column' }}>
                      <div style={{ color: '#05CD99', fontWeight: 900, fontSize: '16px', display: 'flex', alignItems: 'center', gap: '4px' }}>
                        {f.Prix?.toLocaleString()} <span style={{ fontSize: '11px', opacity: 0.8 }}>TND</span>
                      </div>
                      <div style={{ fontSize: '10px', color: '#A3AED0', fontWeight: 600 }}>Par session</div>
                   </div>
                </td>
                <td>
                  {(f.Statut as any) === 'Validee_RH' ? (
                    <div className={`${styles.statusBadge}`} style={{ backgroundColor: 'rgba(245, 166, 35, 0.1)', color: '#F5A623' }}>
                      <div className={styles.statusDot} style={{ backgroundColor: '#F5A623' }} />
                      Attente Admin
                    </div>
                  ) : (f.Statut as any) === 'Proposee' ? (
                    <div className={`${styles.statusBadge}`} style={{ backgroundColor: 'rgba(163, 174, 208, 0.1)', color: '#A3AED0' }}>
                      <div className={styles.statusDot} style={{ backgroundColor: '#A3AED0' }} />
                      Proposition
                    </div>
                  ) : (
                    <div className={`${styles.statusBadge} ${f.Actif ? styles.active : styles.suspended}`}>
                      <div className={`${styles.statusDot} ${f.Actif ? styles.active : styles.suspended}`} />
                      {f.Actif ? 'Actif' : 'Suspendu'}
                    </div>
                  )}
                </td>
                <td style={{ paddingRight: '32px', textAlign: 'right' }}>
                  <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px' }}>
                    {(f.Statut as any) === 'Validee_RH' && onApprove && (
                      <button 
                        onClick={() => onApprove(f.Id!)}
                        className={styles.actionBtn}
                        style={{ backgroundColor: '#05CD99', color: 'white' }}
                        title="Approuver et Publier"
                      >
                        <CheckCircle size={16} />
                      </button>
                    )}
                    <button 
                      onClick={() => onEdit(f)}
                      className={styles.actionBtn}
                      title="Modifier"
                    >
                      <Edit2 size={16} />
                    </button>
                    <button 
                      onClick={() => onDelete(f.Id ?? 0)}
                      className={`${styles.actionBtn} ${styles.delete}`}
                      title="Supprimer"
                    >
                      <Trash2 size={16} />
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
