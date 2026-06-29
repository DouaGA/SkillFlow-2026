// @ts-nocheck
/**
 * CertificatList - Version BeeExpert Premium pour le Portail Admin
 */
import * as React from 'react';
import { ICertificatListProps } from './ICertificatListProps';
import {
  Award,
  Calendar,
  User,
  FileType,
  Eye,
  MoreVertical
} from 'lucide-react';
import styles from './CertificatList.module.scss';

export default function CertificatList({ certificats }: ICertificatListProps): JSX.Element {
  if (certificats.length === 0) {
    return (
      <div className={styles.listContainer} style={{ textAlign: 'center', padding: '100px 40px', borderStyle: 'dashed' }}>
        <div style={{ backgroundColor: '#FFF8EC', width: '80px', height: '80px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 24px' }}>
          <Award size={40} color="#F5A623" />
        </div>
        <h3 style={{ margin: 0, color: '#1B2559', fontSize: '20px', fontWeight: 800 }}>Aucun certificat</h3>
        <p style={{ margin: '12px 0 0 0', color: '#707EAE', fontWeight: 500, maxWidth: '300px', marginInline: 'auto' }}>
          Les certificats apparaîtront ici une fois les formations validées et les sessions terminées.
        </p>
      </div>
    );
  }

  const formatDate = (date: string | Date | undefined): string => {
    if (!date) return 'N/A';
    const d = new Date(date);
    return d.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' });
  };

  return (
    <div className={styles.listContainer}>
      <div style={{ overflowX: 'auto' }}>
        <table className={styles.premiumTable}>
          <thead>
            <tr>
              <th style={{ paddingLeft: '32px' }}>ID & Référence</th>
              <th>Bénéficiaire</th>
              <th>Formation / Module</th>
              <th>Dates Clés</th>
              <th>Authenticité</th>
              <th style={{ paddingRight: '32px', textAlign: 'right' }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {certificats.map((c, idx) => (
              <tr key={c.Id || idx}>
                <td style={{ paddingLeft: '32px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                    <div style={{
                      backgroundColor: '#F4F7FE', padding: '10px', borderRadius: '12px', border: '1px solid #E0E5F2'
                    }}>
                      <FileType size={18} color="#707EAE" />
                    </div>
                    <div>
                      <div style={{ fontWeight: 800, color: '#1B2559', fontSize: '14px' }}>#{c.Id}</div>
                      <div style={{ fontSize: '11px', color: '#A3AED0', marginTop: '2px', fontFamily: 'monospace', fontWeight: 600 }}>
                        {c.NumeroCertificat || 'REF-PENDING'}
                      </div>
                    </div>
                  </div>
                </td>
                <td>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <div style={{
                      width: '36px', height: '36px', borderRadius: '12px', backgroundColor: '#EEE9FF',
                      display: 'flex', alignItems: 'center', justifyContent: 'center', border: '1px solid #E0E5F2'
                    }}>
                      <User size={16} color="#4318FF" />
                    </div>
                    <div>
                      <div style={{ fontWeight: 800, color: '#1B2559', fontSize: '14px' }}>{c.EmployeNom}</div>
                      <div style={{ fontSize: '11px', color: '#707EAE', fontWeight: 600 }}>Matricule: {c.EmployeId || 'N/A'}</div>
                    </div>
                  </div>
                </td>
                <td>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#1B2559', fontWeight: 700, fontSize: '13px' }}>
                    <Award size={14} color="#F5A623" /> {c.FormationTitle}
                  </div>
                  <div style={{ color: '#707EAE', fontSize: '11px', marginTop: '4px', fontWeight: 600 }}>SkillFlow Certification</div>
                </td>
                <td>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#1B2559', fontSize: '12px', fontWeight: 700 }}>
                    <Calendar size={14} color="#A3AED0" /> {formatDate(c.DateObtention)}
                  </div>
                  <div style={{ fontSize: '11px', color: c.DateExpiration ? '#EE5D50' : '#05CD99', marginTop: '4px', fontWeight: 800 }}>
                    {c.DateExpiration ? `Expire : ${formatDate(c.DateExpiration)}` : 'Valide à vie'}
                  </div>
                </td>
                <td>
                  <div className={`${styles.statusBadge} ${c.Verifie ? styles.verifie : styles.attente}`}>
                    <div className={`${styles.statusDot} ${c.Verifie ? styles.verifie : styles.attente}`} />
                    {c.Verifie ? 'Authentifié' : 'En attente'}
                  </div>
                </td>
                <td style={{ paddingRight: '32px', textAlign: 'right' }}>
                  <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px' }}>
                    <button
                      onClick={() => window.open(c.LienCertificat, '_blank')}
                      className={styles.actionBtn}
                      title="Visualiser le certificat"
                    >
                      <Eye size={16} />
                    </button>
                    <button className={styles.actionBtn}>
                      <MoreVertical size={16} />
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

