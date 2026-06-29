import * as React from 'react';
import { useState, useEffect } from 'react';
import { ApprobationService, type IApprobation } from '../../../../shared/services/ApprobationService';
import { EquipeService, type IEquipe } from '../../../../shared/services/EquipeService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import styles from './ApprobationsFluxTab.module.scss';
import { CheckCircle, XCircle, AlertCircle, ArrowLeft, Eye, MessageSquare, FileText } from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';

interface IApprobationsFluxTabProps {
  context?: any;
}

const ApprobationsFluxTab: React.FC<IApprobationsFluxTabProps> = ({ context }) => {
  const [approbations, setApprobations] = useState<IApprobation[]>([]);
  const [filteredApprobations, setFilteredApprobations] = useState<IApprobation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  const { popView, pushView } = usePortalFlow();
  
  // Filtres
  const [filterEtape, setFilterEtape] = useState<'all' | 'Manager' | 'RH' | 'Admin' | 'Employe'>('Manager');
  const [filterProjet, setFilterProjet] = useState<string>('all');
  const viewMode = 'inbox'; // Only inbox mode now (tracking moved to CreationFormationTab)
  const [selectedApprobation, setSelectedApprobation] = useState<IApprobation | null>(null);
  const [action, setAction] = useState<'approver' | 'rejeter' | null>(null);
  const [commentaire, setCommentaire] = useState('');
  const [budgetApprouve, setBudgetApprouve] = useState<number | undefined>();

  // Équipes
  const [equipes, setEquipes] = useState<IEquipe[]>([]);
  const [selectedEquipeId, setSelectedEquipeId] = useState<number | undefined>();

  // Budget de l'employé
  const [employeeBudget, setEmployeeBudget] = useState<{ alloue: number; restant: number } | null>(null);

  useEffect(() => {
    if (selectedApprobation && selectedApprobation.EmployeEmail) {
      void loadEmployeeBudget(selectedApprobation.EmployeEmail);
    } else {
      setEmployeeBudget(null);
    }
  }, [selectedApprobation]);

  const loadEmployeeBudget = async (email: string) => {
    try {
      const emp = await EmployeService.getEmployeByEmail(email);
      if (emp) {
        const alloue = emp.BudgetAnnuel || 0;
        const consomme = emp.BudgetConsomme || 0;
        setEmployeeBudget({
          alloue,
          restant: alloue - consomme
        });
      }
    } catch (e) {
      console.error('Error loading employee budget:', e);
    }
  };

  useEffect(() => {
    loadApprobations();
    loadEquipes();
  }, [viewMode]);

  const loadEquipes = async () => {
    try {
      const data = await EquipeService.getAllEquipes();
      setEquipes(data);
    } catch (e) {
      console.error('Error loading equipes:', e);
    }
  };

  const isAged = (dateString: string): boolean => {
    if (!dateString) return false;
    const date = new Date(dateString);
    const now = new Date();
    const diffHours = (now.getTime() - date.getTime()) / (1000 * 60 * 60);
    return diffHours >= 24;
  };

  useEffect(() => {
    applyFilters();
  }, [approbations, filterEtape, filterProjet]);

  const loadApprobations = async () => {
    try {
      setLoading(true);
      setError(null);
      
      let data: IApprobation[] = [];
      
      // Inbox is the only view mode now
      data = await ApprobationService.getConsolidatedInbox();
      
      setApprobations(data);
    } catch (err) {
      console.error('Error loading approbations:', err);
      setError('Erreur lors du chargement des approbations');
    } finally {
      setLoading(false);
    }
  };

  const applyFilters = () => {
    let filtered = [...approbations];

    if (filterEtape !== 'all') {
      filtered = filtered.filter(a => a.EtapeCourante === filterEtape);
    }

    if (filterProjet !== 'all') {
      filtered = filtered.filter(a => a.Projet === filterProjet);
    }

    setFilteredApprobations(filtered);
  };

  const handleApprove = async () => {
    if (!selectedApprobation) return;

    // Le commentaire n'est plus obligatoire pour approuver

    // ✅ US13: Vérification automatique du solde budgétaire avant approbation
    if (selectedApprobation.BudgetDemande && selectedApprobation.BudgetDemande > 0) {
      try {
        let deptName = '';
        if (selectedApprobation.EmployeEmail) {
          const emp = await EmployeService.getEmployeByEmail(selectedApprobation.EmployeEmail);
          deptName = emp?.Departement || '';
        }
        if (deptName) {
          const { BudgetService } = await import('../../../../shared/services/BudgetService');
          const budgetCheck = await BudgetService.canApproveBudget(deptName, selectedApprobation.BudgetDemande);
          if (!budgetCheck.canApprove) {
            setError(
              `⛔ Budget départemental insuffisant ! Solde restant : ${budgetCheck.remaining.toLocaleString()} DT. ` +
              `Montant demandé : ${selectedApprobation.BudgetDemande.toLocaleString()} DT. ` +
              `L'approbation est automatiquement bloquée.`
            );
            return;
          }
        }
      } catch (budgetErr) {
        console.warn('⚠️ Budget check warning (non-bloquant):', budgetErr);
      }
    }

    try {
      await ApprobationService.approuverConsolidé(selectedApprobation, 'Manager', commentaire, budgetApprouve);

      // Si une équipe est sélectionnée, on affecte l'employé
      if (selectedEquipeId && selectedApprobation.EmployeEmail) {
        await EquipeService.addMemberToEquipe(selectedEquipeId, selectedApprobation.EmployeEmail);
      }

      setSelectedApprobation(null);
      setAction(null);
      setCommentaire('');
      setBudgetApprouve(undefined);
      setSelectedEquipeId(undefined);
      await loadApprobations();
    } catch (err) {
      console.error('Error approving approbation:', err);
      setError('Erreur lors de l\'approbation');
    }
  };

  const handleReject = async () => {
    if (!selectedApprobation) return;

    if (!commentaire || commentaire.trim().length < 10) {
      setError('Un commentaire de 10 caractères minimum est obligatoire pour justifier le rejet.');
      return;
    }

    try {
      await ApprobationService.rejeterConsolidé(selectedApprobation, commentaire);

      setSelectedApprobation(null);
      setAction(null);
      setCommentaire('');
      await loadApprobations();
    } catch (err) {
      console.error('Error rejecting approbation:', err);
      setError('Erreur lors du rejet');
    }
  };

  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [isProcessingBulk, setIsProcessingBulk] = useState(false);

  const toggleSelectAll = () => {
    if (selectedIds.length === filteredApprobations.length) {
      setSelectedIds([]);
    } else {
      setSelectedIds(filteredApprobations.map(a => a.Id!).filter(id => !!id));
    }
  };

  const toggleSelect = (id: number) => {
    setSelectedIds(prev => 
      prev.includes(id) ? prev.filter(i => i !== id) : [...prev, id]
    );
  };

  const handleBulkApprove = async () => {
    if (selectedIds.length === 0) return;
    if (!window.confirm(`Approuver ces ${selectedIds.length} demandes ?`)) return;
    setIsProcessingBulk(true);
    try {
      for (const id of selectedIds) {
        await ApprobationService.approuverManager(id, "Approbation groupée");
      }
      setSelectedIds([]);
      await loadApprobations();
    } finally {
      setIsProcessingBulk(false);
    }
  };

  const projects = [...new Set(approbations.map(a => a.Projet).filter(Boolean))];

  if (loading) {
    return <div className={styles.loading}>Chargement des approbations...</div>;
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
         <h2 className={styles.title} style={{ margin: 0 }}>Gestion des Flux d'Approbation</h2>
      </div>

      <div className={styles.headerFlex} style={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', marginBottom: '25px' }}>
      </div>

      {/* Barre d'Actions Groupées */}
      {selectedIds.length > 0 && (
        <div className={styles.bulkBar} style={{ 
          background: '#1B2559', color: 'white', padding: '15px 25px', 
          borderRadius: '12px', marginBottom: '20px', display: 'flex', 
          justifyContent: 'space-between', alignItems: 'center' 
        }}>
          <span><strong>{selectedIds.length}</strong> demandes sélectionnées</span>
          <div style={{ display: 'flex', gap: '10px' }}>
            <button onClick={() => setSelectedIds([])} style={{ background: 'transparent', border: '1px solid white', color: 'white', padding: '8px 15px', borderRadius: '8px', cursor: 'pointer' }}>Annuler</button>
            <button 
              onClick={handleBulkApprove} 
              disabled={isProcessingBulk}
              style={{ background: '#05CD99', border: 'none', color: 'white', padding: '8px 20px', borderRadius: '8px', fontWeight: 700, cursor: 'pointer' }}
            >
              {isProcessingBulk ? 'Traitement...' : 'Approuver Tout'}
            </button>
          </div>
        </div>
      )}

      {/* Filtres */}
      <div className={styles.filters}>
        <div className={styles.filterGroup}>
          <select value={filterEtape} onChange={(e) => setFilterEtape(e.target.value as any)}>
            <option value="all">Toutes les étapes</option>
                <option value="Manager">À valider par moi (Manager)</option>
          </select>

          <select value={filterProjet} onChange={(e) => setFilterProjet(e.target.value)}>
            <option value="all">Tous les types</option>
            {projects.map(p => (
              <option key={p} value={p}>{p}</option>
            ))}
          </select>
        </div>
        
        <div style={{ display: 'flex', gap: '10px' }}>
          <button onClick={loadApprobations} className={styles.refreshBtn}>↻ Actualiser</button>
        </div>
      </div>

      {error && <div className={styles.error}>{error}</div>}

      {/* Liste avec Checkboxes */}
      <div className={styles.approbationsList}>
        <div className={styles.listHeader} style={{ display: 'flex', alignItems: 'center', padding: '10px 15px', fontWeight: 700, opacity: 0.6, fontSize: '12px' }}>
          <input 
            type="checkbox" 
            checked={selectedIds.length === filteredApprobations.length && filteredApprobations.length > 0} 
            onChange={toggleSelectAll}
            style={{ marginRight: '15px' }}
          />
          <span style={{ flex: 1 }}>FORMATION / EMPLOYÉ</span>
          <span style={{ width: '120px' }}>ÉTAPE</span>
          <span style={{ width: '100px' }}>BUDGET</span>
        </div>
        
        {filteredApprobations.length === 0 ? (
          <p className={styles.empty}>Aucune approbation trouvée</p>
        ) : (
          filteredApprobations.map(app => (
            <div
              key={app.Id}
              className={`${styles.approbationCard} ${selectedApprobation?.Id === app.Id ? styles.selected : ''}`}
            >
              <input 
                type="checkbox" 
                checked={selectedIds.includes(app.Id!)} 
                onChange={() => toggleSelect(app.Id!)}
                style={{ width: '18px', height: '18px', marginRight: '15px', cursor: 'pointer' }}
              />
              <div style={{ flex: 1 }} onClick={() => setSelectedApprobation(app)}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <h4>{app.FormationTitre}</h4>
                   {app.SourceList === 'DemandesFormation' && (
                    <span style={{ fontSize: '10px', background: '#E6F3FF', color: '#3182CE', padding: '2px 8px', borderRadius: '4px', fontWeight: 700 }}>DIRECTE</span>
                  )}
                  {isAged(app.DateCreation) && app.EtapeCourante === 'Manager' && (
                    <span style={{ 
                      fontSize: '10px', 
                      background: '#FFF5F5', 
                      color: '#E53E3E', 
                      padding: '2px 8px', 
                      borderRadius: '4px', 
                      fontWeight: 700,
                      display: 'flex',
                      alignItems: 'center',
                      gap: '4px',
                      border: '1px solid #FEB2B2'
                    }}>
                      <AlertCircle size={10} /> URGENT {">"}24H
                    </span>
                  )}
                </div>
                <div className={styles.subInfo}>{app.EmployeNom} • {app.Domaine} {app.Projet ? `(${app.Projet})` : ''}</div>
              </div>
              <div style={{ width: '120px' }}>
                 <span className={`${styles.etape} ${(styles as any)[`etape-${app.EtapeCourante}`]}`}>
                  {app.EtapeCourante}
                </span>
              </div>
              <div style={{ width: '100px', fontWeight: 700 }}>{app.BudgetDemande}€</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                {app.Justification && (
                  <div 
                    title="Justification"
                    style={{ 
                      background: '#F4F7FE', 
                      color: '#718096', 
                      padding: '8px', 
                      borderRadius: '8px',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center'
                    }}
                  >
                    <MessageSquare size={16} />
                  </div>
                )}
                <div 
                  onClick={(e) => { e.stopPropagation(); setSelectedApprobation(app); }}
                  style={{ 
                    background: '#F4F7FE', 
                    color: '#4318FF', 
                    padding: '8px', 
                    borderRadius: '8px', 
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}
                  title="Consulter Détails"
                >
                  <Eye size={16} />
                </div>
                <button 
                  onClick={(e) => { e.stopPropagation(); setSelectedApprobation(app); }}
                  style={{ 
                    background: 'none', 
                    border: 'none', 
                    color: '#4318FF', 
                    fontWeight: 700, 
                    cursor: 'pointer', 
                    fontSize: '13px',
                    padding: '0'
                  }}
                >
                  Voir &gt;
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Modal de détails et actions */}
      {selectedApprobation && (
        <div className={styles.modal}>
          <div className={styles.modalContent}>
            <button className={styles.closeButton} onClick={() => setSelectedApprobation(null)}>✕</button>

            <h3>{selectedApprobation.FormationTitre}</h3>

            <div className={styles.approbationDetails}>
              <div className={styles.detailsGrid}>
                <div>
                  <label>Employé</label>
                  <span>{selectedApprobation.EmployeNom}</span>
                </div>
                <div>
                  <label>Email</label>
                  <span>{selectedApprobation.EmployeEmail}</span>
                </div>
                <div>
                  <label>Domaine</label>
                  <span>{selectedApprobation.Domaine}</span>
                </div>
                <div>
                  <label>Budget Demandé</label>
                  <span>{selectedApprobation.BudgetDemande}€</span>
                </div>
                <div>
                  <label>Priorité</label>
                  <span>{selectedApprobation.Priorite}</span>
                </div>
                {selectedApprobation.Projet && (
                  <div>
                    <label>Projet</label>
                    <span>{selectedApprobation.Projet}</span>
                  </div>
                )}
              </div>

              {employeeBudget && (
                <div style={{
                  background: '#F8FAFF',
                  border: '1px solid #E0E5F2',
                  borderRadius: '12px',
                  padding: '12px 16px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  marginBottom: '16px',
                  marginTop: '16px'
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <AlertCircle size={20} color="#4318FF" />
                    <div style={{ display: 'flex', flexDirection: 'column' }}>
                      <span style={{ fontWeight: 800, color: '#1B2559', fontSize: '14px' }}>Gestion des Talents</span>
                      <span style={{ fontSize: '12px', color: '#718096', fontWeight: 600 }}>
                        Budget Alloué: <strong style={{ color: '#1B2559' }}>{employeeBudget.alloue} DT</strong> | Budget Restant: <strong style={{ color: '#05CD99' }}>{employeeBudget.restant} DT</strong>
                      </span>
                    </div>
                  </div>
                  <button
                    onClick={() => {
                      setSelectedApprobation(null);
                      pushView('talent');
                    }}
                    style={{
                      background: 'white',
                      border: '1px solid #4318FF',
                      color: '#4318FF',
                      padding: '6px 12px',
                      borderRadius: '8px',
                      fontWeight: 700,
                      fontSize: '12px',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '6px'
                    }}
                  >
                    <FileText size={14} /> Voir Profil / Compétences
                  </button>
                </div>
              )}

              {selectedApprobation.CommentaireManager && (
                <div className={styles.commentary}>
                  <label>Commentaire Manager</label>
                  <p>{selectedApprobation.CommentaireManager}</p>
                </div>
              )}

              {(selectedApprobation as any).Justification && (
                <div className={styles.commentary} style={{ background: '#F4F7FE', borderLeft: '4px solid #4318FF', borderRadius: '8px', padding: '12px 16px', marginTop: '12px' }}>
                  <label style={{ 
                    color: '#4318FF', 
                    fontWeight: 700, 
                    fontSize: '11px', 
                    textTransform: 'uppercase', 
                    letterSpacing: '0.5px',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '6px'
                  }}>
                    <FileText size={14} /> Justification Employé
                  </label>
                  <p style={{ color: '#2B3674', marginTop: '6px', fontSize: '14px' }}>{(selectedApprobation as any).Justification}</p>
                </div>
              )}

              {selectedApprobation.CommentaireRH && (
                <div className={styles.commentary}>
                  <label>Commentaire RH</label>
                  <p>{selectedApprobation.CommentaireRH}</p>
                </div>
              )}

              {selectedApprobation.CommentaireAdmin && (
                <div className={styles.commentary}>
                  <label>Commentaire Admin</label>
                  <p>{selectedApprobation.CommentaireAdmin}</p>
                </div>
              )}
            </div>

            {/* Actions */}
            {action === null ? (
              <div className={styles.actions}>
                <button
                  className={styles.approveButton}
                  onClick={() => setAction('approver')}
                >
                  <CheckCircle size={20} /> Approuver
                </button>
                <button
                  className={styles.rejectButton}
                  onClick={() => setAction('rejeter')}
                >
                  <XCircle size={20} /> Rejeter
                </button>
              </div>
            ) : (
              <div className={styles.actionForm}>
                <textarea
                  placeholder={action === 'rejeter' ? "Ajouter un motif de rejet (obligatoire, min. 10 caractères)" : "Ajouter un commentaire (optionnel)"}
                  value={commentaire}
                  onChange={(e) => {
                    setCommentaire(e.target.value);
                    if (action === 'rejeter' && e.target.value.trim().length >= 10) {
                      setError(null);
                    } else if (action === 'approver') {
                      setError(null);
                    }
                  }}
                  className={action === 'rejeter' && !commentaire && error ? styles.inputError : ''}
                  rows={3}
                  style={{ 
                    width: '100%', 
                    padding: '12px', 
                    borderRadius: '8px', 
                    border: action === 'rejeter' && !commentaire && error ? '2px solid #EE5D50' : '1px solid #E9EDF7',
                    marginBottom: '15px',
                    outline: 'none'
                  }}
                />

                {action === 'approver' && selectedApprobation.EtapeCourante === 'Manager' && (
                  <input
                    type="number"
                    placeholder="Budget approuvé (optionnel)"
                    value={budgetApprouve || ''}
                    onChange={(e) => setBudgetApprouve(e.target.value ? Number(e.target.value) : undefined)}
                    style={{ marginBottom: '15px', width: '100%', padding: '10px', borderRadius: '8px', border: '1px solid #E9EDF7' }}
                  />
                )}

                {action === 'approver' && selectedApprobation.EtapeCourante === 'Manager' && (
                  <div style={{ marginBottom: '20px' }}>
                    <label style={{ display: 'block', fontSize: '12px', color: '#718096', marginBottom: '8px', fontWeight: 600 }}>AFFECTER À UNE ÉQUIPE PROJET (OPTIONNEL)</label>
                    <select
                      value={selectedEquipeId || ''}
                      onChange={(e) => setSelectedEquipeId(e.target.value ? Number(e.target.value) : undefined)}
                      style={{ width: '100%', padding: '10px', borderRadius: '8px', border: '1px solid #E9EDF7', outline: 'none' }}
                    >
                      <option value="">-- Choisir une équipe --</option>
                      {equipes.map(eq => (
                        <option key={eq.Id} value={eq.Id}>{eq.Title}</option>
                      ))}
                    </select>
                  </div>
                )}

                <div className={styles.actionButtons}>
                  <button
                    className={action === 'approver' ? styles.approveButton : styles.rejectButton}
                    onClick={action === 'approver' ? handleApprove : handleReject}
                  >
                    Confirmer {action === 'approver' ? 'l\'approbation' : 'le rejet'}
                  </button>
                  <button
                    className={styles.cancelButton}
                    onClick={() => {
                      setAction(null);
                      setCommentaire('');
                      setBudgetApprouve(undefined);
                    }}
                  >
                    Annuler
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default ApprobationsFluxTab;
