import * as React from 'react';
import { useState } from 'react';
import { IDemande } from '../../../../shared/services/DemandeService';
import { CheckCircle, XCircle, X, AlertCircle } from 'lucide-react';
import styles from './ValidationsTab.module.scss';

interface IDecisionModalProps {
  demande: IDemande;
  onClose: () => void;
  onConfirm: (id: number, decision: 'Approuver' | 'Refuser', comment: string) => Promise<void>;
}

export default function DecisionModal({ demande, onClose, onConfirm }: IDecisionModalProps): JSX.Element {
  const [comment, setComment] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (decision: 'Approuver' | 'Refuser') => {
    if (decision === 'Refuser' && !comment.trim()) {
      setError('Un commentaire est obligatoire en cas de refus.');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      await onConfirm(demande.Id!, decision, comment);
      onClose();
    } catch (err: any) {
      setError(err.message || "Erreur lors de la confirmation de la décision.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.modalOverlay}>
      <div className={styles.modalContent}>
        <div className={styles.modalHeader}>
          <h3>Décider : {demande.FormationTitre || demande.Title}</h3>
          <button onClick={onClose} className={styles.closeBtn} disabled={loading}><X size={20} /></button>
        </div>

        <div className={styles.modalBody}>
           <p style={{ marginBottom: '16px', color: '#707EAE', fontSize: '14px' }}>
              Employé : <strong>{demande.EmployeNom || 'Non renseigné'}</strong><br/>
              Manager : <strong>{demande.ManagerNom || 'Non renseigné'}</strong>
           </p>

          <div style={{ marginBottom: '24px' }}>
            <label style={{ display: 'block', marginBottom: '8px', fontWeight: 600, color: '#1B2559', fontSize: '13px' }}>
              Commentaire RH (obligatoire si refus)
            </label>
            <textarea
              style={{
                width: '100%', padding: '12px', border: '2px solid #E0E5F2', 
                borderRadius: '12px', height: '100px', resize: 'none',
                fontFamily: 'Poppins', fontSize: '14px', outline: 'none'
              }}
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              placeholder="Saisissez vos observations..."
              disabled={loading}
            />
          </div>

          {error && (
            <div style={{ padding: '12px', background: '#FEE9E7', color: '#EE5D50', borderRadius: '12px', marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '8px', fontSize: '13px', fontWeight: 600 }}>
               <AlertCircle size={16} /> {error}
            </div>
          )}

          <div style={{ display: 'flex', gap: '16px', justifyContent: 'flex-end' }}>
            <button 
                onClick={() => handleSubmit('Refuser')} 
                disabled={loading}
                style={{
                  background: '#EE5D50', color: 'white', padding: '12px 24px', borderRadius: '12px',
                  border: 'none', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '8px',
                  cursor: loading ? 'not-allowed' : 'pointer', opacity: loading ? 0.7 : 1
                }}
            >
              <XCircle size={18} /> Refuser
            </button>
            <button 
                onClick={() => handleSubmit('Approuver')} 
                disabled={loading}
                style={{
                  background: '#05CD99', color: 'white', padding: '12px 24px', borderRadius: '12px',
                  border: 'none', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '8px',
                  cursor: loading ? 'not-allowed' : 'pointer', opacity: loading ? 0.7 : 1
                }}
            >
              <CheckCircle size={18} /> Approuver
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
