import * as React from 'react';
import { X, Download, Award } from 'lucide-react';
import styles from './CertificatePreview.module.scss';
import { Certificat } from '@/shared/hooks';

interface ICertificatePreviewProps {
  isOpen: boolean;
  onClose: () => void;
  certificat: Certificat | null;
  employeNom?: string;
}

export default function CertificatePreview({ isOpen, onClose, certificat, employeNom }: ICertificatePreviewProps): JSX.Element | null {
  if (!isOpen || !certificat) return null;

  // Formatting date to DD/MM/YYYY
  const formatDate = (dateStr: string) => {
    if (!dateStr) return '';
    try {
      const date = new Date(dateStr);
      return date.toLocaleDateString('fr-FR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric'
      });
    } catch {
      return dateStr;
    }
  };

  const formattedDate = formatDate(certificat.DateObtention);
  // Default to User Profile name or fallback
  const finalName = employeNom || 'Candidat SkillFlow';
  
  // We use the FormationTitle from the Certificat service, but since the hook only returns Title, we'll try to extract it
  // In the real world, the list 'Certifications' has FormationTitle. The hook returns 'Title'. We'll use Title.
  const formationTitle = certificat.Title;

  return (
    <div className={styles.modalOverlay} onClick={onClose}>
      <div className={styles.modalContent} onClick={e => e.stopPropagation()}>
        
        {/* Header */}
        <div className={styles.modalHeader}>
          <h2><Award size={20} color="#0078d4" /> {certificat.Title}</h2>
          <button className={styles.closeBtn} onClick={onClose} aria-label="Fermer">
            <X size={20} />
          </button>
        </div>

        {/* Body - The Certificate itself */}
        <div className={styles.modalBody}>
          <div className={styles.certificateWrapper}>
            {/* If the user puts the image in assets, it will be used. Otherwise fallback background */}
            <img 
              src={require('../../../../shared/assets/images/certificate_template.png')} 
              className={styles.certificateTemplate}
              alt="Modèle de certificat"
              onError={(e) => {
                // If the file is missing during dev/build, it might break require(), 
                // but usually SPFx handles missing assets by just returning a broken URL.
                // We provide a fallback CSS in the module.
                (e.target as HTMLImageElement).style.display = 'none';
              }}
            />
            
            <div className={styles.certificateContent}>
              <div className={styles.participantName}>
                {finalName}
              </div>
              <div className={styles.formationTitle}>
                {formationTitle}
              </div>
              <div className={styles.issueDate}>
                {formattedDate}
              </div>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className={styles.modalFooter}>
          <button className={styles.btnSecondary} onClick={onClose}>
            Fermer
          </button>
          <button 
            className={styles.btnPrimary} 
            onClick={() => {
              alert("L'impression ou le téléchargement PDF sera géré par CertificatPDFService prochainement.");
            }}
          >
            <Download size={18} /> Télécharger (PDF)
          </button>
        </div>
      </div>
    </div>
  );
}
