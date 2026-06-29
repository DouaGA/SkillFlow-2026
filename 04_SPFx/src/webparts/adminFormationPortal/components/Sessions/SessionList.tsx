// @ts-nocheck
/**
 * SessionList - Version BeeExpert Premium pour le Portail Admin
 */
import * as React from 'react';
import { ISessionListProps } from './ISessionListProps';
import { 
  Edit2, 
  Trash2, 
  Calendar, 
  MapPin, 
  Clock,
  UserCheck
} from 'lucide-react';
import styles from './SessionList.module.scss';
import { type ISession } from '../../../../shared/services/SessionService';

export default function SessionList({ sessions, onEdit, onDelete }: ISessionListProps): JSX.Element {
  if (sessions.length === 0) {
    return (
      <div className={styles.listContainer} style={{ textAlign: 'center', padding: '100px 40px', borderStyle: 'dashed' }}>
        <div style={{ backgroundColor: '#EEF2FB', width: '80px', height: '80px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 24px' }}>
          <Calendar size={40} color="#A3AED0" />
        </div>
        <h3 style={{ margin: 0, color: '#1B2559', fontSize: '20px', fontWeight: 800 }}>Aucune session</h3>
        <p style={{ margin: '12px 0 0 0', color: '#707EAE', fontWeight: 500, maxWidth: '300px', marginInline: 'auto' }}>
          Il n'y a actuellement aucune session de formation programmée dans le système.
        </p>
      </div>
    );
  }

  const getStatusClass = (status: string) => {
    switch (status) {
      case 'Proposée': return styles.proposee;
      case 'Programmée': return styles.programmee;
      case 'Confirmée': return styles.confirmee;
      case 'En cours': return styles.encours;
      case 'Terminée': return styles.terminee;
      default: return '';
    }
  };

  return (
    <div className={styles.listContainer}>
      <div style={{ overflowX: 'auto' }}>
        <table className={styles.premiumTable}>
          <thead>
            <tr>
              <th style={{ paddingLeft: '32px' }}>Session & Module</th>
              <th>Date & Horaire</th>
              <th>Lieu / Formateur</th>
              <th>Occupation</th>
              <th>Statut</th>
              <th style={{ paddingRight: '32px', textAlign: 'right' }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {sessions.map((s: ISession, idx) => {
              const occPercent = Math.min(100, Math.round(((s.PlacesOccupees || 0) / (s.PlacesMax || 10)) * 100));
              const statusClass = getStatusClass(s.Statut || 'Programmée');

              return (
                <tr key={s.Id || idx}>
                  <td style={{ paddingLeft: '32px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                      <div style={{ 
                        backgroundColor: '#EEE9FF', 
                        padding: '12px', borderRadius: '16px', border: '1px solid #E0E5F2' 
                      }}>
                        <Calendar size={20} color="#4318FF" />
                      </div>
                      <div>
                        <div style={{ fontWeight: 800, color: '#1B2559', fontSize: '15px' }}>{s.FormationTitre || s.Title}</div>
                        <div style={{ fontSize: '11px', color: '#707EAE', fontWeight: 700, textTransform: 'uppercase', marginTop: '4px' }}>
                          ID: #{s.Id || 'NEW'}
                        </div>
                      </div>
                    </div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#1B2559', fontWeight: 700, fontSize: '13px' }}>
                      <Clock size={14} color="#A3AED0" /> {s.DateDebut ? new Date(s.DateDebut).toLocaleDateString() : 'Non définie'}
                    </div>
                    <div style={{ color: '#707EAE', fontSize: '12px', marginTop: '6px', fontWeight: 500 }}>
                      {s.HeureDebut || '--:--'} - {s.HeureFin || '--:--'}
                    </div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#2D3869', fontWeight: 700, fontSize: '13px' }}>
                      <MapPin size={14} color="#A3AED0" /> {s.Salle || 'À définir'}
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#707EAE', fontSize: '12px', marginTop: '6px', fontWeight: 600 }}>
                      <UserCheck size={12} /> {s.FormateurNom || 'Non assigné'}
                    </div>
                  </td>
                  <td>
                    <div className={styles.occWrapper}>
                       <div className={styles.occText}>
                          <span>{s.PlacesOccupees || 0} / {s.PlacesMax || 10}</span>
                          <span>{occPercent}%</span>
                       </div>
                       <div className={styles.occBar}>
                          <div className={styles.fill} style={{ width: `${occPercent}%`, backgroundColor: occPercent > 90 ? '#EE5D50' : '#F5A623' }} />
                       </div>
                    </div>
                  </td>
                  <td>
                    <div className={`${styles.statusBadge} ${statusClass}`}>
                      <div className={`${styles.statusDot} ${statusClass}`} />
                      {s.Statut}
                    </div>
                  </td>
                  <td style={{ paddingRight: '32px', textAlign: 'right' }}>
                    <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px' }}>
                      <button 
                        onClick={() => onEdit(s)}
                        className={styles.pillBtn}
                        title="Détails / Modifier"
                      >
                        <Edit2 size={16} />
                      </button>
                      <button 
                        onClick={() => onDelete(s.Id ?? 0)}
                        className={`${styles.pillBtn} ${styles.delete}`}
                        title="Supprimer"
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
