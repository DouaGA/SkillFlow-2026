import * as React from 'react';
import { useState } from 'react';
import { 
  Award, 
  Calendar, 
  ShieldCheck, 
  ShieldAlert,
  FileText,
  Download,
  Trash2,
  X
} from 'lucide-react';
import styles from './Profil.module.scss';
import { type ICertificat } from '../../../../shared/types';

interface ICertificationsProps {
  certifications: ICertificat[];
  onDeleteCertificat?: (certificatId: number) => Promise<void>;
}

export default function Certifications({ certifications, onDeleteCertificat }: ICertificationsProps): JSX.Element {
  const [selectedCert, setSelectedCert] = useState<string | null>(null);

  if (certifications.length === 0) {
    return (
      <div className={styles.emptyStateSimple}>
        <Award size={32} color="#94a3b8" />
        <p>Aucune certification enregistrée.</p>
      </div>
    );
  }

  const formatDate = (date?: string | Date): string => {
    if (!date) return 'N/A';
    return new Date(date).toLocaleDateString('fr-FR', {
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    });
  };

  return (
    <>
      <div className={styles.certificationsGrid}>
        {certifications.map(cert => {
          const isExpired = cert.DateExpiration ? new Date(cert.DateExpiration) < new Date() : false;
          
          return (
            <div key={cert.Id} className={styles.certCard}>
              <div className={styles.certHeader}>
                <div className={styles.certIconBg}>
                  <Award size={20} color="#0078d4" />
                </div>
                <div className={styles.certMainInfo}>
                  <div className={styles.certTitle}>{cert.FormationTitle || cert.Title}</div>
                  <div className={styles.certRef}>Réf: {cert.NumeroCertificat || 'SF-2026-ACTIVE'}</div>
                </div>
                <div className={styles.certBadgeWrapper}>
                  {cert.Verifie ? (
                    <span className={styles.badgeVerified} title="Vérifié par SkillFlow">
                      <ShieldCheck size={14} /> Vérifié
                    </span>
                  ) : (
                    <span className={styles.badgePending}>
                      <ShieldAlert size={14} /> En attente
                    </span>
                  )}
                </div>
              </div>

              <div className={styles.certMeta}>
                 <div className={styles.metaLabel}>
                    <Calendar size={14} /> Obtenu le {formatDate(cert.DateObtention)}
                 </div>
                 {cert.DateExpiration && (
                   <div className={`${styles.metaLabel} ${isExpired ? styles.expired : ''}`}>
                      <Calendar size={14} /> Expire le {formatDate(cert.DateExpiration)}
                   </div>
                 )}
              </div>

              <div className={styles.certActions}>
                 <button 
                   className={styles.viewDocBtn}
                   onClick={() => cert.LienCertificat && setSelectedCert(cert.LienCertificat)}
                 >
                   <FileText size={14} /> Voir le document
                 </button>
                 <button className={styles.downloadBtn} onClick={() => cert.LienCertificat && window.open(cert.LienCertificat, '_blank')}>
                    <Download size={14} />
                 </button>
                 {onDeleteCertificat && (
                   <button 
                     className={styles.deleteBtn}
                     onClick={() => {
                       if (window.confirm('Êtes-vous sûr de vouloir supprimer ce certificat?')) {
                         onDeleteCertificat(cert.Id!).catch(err => {
                           console.error('Erreur suppression certificat:', err);
                           alert('Erreur lors de la suppression du certificat');
                         });
                       }
                     }}
                     title="Supprimer le certificat"
                   >
                     <Trash2 size={14} />
                   </button>
                 )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Modal de Prévisualisation */}
      {selectedCert && (
        <div className={styles.previewOverlay} onClick={() => setSelectedCert(null)}>
          <div className={styles.previewContent} onClick={e => e.stopPropagation()}>
            <button className={styles.closeBtn} onClick={() => setSelectedCert(null)}>
              <X size={24} />
            </button>
            <div className={styles.previewImageHeader}>
               <h3>Aperçu du Certificat</h3>
            </div>
            <div className={styles.previewBody}>
              {selectedCert.toLowerCase().endsWith('.pdf') ? (
                <embed 
                  src={`${selectedCert}#toolbar=0&navpanes=0`} 
                  type="application/pdf"
                  className={styles.pdfPreview}
                />
              ) : (
                <img src={selectedCert} alt="Certificat" className={styles.certImagePreview} />
              )}
            </div>
            <div className={styles.previewFooter}>
               <a href={selectedCert} download className={styles.downloadFullBtn}>
                  <Download size={18} /> Télécharger l'original
               </a>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
