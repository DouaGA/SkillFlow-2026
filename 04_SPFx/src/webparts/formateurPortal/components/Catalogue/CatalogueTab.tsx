import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { FormationService } from '../../../../shared/services/FormationService';
import { FormatorService } from '../../../../shared/services/FormatorService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { Clock, Loader2, DollarSign, CheckCircle, AlertCircle, BookOpen, ChevronRight } from 'lucide-react';
import styles from './CatalogueTab.module.scss';

export default function CatalogueTab({ context }: { context?: any }): JSX.Element {
  const [formations, setFormations] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const { initialized, userProfile } = useContext(SharePointContext);
  const [processingId, setProcessingId] = useState<number | null>(null);
  const [message, setMessage] = useState<{ text: string, type: 'success' | 'error' } | null>(null);

  useEffect(() => {
    if (initialized) {
      void loadData();
    }
  }, [initialized]);

  const loadData = async () => {
    try {
      setLoading(true);
      const data = await FormationService.getAll();
      setFormations(data || []);
    } catch (e) {
      console.error(e);
      setMessage({ text: "Erreur lors du chargement du catalogue", type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleTakeCharge = async (formation: any) => {
    if (!userProfile?.Id) {
      alert("Erreur: Profil utilisateur non identifié. Veuillez recharger la page.");
      return;
    }

    if (!window.confirm(`Voulez-vous proposer vos services pour la formation "${formation.Title}" ? L'administrateur recevra votre proposition pour validation.`)) {
      return;
    }

    try {
      setProcessingId(formation.Id);
      setMessage(null);

      const success = await FormatorService.takeChargeOfFormation(
        formation.Id,
        formation.Title,
        userProfile.Id,
        userProfile.Title || context?.pageContext?.user?.displayName || "Formateur"
      );

      if (success) {
        setMessage({
          text: `Félicitations ! Vous avez pris en charge "${formation.Title}". Une nouvelle session a été ajoutée à votre planning.`,
          type: 'success'
        });
      }
    } catch (e) {
      console.error(e);
      setMessage({ text: "Erreur lors de la prise en charge. Veuillez réessayer plus tard.", type: 'error' });
    } finally {
      setProcessingId(null);
    }
  };

  if (loading) {
    return (
      <div className={styles.loaderContainer} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '100px', color: '#1B2559' }}>
        <Loader2 className={styles.spinner} size={48} />
        <p style={{ marginTop: '20px', fontWeight: 600, color: '#A3AED0', fontSize: '18px' }}>Exploration du catalogue...</p>
      </div>
    );
  }

  return (
    <div className={styles.catalogueContainer}>
      <header className={styles.headerRow}>
        <div>
          <h2 className={styles.title}>Catalogue Expert</h2>
          <p className={styles.subtitle}>Sélectionnez une formation pour la dispenser et l'ajouter à votre planning</p>
        </div>
      </header>

      {message && (
        <div className={message.type === 'success' ? styles.successMsg : styles.errorMsg} style={{
          padding: '20px',
          borderRadius: '16px',
          marginBottom: '32px',
          display: 'flex',
          alignItems: 'center',
          gap: '16px',
          backgroundColor: message.type === 'success' ? '#F0FDF4' : '#FEF2F2',
          color: message.type === 'success' ? '#166534' : '#991B1B',
          border: `1px solid ${message.type === 'success' ? '#BBF7D0' : '#FECACA'}`,
          boxShadow: '0 4px 12px rgba(0,0,0,0.05)',
          animation: 'slideInDown 0.4s ease-out'
        }}>
          {message.type === 'success' ? <CheckCircle size={24} color="#22C55E" /> : <AlertCircle size={24} color="#EF4444" />}
          <div style={{ flex: 1 }}>
            <span style={{ fontWeight: 800, display: 'block' }}>{message.type === 'success' ? 'Succès !' : 'Oups !'}</span>
            <span style={{ fontSize: '14px', fontWeight: 500 }}>{message.text}</span>
          </div>
          <button
            onClick={() => setMessage(null)}
            style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'inherit', padding: '4px' }}
          >
            ✕
          </button>
        </div>
      )}

      <div className={styles.grid}>
        {formations.map(f => (
          <div key={f.Id || f.Code} className={styles.card}>
            <div className={styles.cardHeader}>
               <span className={styles.domainBadge}>{f.Domaine || 'Général'}</span>
            </div>

            <h3 className={styles.cardTitle}>{f.Title}</h3>
            <p className={styles.cardDescription}>
              {f.Description || 'Découvrez ce module d\'expertise conçu pour les professionnels exigeants.'}
            </p>

            <div className={styles.cardMeta}>
              <div className={styles.metaItem}>
                 <DollarSign size={18} />
                 <span>{f.Prix ? `${f.Prix} DT` : '—'}</span>
              </div>
              <div className={styles.metaItem}>
                 <Clock size={18} />
                 <span>{f.DureeJours ? `${f.DureeJours} Jours` : '1 Jour'}</span>
              </div>
            </div>

            <button
              disabled={processingId === f.Id}
              onClick={() => void handleTakeCharge(f)}
              className={styles.takeChargeBtn}
            >
              {processingId === f.Id ? (
                <>
                  <Loader2 size={18} className={styles.spinner} />
                  Envoi...
                </>
              ) : (
                <>
                  Proposer mes services
                  <ChevronRight size={18} />
                </>
              )}
            </button>
          </div>
        ))}
        {formations.length === 0 && (
          <div style={{ padding: '80px', textAlign: 'center', color: '#A3AED0', background: 'white', borderRadius: '24px', border: '1px dashed #E2E8F0', gridColumn: '1 / -1' }}>
             <BookOpen size={48} style={{ opacity: 0.2, marginBottom: '16px' }} />
             <p style={{ fontWeight: 600 }}>Le catalogue est actuellement vide.</p>
          </div>
        )}
      </div>
    </div>
  );
}
