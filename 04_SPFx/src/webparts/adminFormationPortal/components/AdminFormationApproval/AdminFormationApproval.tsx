import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import {
  ApprobationService,
  type IApprobation
} from '../../../../shared/services/index';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import styles from './AdminFormationApproval.module.scss';
import {
  CheckCircle,
  XCircle,
  Loader2,
  AlertCircle,
  Globe,
  DollarSign,
  Clock
} from 'lucide-react';

interface IAdminFormationApprovalProps {
  context: any;
}

export default function AdminFormationApproval({
  context
}: IAdminFormationApprovalProps): JSX.Element {
  // ═════════════════════════════════════════════════════════════════════════════
  // STATE MANAGEMENT
  // ═════════════════════════════════════════════════════════════════════════════

  const [pendingItems, setPendingItems] = useState<IApprobation[]>([]);
  const [historyItems, setHistoryItems] = useState<IApprobation[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [activeTab, setActiveTab] = useState<'pending' | 'history'>('pending');
  const [selectedItem, setSelectedItem] = useState<IApprobation | null>(null);
  const [showDetailsModal, setShowDetailsModal] = useState<boolean>(false);
  const [actionInProgress, setActionInProgress] = useState<number | null>(null);

  const { initialized } = useContext(SharePointContext);

  // ═════════════════════════════════════════════════════════════════════════════
  // LIFECYCLE
  // ═════════════════════════════════════════════════════════════════════════════

  useEffect(() => {
    let isMounted = true;
    const loadData = async () => {
      if (!initialized) return;

      try {
        setLoading(true);
        await loadFormations(isMounted);
      } catch (err) {
        console.error('❌ Error loading formations:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    void loadData();
    return () => { isMounted = false; };
  }, [initialized, context]);

  // ═════════════════════════════════════════════════════════════════════════════
  // DATA LOADING
  // ═════════════════════════════════════════════════════════════════════════════

  const loadFormations = async (isMounted: boolean) => {
    try {
      // ✅ Admin sees all: Get all items from Approbations list
      const items = await ApprobationService.getAll();
      
      if (isMounted) {
        // Pending = Admin needs to act
        setPendingItems(items.filter(i => i.EtapeCourante === 'Admin' && i.Statut === 'EnAttente'));
        // History = Items already acted upon at Admin step or finalized
        setHistoryItems(items.filter(i => i.Statut !== 'EnAttente' || (i.EtapeCourante === 'Employe')));
      }
    } catch (err) {
      console.error('❌ Error loading workflow items:', err);
    }
  };

  // ═════════════════════════════════════════════════════════════════════════════
  // ACTIONS
  // ═════════════════════════════════════════════════════════════════════════════

  const handleAccept = async (id: number | undefined) => {
    if (!id) return;
    const item = pendingItems.find(i => i.Id === id);
    if (!item) return;

    try {
      setActionInProgress(id);
      // ✅ Synchronized call: handles both list status and actual item activation
      await ApprobationService.approuverAdmin(id, 'Admin Manager', 'Approuvé via Portail Admin');
      
      alert(`✅ ${item.Projet === 'Poste' ? 'Poste' : 'Formation'} validé(e) avec succès !`);
      setShowDetailsModal(false);
      setSelectedItem(null);
      await loadFormations(true);
    } catch (err) {
      console.error('❌ Error in admin approval:', err);
      alert('❌ Erreur lors de la validation');
    } finally {
      setActionInProgress(null);
    }
  };

  const handleReject = async (id: number | undefined) => {
    if (!id) return;
    const item = pendingItems.find(i => i.Id === id);
    if (!item) return;

    if (!window.confirm(`⚠️ Êtes-vous sûr de vouloir rejeter ce(tte) ${item.Projet === 'Poste' ? 'poste' : 'formation'} ?`)) return;

    try {
      setActionInProgress(id);
      await ApprobationService.rejeterAdmin(id, 'Admin Manager', 'Rejeté via Portail Admin');
      alert('✅ Item rejeté et archivé');
      setShowDetailsModal(false);
      setSelectedItem(null);
      await loadFormations(true);
    } catch (err) {
      console.error('❌ Error in admin rejection:', err);
      alert('❌ Erreur lors du rejet');
    } finally {
      setActionInProgress(null);
    }
  };

  // ═════════════════════════════════════════════════════════════════════════════
  // RENDER HELPERS
  // ═════════════════════════════════════════════════════════════════════════════

  const FormationCard = ({ item, showActions = true }: { item: IApprobation; showActions?: boolean }) => (
    <div className={styles.card}>
      <div className={styles.cardHeader}>
        <div style={{ display: 'flex', flexDirection: 'column' }}>
          <span className={styles.codeBadge} style={{ alignSelf: 'flex-start', marginBottom: '4px', background: item.Projet === 'Poste' ? '#6B7280' : '#4318FF' }}>
            {item.Projet === 'Poste' ? 'POSTE' : 'MODULE'}
          </span>
          <h3 className={styles.cardTitle}>{item.FormationTitre}</h3>
        </div>
        <span className={styles.codeBadge}>{item.Priorite}</span>
      </div>

      <div className={styles.cardMeta}>
        <div className={styles.metaItem}>
          <Globe size={16} />
          <span>{item.Domaine}</span>
        </div>
        <div className={styles.metaItem}>
          <DollarSign size={16} />
          <span>Budget: {item.BudgetDemande.toLocaleString('fr-FR')} €</span>
        </div>
        <div className={styles.metaItem} style={{ color: '#718096' }}>
          <Clock size={16} />
          <span>Prop. par: {item.ManagerNom}</span>
        </div>
      </div>

      <p className={styles.description}>
        Demandeur: <strong>{item.EmployeNom}</strong><br/>
        {item.CommentaireManager}
      </p>

      {showActions && (
        <div className={styles.cardActions}>
          <button
            className={styles.detailsBtn}
            onClick={() => {
              setSelectedItem(item);
              setShowDetailsModal(true);
            }}
          >
            Voir Détails
          </button>
          <button
            className={styles.acceptBtn}
            onClick={() => handleAccept(item.Id)}
            disabled={actionInProgress === item.Id}
          >
            {actionInProgress === item.Id ? (
              <>
                <Loader2 size={16} className={styles.spin} />
                Traitement...
              </>
            ) : (
              <>
                <CheckCircle size={16} />
                Valider
              </>
            )}
          </button>
          <button
            className={styles.rejectBtn}
            onClick={() => handleReject(item.Id)}
            disabled={actionInProgress === item.Id}
          >
            {actionInProgress === item.Id ? (
              <>
                <Loader2 size={16} className={styles.spin} />
                Traitement...
              </>
            ) : (
              <>
                <XCircle size={16} />
                Refuser
              </>
            )}
          </button>
        </div>
      )}
    </div>
  );

  // ═════════════════════════════════════════════════════════════════════════════
  // JSX
  // ═════════════════════════════════════════════════════════════════════════════

  if (!initialized || (loading && pendingItems.length === 0)) {
    return (
      <div className={styles.wrapper}>
        <div className={styles.loadingState}>
          <Loader2 className={styles.spin} size={40} style={{ marginBottom: '16px', color: '#4318FF' }} />
          <p>Chargement du flux d'approbation Admin...</p>
        </div>
      </div>
    );
  }

  return (
    <div className={styles.wrapper}>
      {/* HEADER */}
      <div className={styles.header}>
        <h2 className={styles.title}>🔍 Approbation des Formations d'Équipe</h2>
        <p className={styles.subtitle}>Validez les formations proposées par les managers</p>
      </div>

      {/* TABS */}
      <div className={styles.tabsContainer}>
        <button
          className={`${styles.tab} ${activeTab === 'pending' ? styles.active : ''}`}
          onClick={() => setActiveTab('pending')}
        >
          <AlertCircle size={18} />
          <span>Demandes en Attente ({pendingItems.length})</span>
        </button>
        <button
          className={`${styles.tab} ${activeTab === 'history' ? styles.active : ''}`}
          onClick={() => setActiveTab('history')}
        >
          <CheckCircle size={18} />
          <span>Historique Global ({historyItems.length})</span>
        </button>
      </div>

      {/* CONTENT */}
      <div className={styles.content}>
        {activeTab === 'pending' && (
          <div className={styles.section}>
            {pendingItems.length === 0 ? (
              <div className={styles.emptyState}>
                <CheckCircle size={48} />
                <p>Aucune demande en attente pour le moment ✅</p>
              </div>
            ) : (
              <div className={styles.cardsGrid}>
                {pendingItems.map(item => (
                  <FormationCard key={item.Id} item={item} showActions={true} />
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === 'history' && (
          <div className={styles.section}>
            {historyItems.length === 0 ? (
              <div className={styles.emptyState}>
                <AlertCircle size={48} />
                <p>Aucun historique d'approbation trouvé</p>
              </div>
            ) : (
              <div className={styles.cardsGrid}>
                {historyItems.map(item => (
                  <FormationCard key={item.Id} item={item} showActions={false} />
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      {/* DETAILS MODAL */}
      {showDetailsModal && selectedItem && (
        <div className={styles.modalOverlay} onClick={() => setShowDetailsModal(false)}>
          <div className={styles.modal} onClick={e => e.stopPropagation()}>
            <div className={styles.modalHeader}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <span style={{ fontSize: '10px', background: '#4318FF', color: 'white', padding: '4px 8px', borderRadius: '4px', fontWeight: 700 }}>
                  {selectedItem.Projet?.toUpperCase() || 'WORKFLOW'}
                </span>
                <h2 style={{ margin: 0 }}>{selectedItem.FormationTitre}</h2>
              </div>
              <button
                className={styles.closeBtn}
                onClick={() => setShowDetailsModal(false)}
              >
                ✕
              </button>
            </div>

            <div className={styles.modalContent}>
              <div className={styles.detailsGrid}>
                <div>
                  <strong>Proposé par:</strong>
                  <p>{selectedItem.ManagerNom}</p>
                </div>
                <div>
                  <strong>Bénéficiaire:</strong>
                  <p>{selectedItem.EmployeNom}</p>
                </div>
                <div>
                  <strong>Domaine:</strong>
                  <p>{selectedItem.Domaine}</p>
                </div>
                <div>
                  <strong>Budget Demandé:</strong>
                  <p>{selectedItem.BudgetDemande.toLocaleString('fr-FR')} €</p>
                </div>
                <div>
                  <strong>Priorité:</strong>
                  <p>{selectedItem.Priorite}</p>
                </div>
                <div>
                  <strong>Étape Courante:</strong>
                  <p>{selectedItem.EtapeCourante}</p>
                </div>
              </div>

              {selectedItem.CommentaireManager && (
                <div className={styles.section}>
                  <strong>Justification du Manager:</strong>
                  <p>{selectedItem.CommentaireManager}</p>
                </div>
              )}

              {selectedItem.Statut === 'EnAttente' && selectedItem.EtapeCourante === 'Admin' && (
                <div className={styles.modalActions}>
                  <button
                    className={styles.acceptBtn}
                    onClick={() => handleAccept(selectedItem.Id)}
                    disabled={actionInProgress === selectedItem.Id}
                  >
                    <CheckCircle size={18} />
                    Valider la Proposition
                  </button>
                  <button
                    className={styles.rejectBtn}
                    onClick={() => handleReject(selectedItem.Id)}
                    disabled={actionInProgress === selectedItem.Id}
                  >
                    <XCircle size={18} />
                    Refuser la Proposition
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
