import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { DemandesFormationEquipeService, type IDemandeFormationEquipe } from '../../../../shared/services/index';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import styles from './HistoriqueDemandes.module.scss';
import { Loader2, AlertCircle, CheckCircle, XCircle, Clock } from 'lucide-react';

export default function HistoriqueDemandes(): JSX.Element {
  const [demandes, setDemandes] = useState<IDemandeFormationEquipe[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [filterStatut, setFilterStatut] = useState<'all' | 'en attente' | 'accept' | 'rejet'>('all');
  const [filterWeek, setFilterWeek] = useState<string>('all'); // 'all', 'thisWeek', 'lastWeek', 'thisMonth'
  const [filterEmploye, setFilterEmploye] = useState<string>(''); // Filter by manager or employee
  const [selectedDemande, setSelectedDemande] = useState<IDemandeFormationEquipe | null>(null);
  const [showDetailsModal, setShowDetailsModal] = useState(false);

  const { initialized } = useContext(SharePointContext);

  useEffect(() => {
    let isMounted = true;
    const loadData = async () => {
      if (!initialized) return;

      try {
        setLoading(true);
        // Charger toutes les demandes
        const allDemandes = await DemandesFormationEquipeService.getAllDemandes();
        if (isMounted) setDemandes(allDemandes || []);
      } catch (err) {
        console.error('❌ Error loading demandes:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    void loadData();
    return () => { isMounted = false; };
  }, [initialized]);

  const getWeekDates = (date: Date): { start: Date; end: Date } => {
    const d = new Date(date);
    const day = d.getDay();
    const diff = d.getDate() - day + (day === 0 ? -6 : 1);
    const start = new Date(d.setDate(diff));
    const end = new Date(start);
    end.setDate(end.getDate() + 6);
    return { start, end };
  };

  const isInWeek = (date: Date, weekStart: Date, weekEnd: Date): boolean => {
    const d = new Date(date);
    return d >= weekStart && d <= weekEnd;
  };

  const isThisWeek = (date: Date): boolean => {
    const today = new Date();
    const { start, end } = getWeekDates(today);
    return isInWeek(date, start, end);
  };

  const isLastWeek = (date: Date): boolean => {
    const today = new Date();
    const lastWeekStart = new Date(today);
    lastWeekStart.setDate(lastWeekStart.getDate() - 7);
    const { start, end } = getWeekDates(lastWeekStart);
    return isInWeek(date, start, end);
  };

  const isThisMonth = (date: Date): boolean => {
    const today = new Date();
    const d = new Date(date);
    return d.getMonth() === today.getMonth() && d.getFullYear() === today.getFullYear();
  };

  const filteredDemandes = demandes.filter(d => {
    // Filter by statut
    if (filterStatut !== 'all' && d.Statut !== filterStatut) return false;

    // Filter by week
    const demandeDate = new Date(d.DateDemande || new Date());
    if (filterWeek === 'thisWeek' && !isThisWeek(demandeDate)) return false;
    if (filterWeek === 'lastWeek' && !isLastWeek(demandeDate)) return false;
    if (filterWeek === 'thisMonth' && !isThisMonth(demandeDate)) return false;

    // Filter by employee/manager
    if (filterEmploye) {
      const searchLower = filterEmploye.toLowerCase();
      if (!d.ProjetNom?.toLowerCase().includes(searchLower) &&
          !d.Title?.toLowerCase().includes(searchLower)) {
        return false;
      }
    }

    return true;
  });

  const getStatutIcon = (statut: string | undefined) => {
    switch (statut) {
      case 'en attente':
        return <Clock size={16} style={{ color: '#f59e0b' }} />;
      case 'accept':
        return <CheckCircle size={16} style={{ color: '#10b981' }} />;
      case 'rejet':
        return <XCircle size={16} style={{ color: '#ef4444' }} />;
      default:
        return null;
    }
  };

  const getStatutLabel = (statut: string | undefined) => {
    switch (statut) {
      case 'en attente':
        return '⏳ En Attente';
      case 'accept':
        return '✅ Acceptée';
      case 'rejet':
        return '❌ Rejetée';
      default:
        return 'Inconnu';
    }
  };

  if (!initialized || (loading && demandes.length === 0)) {
    return (
      <div className={styles.wrapper}>
        <div className={styles.loadingState}>
          <Loader2 className={styles.spin} size={40} style={{ marginBottom: '16px', color: '#4318FF' }} />
          <p>Chargement de l'historique...</p>
        </div>
      </div>
    );
  }

  return (
    <div className={styles.wrapper}>
      <div className={styles.header}>
        <h2 className={styles.title}>📋 Historique des Demandes de Formation</h2>
        <p className={styles.subtitle}>Suivi de toutes les demandes de formation d'équipe</p>
      </div>

      <div className={styles.filtersSection}>
        <div className={styles.filterGroup}>
          <label className={styles.filterLabel}>Statut:</label>
          <div className={styles.filterOptions}>
            <button
              className={`${styles.filterBtn} ${filterStatut === 'all' ? styles.active : ''}`}
              onClick={() => setFilterStatut('all')}
            >
              Toutes
            </button>
            <button
              className={`${styles.filterBtn} ${filterStatut === 'en attente' ? styles.active : ''}`}
              onClick={() => setFilterStatut('en attente')}
            >
              ⏳ En Attente
            </button>
            <button
              className={`${styles.filterBtn} ${filterStatut === 'accept' ? styles.active : ''}`}
              onClick={() => setFilterStatut('accept')}
            >
              ✅ Acceptées
            </button>
            <button
              className={`${styles.filterBtn} ${filterStatut === 'rejet' ? styles.active : ''}`}
              onClick={() => setFilterStatut('rejet')}
            >
              ❌ Rejetées
            </button>
          </div>
        </div>

        <div className={styles.filterGroup}>
          <label className={styles.filterLabel}>Période:</label>
          <div className={styles.filterOptions}>
            <button
              className={`${styles.filterBtn} ${filterWeek === 'all' ? styles.active : ''}`}
              onClick={() => setFilterWeek('all')}
            >
              Toutes
            </button>
            <button
              className={`${styles.filterBtn} ${filterWeek === 'thisWeek' ? styles.active : ''}`}
              onClick={() => setFilterWeek('thisWeek')}
            >
              Cette semaine
            </button>
            <button
              className={`${styles.filterBtn} ${filterWeek === 'lastWeek' ? styles.active : ''}`}
              onClick={() => setFilterWeek('lastWeek')}
            >
              Semaine dernière
            </button>
            <button
              className={`${styles.filterBtn} ${filterWeek === 'thisMonth' ? styles.active : ''}`}
              onClick={() => setFilterWeek('thisMonth')}
            >
              Ce mois
            </button>
          </div>
        </div>

        <div className={styles.filterGroup}>
          <label className={styles.filterLabel}>Recherche:</label>
          <input
            type="text"
            placeholder="Projet, compétences..."
            value={filterEmploye}
            onChange={(e) => setFilterEmploye(e.target.value)}
            className={styles.searchInput}
          />
        </div>
      </div>

      <div className={styles.content}>
        {filteredDemandes.length === 0 ? (
          <div className={styles.emptyState}>
            <AlertCircle size={48} />
            <p>Aucune demande trouvée</p>
          </div>
        ) : (
          <div className={styles.demandesGrid}>
            {filteredDemandes.map(demande => (
              <div key={demande.Id} className={styles.demandeCard}>
                <div className={styles.cardHeader}>
                  <div className={styles.titleSection}>
                    <h3 className={styles.demandeTitle}>{demande.Title}</h3>
                    <p className={styles.projetNom}>{demande.ProjetNom}</p>
                  </div>
                  <div
                    className={styles.statusBadge}
                    style={{
                      backgroundColor: demande.Statut === 'en attente' ? '#fef3c7' :
                                      demande.Statut === 'accept' ? '#d1fae5' : '#fee2e2',
                      color: demande.Statut === 'en attente' ? '#92400e' :
                             demande.Statut === 'accept' ? '#065f46' : '#7f1d1d'
                    }}
                  >
                    {getStatutIcon(demande.Statut)} {getStatutLabel(demande.Statut)}
                  </div>
                </div>

                <div className={styles.cardContent}>
                  <div className={styles.infoRow}>
                    <span className={styles.label}>Compétences:</span>
                    <span className={styles.value}>{demande.CompetencesRequises || '-'}</span>
                  </div>
                  <div className={styles.infoRow}>
                    <span className={styles.label}>Formateurs:</span>
                    <span className={styles.value}>{demande.NombreFormateurs || 0}</span>
                  </div>
                  <div className={styles.infoRow}>
                    <span className={styles.label}>Durée:</span>
                    <span className={styles.value}>{demande.DureeEstimee || '-'} jours</span>
                  </div>
                  <div className={styles.infoRow}>
                    <span className={styles.label}>Budget:</span>
                    <span className={styles.value}>{demande.BudgetEstime || 0}€</span>
                  </div>
                  <div className={styles.infoRow}>
                    <span className={styles.label}>Priorité:</span>
                    <span className={styles.value}>
                      {demande.Priorite || 'Normale'}
                    </span>
                  </div>
                  <div className={styles.infoRow}>
                    <span className={styles.label}>Date:</span>
                    <span className={styles.value}>
                      {new Date(demande.DateDemande || '').toLocaleDateString('fr-FR')}
                    </span>
                  </div>
                </div>

                <button
                  className={styles.detailsBtn}
                  onClick={() => {
                    setSelectedDemande(demande);
                    setShowDetailsModal(true);
                  }}
                >
                  Voir détails
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {showDetailsModal && selectedDemande && (
        <div className={styles.modalOverlay} onClick={() => setShowDetailsModal(false)}>
          <div className={styles.modal} onClick={e => e.stopPropagation()}>
            <div className={styles.modalHeader}>
              <h2>{selectedDemande.Title}</h2>
              <button className={styles.closeBtn} onClick={() => setShowDetailsModal(false)}>✕</button>
            </div>

            <div className={styles.modalContent}>
              <div className={styles.detailsGrid}>
                <div>
                  <strong>Projet:</strong>
                  <p>{selectedDemande.ProjetNom}</p>
                </div>
                <div>
                  <strong>Statut:</strong>
                  <p>{getStatutLabel(selectedDemande.Statut)}</p>
                </div>
                <div>
                  <strong>Priorité:</strong>
                  <p>{selectedDemande.Priorite || 'Normale'}</p>
                </div>
                <div>
                  <strong>Formateurs:</strong>
                  <p>{selectedDemande.NombreFormateurs}</p>
                </div>
                <div>
                  <strong>Durée:</strong>
                  <p>{selectedDemande.DureeEstimee || '-'} jours</p>
                </div>
                <div>
                  <strong>Budget:</strong>
                  <p>{selectedDemande.BudgetEstime || 0}€</p>
                </div>
              </div>

              {selectedDemande.CompetencesRequises && (
                <div className={styles.section}>
                  <strong>Compétences Requises:</strong>
                  <p>{selectedDemande.CompetencesRequises}</p>
                </div>
              )}

              {selectedDemande.Justification && (
                <div className={styles.section}>
                  <strong>Justification:</strong>
                  <p>{selectedDemande.Justification}</p>
                </div>
              )}

              {selectedDemande.RaisonRejet && (
                <div className={styles.section} style={{ backgroundColor: '#fee2e2', padding: '12px', borderRadius: '4px' }}>
                  <strong>Raison du rejet:</strong>
                  <p>{selectedDemande.RaisonRejet}</p>
                </div>
              )}

              {selectedDemande.DateTraitement && (
                <div className={styles.section}>
                  <strong>Date de traitement:</strong>
                  <p>{new Date(selectedDemande.DateTraitement).toLocaleDateString('fr-FR')}</p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
