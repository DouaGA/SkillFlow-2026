import * as React from 'react';
import { useState, useEffect } from 'react';
import { ApprobationService, type IApprobation } from '../../../../shared/services/ApprobationService';
import { PnPService } from '../../../../shared/services/PnPService';
import styles from './NouvelleFormationTab.module.scss';
import { CheckCircle, AlertCircle, BookOpen, ArrowLeft } from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';

interface INouvelleFormationTabProps {
  webPartContext?: any;
}

export const NouvelleFormationTab: React.FC<INouvelleFormationTabProps> = ({ webPartContext }) => {
  const [nouvellsFormations, setNouvellesFormations] = useState<IApprobation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [acceptedFormations, setAcceptedFormations] = useState<Set<number>>(new Set());
  const { popView } = usePortalFlow();

  useEffect(() => {
    initializeData();
  }, []);

  const initializeData = async () => {
    try {
      setLoading(true);
      setError(null);

      // Récupérer l'utilisateur courant
      const user = await PnPService.getCurrentUser();
      setCurrentUser(user);

      // Récupérer les approbations approuvées pour cet employé (étape Employe)
      const allApprobations = await ApprobationService.getAll();
      const newFormations = allApprobations.filter(
        a => a.EtapeCourante === 'Employe' &&
             a.Statut === 'Approuvee' &&
             a.EmployeId === user.Id
      );

      setNouvellesFormations(newFormations);

      // État des formations acceptées (stocké localement pour cet exercice)
      // En prod, ce serait stocké dans une liste SharePoint
      const accepted = new Set<number>(
        JSON.parse(localStorage.getItem(`accepted_formations_${user.Id}`) || '[]')
      );
      setAcceptedFormations(accepted);
    } catch (err) {
      console.error('Error initializing nouvelle formation:', err);
      setError('Erreur lors du chargement');
    } finally {
      setLoading(false);
    }
  };

  const handleAcceptFormation = async (approbationId: number | undefined) => {
    if (!approbationId || !currentUser) return;

    try {
      const newAccepted = new Set(acceptedFormations);
      newAccepted.add(approbationId);
      setAcceptedFormations(newAccepted);

      // Persister le choix
      localStorage.setItem(
        `accepted_formations_${currentUser.Id}`,
        JSON.stringify(Array.from(newAccepted))
      );

      // Notification (en prod, ce serait un événement)
      console.log(`✅ Formation acceptée: ${approbationId}`);
    } catch (err) {
      console.error('Error accepting formation:', err);
      setError('Erreur lors de l\'acceptation');
    }
  };

  const handleRejectFormation = async (approbationId: number | undefined) => {
    if (!approbationId || !currentUser) return;

    try {
      // Créer une notification de rejet
      console.log(`❌ Formation rejetée: ${approbationId}`);

      // Optionnellement, vous pourriez créer un enregistrement dans SharePoint
    } catch (err) {
      console.error('Error rejecting formation:', err);
      setError('Erreur lors du rejet');
    }
  };

  if (loading) {
    return <div className={styles.loading}>Chargement des nouvelles formations...</div>;
  }

  return (
    <div className={styles.container}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '24px' }}>
         <button 
           onClick={popView}
           style={{ 
             display: 'flex', alignItems: 'center', gap: '8px', padding: '8px 16px', 
             background: 'white', border: '1px solid #E0E5F2', borderRadius: '8px', 
             color: '#1B2559', fontWeight: 600, cursor: 'pointer', boxShadow: '0 2px 4px rgba(0,0,0,0.02)' 
           }}
         >
           <ArrowLeft size={16} /> Retour
         </button>
      </div>
      <div className={styles.header}>
        <h2>
          <BookOpen size={28} />
          Nouvelles Formations Approuvées
        </h2>
        <p className={styles.subtitle}>
          {nouvellsFormations.length} formation{nouvellsFormations.length !== 1 ? 's' : ''} approuvée{nouvellsFormations.length !== 1 ? 's' : ''} en attente de votre acceptation
        </p>
      </div>

      {error && (
        <div className={styles.errorMessage}>
          <AlertCircle size={20} />
          {error}
        </div>
      )}

      {nouvellsFormations.length === 0 ? (
        <div className={styles.emptyState}>
          <BookOpen size={48} />
          <h3>Aucune nouvelle formation</h3>
          <p>Vous n'avez aucune formation approuvée en attente pour le moment.</p>
        </div>
      ) : (
        <div className={styles.formationGrid}>
          {nouvellsFormations.map((formation) => {
            const isAccepted = acceptedFormations.has(formation.Id || 0);

            return (
              <div
                key={formation.Id}
                className={`${styles.formationCard} ${isAccepted ? styles.accepted : ''}`}
              >
                <div className={styles.cardHeader}>
                  <h3>{formation.FormationTitre}</h3>
                  {isAccepted && (
                    <div className={styles.badge}>
                      <CheckCircle size={16} />
                      Acceptée
                    </div>
                  )}
                </div>

                <div className={styles.cardContent}>
                  <div className={styles.detail}>
                    <label>Domaine</label>
                    <span>{formation.Domaine}</span>
                  </div>

                  <div className={styles.detail}>
                    <label>Priorité</label>
                    <span className={`${styles.priorite} ${(styles as any)[`priorite-${formation.Priorite.toLowerCase()}`]}`}>
                      {formation.Priorite}
                    </span>
                  </div>

                  {formation.Projet && (
                    <div className={styles.detail}>
                      <label>Projet</label>
                      <span>{formation.Projet}</span>
                    </div>
                  )}

                  <div className={styles.detail}>
                    <label>Budget</label>
                    <span>{formation.BudgetApprouve || formation.BudgetDemande}€</span>
                  </div>

                  {formation.CommentaireAdmin && (
                    <div className={styles.commentary}>
                      <label>Commentaire de l'Admin</label>
                      <p>{formation.CommentaireAdmin}</p>
                    </div>
                  )}
                </div>

                {!isAccepted && (
                  <div className={styles.cardActions}>
                    <button
                      className={styles.acceptButton}
                      onClick={() => handleAcceptFormation(formation.Id)}
                    >
                      <CheckCircle size={18} />
                      Accepter
                    </button>
                    <button
                      className={styles.rejectButton}
                      onClick={() => handleRejectFormation(formation.Id)}
                    >
                      Refuser
                    </button>
                  </div>
                )}

                {isAccepted && (
                  <div className={styles.acceptedMessage}>
                    <CheckCircle size={20} />
                    <p>Formation acceptée. Vous recevrez les détails de la session prochainement.</p>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default NouvelleFormationTab;
