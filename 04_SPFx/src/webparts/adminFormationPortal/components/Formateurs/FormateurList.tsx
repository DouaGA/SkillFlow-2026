// @ts-nocheck
/**
 * FormateurList - Version BeeExpert Premium pour le Portail Admin
 */
import * as React from 'react';
import { IFormateurListProps } from './IFormateurListProps';
import { 
  Edit2, 
  Trash2, 
  Mail, 
  Award, 
  BookOpen,
  User,
  Star,
  Users
} from 'lucide-react';
import styles from './FormateurList.module.scss';
import { type IEmploye } from '../../../../shared/services/EmployeService';

export default function FormateurList({ formateurs, onEdit, onDelete }: IFormateurListProps & { onDelete: (id: number) => void }): JSX.Element {
  if (formateurs.length === 0) {
    return (
      <div className={styles.listContainer} style={{ textAlign: 'center', padding: '100px 40px', borderStyle: 'dashed' }}>
        <div style={{ backgroundColor: '#F4F7FE', width: '80px', height: '80px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 24px' }}>
          <Users size={40} color="#A3AED0" />
        </div>
        <h3 style={{ margin: 0, color: '#1B2559', fontSize: '20px', fontWeight: 800 }}>Aucun formateur</h3>
        <p style={{ margin: '12px 0 0 0', color: '#707EAE', fontWeight: 500, maxWidth: '300px', marginInline: 'auto' }}>
          Il n'y a actuellement aucun expert pédagogique enregistré dans le système.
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
              <th style={{ paddingLeft: '32px' }}>Expert & Identité</th>
              <th>Spécialités Hub</th>
              <th>Niveau Expertise</th>
              <th>Activité L&D</th>
              <th>Score Engagement</th>
              <th style={{ paddingRight: '32px', textAlign: 'right' }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {formateurs.map((f: IEmploye, idx: number) => {
              const rating = f.Rating || 4.5 + (idx % 5) * 0.1;
              
              return (
                <tr key={f.Id || idx}>
                  <td style={{ paddingLeft: '32px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                      <div style={{ 
                        width: '48px', height: '48px', borderRadius: '16px', 
                        backgroundColor: '#EEE9FF', border: '1px solid #E0E5F2',
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        color: '#4318FF'
                      }}>
                        <User size={24} />
                      </div>
                      <div>
                        <div style={{ fontWeight: 800, color: '#1B2559', fontSize: '15px' }}>{f.Title}</div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginTop: '2px' }}>
                          <Mail size={12} color="#A3AED0" />
                          <span style={{ fontSize: '12px', color: '#707EAE', fontWeight: 500 }}>{f.Email}</span>
                        </div>
                      </div>
                    </div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', maxWidth: '200px' }}>
                      {f.Specialites ? f.Specialites.split(',').map((s, i) => (
                        <span key={i} className={styles.expertBadge} style={{ background: '#F4F7FE', color: '#4318FF', border: '1px solid #E0E5F2' }}>
                          {s.trim()}
                        </span>
                      )) : <span className={styles.expertBadge}>Polyvalent</span>}
                    </div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#1B2559', fontWeight: 700, fontSize: '13px' }}>
                      <Award size={16} color="#05CD99" /> {f.ExpertiseLevel || 'Senior'}
                    </div>
                    <div style={{ fontSize: '11px', color: '#707EAE', marginTop: '4px', fontWeight: 600 }}>Habilité SkillFlow</div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#2D3869', fontWeight: 700, fontSize: '13px' }}>
                      <BookOpen size={14} color="#4318FF" /> {f.SessionsAnimees || (idx * 2 + 3)} Sessions
                    </div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                      <span style={{ 
                        fontWeight: 800, color: '#FFB547', fontSize: '14px',
                        backgroundColor: '#fffbeb', padding: '2px 8px', borderRadius: '12px', border: '1px solid #fef3c7'
                      }}>
                         {rating.toFixed(1)}
                      </span>
                      <Star size={14} fill="#FFB547" color="#FFB547" />
                    </div>
                  </td>
                  <td style={{ paddingRight: '32px', textAlign: 'right' }}>
                    <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px' }}>
                      <button 
                        onClick={() => onEdit(f)}
                        className={styles.actionBtn}
                        title="Détails / Modifier"
                      >
                        <Edit2 size={16} />
                      </button>
                      <button 
                         onClick={() => onDelete(f.Id || 0)}
                         className={styles.actionBtn} 
                         style={{ borderColor: '#FFB547' }}
                         title="Retirer"
                      >
                        <Trash2 size={16} color="#FFB547" />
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
