import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { IValidationsTabProps } from './IValidationsTabProps';
import { DemandeService, IDemande } from '../../../../shared/services/DemandeService';
import { BudgetManagementService, DecisionRisque } from '../../../../shared/services/BudgetManagementService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { MessageSquare, Search, CheckCircle, Clock, User, ArrowLeft, Eye } from 'lucide-react';
import styles from './ValidationsTab.module.scss';
import DemandeDetails from './DemandeDetails';
import DecisionModal from './DecisionModal';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';


class ErrorBoundary extends React.Component<{children: any}, {hasError: boolean}> {
  constructor(props: any) { super(props); this.state = { hasError: false }; }
  static getDerivedStateFromError(error: any) { return { hasError: true }; }
  componentDidCatch(error: any, errorInfo: any) { console.error('ValidationsTab Render Error:', error, errorInfo); }
  render() { if (this.state.hasError) return <div style={{padding: 20}}>Erreur d'affichage des validations.</div>; return this.props.children; }
}

export default function ValidationsTabWrapper(props: IValidationsTabProps): JSX.Element {
  return (
    <ErrorBoundary>
      <ValidationsTab {...props} />
    </ErrorBoundary>
  );
}

function StatusBadge({ status }: { status: string }) {
  let color = '#718096';
  let label = status;
  let dotColor = '#CBD5E0';

  switch (status) {
    case 'Acceptee':
    case 'Approuvee_RH':
    case 'Validée RH':
      color = '#05CD99'; label = 'Validée RH ✓'; dotColor = '#05CD99'; break;
    case 'Approuvee_Manager':
    case 'En attente RH':
      color = '#E6640D'; label = 'Attente RH'; dotColor = '#E6640D'; break;
    case 'Soumise':
    case 'En attente Manager':
      color = '#F5A623'; label = 'Attente Manager'; dotColor = '#F5A623'; break;
    case 'Rejetee':
    case 'Refusée':
      color = '#EE5D50'; label = 'Refusée'; dotColor = '#EE5D50'; break;
  }

  return (
    <span className={styles.badge} style={{ color, backgroundColor: `${color}10` }}>
      <span className={styles.dot} style={{ backgroundColor: dotColor }} />
      {label}
    </span>
  );
}

function ValidationsTab({ context }: IValidationsTabProps): JSX.Element {
  const [demandes, setDemandes] = useState<IDemande[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedDemande, setSelectedDemande] = useState<IDemande | null>(null);
  const [decisionModalDemande, setDecisionModalDemande] = useState<IDemande | null>(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [view, setView] = useState<'pending' | 'validated'>('pending');
  const [workflowMode] = useState<'REGISTRATION' | 'CATALOGUE'>('REGISTRATION');
  const { popView, pushView } = usePortalFlow();
  const [risks, setRisks] = useState<Record<number, DecisionRisque>>({});
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [isProcessingBulk, setIsProcessingBulk] = useState(false);
  const itemsPerPage = 7;
  

  const { initialized, userProfile } = useContext(SharePointContext);

  const loadData = async (): Promise<void> => {
    try {
      setLoading(true);
      const { ApprobationService } = await import('../../../../shared/services/ApprobationService');

      let allRequests: IDemande[] = [];
      
      if (view === 'pending') {
        // 1. Fetch standard training requests (RH step)
        const standardDemandes = await DemandeService.getDemandesPendingRH();
        
        // 2. Fetch special items currently at RH step (if any)
        // Usually, Module/Poste go to Admin, but we can check RH too if defined.
        const rhApprobations = await ApprobationService.getAttentesRH();
        
        // Map Approbations to Demande format — marquer la source pour le dispatch correct
        const mappedSpecial: IDemande[] = rhApprobations.map(a => ({
          Id: a.DemandeFormationId || a.Id, // Utiliser DemandeFormationId comme ID principal
          Title: a.Title,
          FormationTitre: a.FormationTitre,
          EmployeNom: a.EmployeNom,
          EmployeEmail: a.EmployeEmail,
          ManagerId: a.ManagerId,
          ManagerNom: a.ManagerNom,
          DateSoumission: a.DateCreation,
          Status: 'Approuvee_Manager', 
          BudgetDemande: a.BudgetDemande,
          Justification: a.CommentaireManager,
          Priorite: a.Priorite,
          Projet: a.Projet,
          Departement: a.Domaine,
          // Marqueurs internes pour dispatch correct
          _approbationId: a.Id,
          _isFromApprobations: true
        } as any));

        allRequests = [...standardDemandes, ...mappedSpecial];
      } else {
        // 1. Fetch standard training requests (Validated RH)
        const standardValidated = await DemandeService.getAllDemandes();
        const mappedStandard = standardValidated.filter(d => d.Status === 'Approuvee_RH' || d.Status === 'Acceptee');

        // 2. Fetch historical special items (Approvee or Rejetee by RH)
        // We use getAll() and filter for those that passed RH stage
        const rhHistory = await ApprobationService.getAll();
        const mappedSpecialHistory: IDemande[] = rhHistory
          .filter(a => a.Statut !== 'EnAttente' && a.Projet) // Only those finalized and having a project type
          .map(a => ({
            Id: a.DemandeFormationId || a.Id,
            Title: a.Title,
            FormationTitre: a.FormationTitre,
            EmployeNom: a.EmployeNom,
            EmployeEmail: a.EmployeEmail,
            ManagerId: a.ManagerId,
            ManagerNom: a.ManagerNom,
            DateSoumission: a.DateCreation,
            Status: a.Statut === 'Approuvee' ? 'Acceptee' : 'Rejetee', 
            BudgetDemande: a.BudgetDemande,
            Justification: a.CommentaireManager,
            Priorite: a.Priorite,
            Projet: a.Projet,
            Domaine: a.Domaine,
            CommentaireRH: a.CommentaireRH,
            _approbationId: a.Id,
            _isFromApprobations: true
          } as any));

        allRequests = [...mappedStandard, ...mappedSpecialHistory];
      }

      setDemandes(allRequests.sort((a,b) => 
        new Date(b.DateSoumission || 0).getTime() - new Date(a.DateSoumission || 0).getTime()
      ));
      
      setSelectedIds([]);

      // Calculer les risques
      const riskMap: Record<number, DecisionRisque> = {};
      for (const d of allRequests) {
        if (d.ManagerId) {
          const risk = await BudgetManagementService.calculateRiskLevel(d.ManagerId);
          riskMap[d.Id!] = risk;
        }
      }
      setRisks(riskMap);
      // 3. Auto-réparation des incohérences (Expert Logic)
      if (view === 'pending') {
        await ApprobationService.repairInconsistencies();
      }

    } catch (err: any) {
      console.error('❌ Erreur de chargement RH:', err.message || err);
      setDemandes([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (initialized) {
      void loadData();
    }
  }, [initialized, view]);

  const handleRefresh = (): void => {
    void loadData();
  };

  const filteredByWorkflow = (demandes || []).filter(d => {
    if (workflowMode === 'REGISTRATION') {
      return d.Projet !== 'Module' && d.Projet !== 'Poste';
    } else {
      return d.Projet === 'Module' || d.Projet === 'Poste';
    }
  });

  const filtered = filteredByWorkflow.filter(d => 
    (d?.FormationTitre || d?.Title || '').toLowerCase().includes(searchTerm.toLowerCase()) ||
    (d?.ManagerNom || '').toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleDecisionConfirm = async (id: number, decision: 'Approuver' | 'Refuser', comment: string): Promise<void> => {
    if (!userProfile?.Id) return;
    try {
      const { ApprobationService } = await import('../../../../shared/services/ApprobationService');
      const target = demandes.find(d => d.Id === id);
      const isApprobationSource = (target as any)?._isFromApprobations === true;
      const approbationId: number | undefined = (target as any)?._approbationId;
      const isSpecial = target?.Projet === 'Module' || target?.Projet === 'Poste';

      if (decision === 'Approuver') {
        if (isApprobationSource && approbationId) {
          // Item vient de la liste Approbations → utiliser l'ID Approbation
          await ApprobationService.approuverRH(approbationId, userProfile.Title || 'RH Admin', comment || 'Validé par RH');
        } else if (isSpecial) {
          // Proposition Module/Poste → flux Approbation standard
          await ApprobationService.approuverRH(id, userProfile.Title || 'RH Admin', comment || 'Validé par RH');
        } else {
          // DemandesFormation standard → route directe RH avec vérif budget
          const result = await DemandeService.approveDemandeRH(id, userProfile.Id, comment || 'Approuvé par RH');
          if (!result.success) {
            alert(`❌ Erreur: ${result.message}`);
            return;
          }
        }
      } else {
        // Rejet
        if (isApprobationSource && approbationId) {
          await ApprobationService.rejeterRH(approbationId, userProfile.Title || 'RH Admin', comment);
        } else if (isSpecial) {
          await ApprobationService.rejeterRH(id, userProfile.Title || 'RH Admin', comment);
        } else {
          await DemandeService.rejectDemandeRH(id, userProfile.Id, comment);
        }
      }
      
      alert(`✅ Demande ${decision === 'Approuver' ? 'approuvée' : 'refusée'} avec succès.`);
      // Recharger depuis le serveur pour garantir la cohérence
      await loadData();

    } catch (err) {
      console.error('❌ Error confirming decision:', err);
      alert('Une erreur est survenue lors de la validation.');
    }
  };

  const toggleSelectAll = () => {
    if (selectedIds.length === filtered.length) {
      setSelectedIds([]);
    } else {
      setSelectedIds(filtered.map(d => d.Id!).filter(id => !!id));
    }
  };

  const toggleSelect = (id: number) => {
    setSelectedIds(prev => 
      prev.includes(id) ? prev.filter(i => i !== id) : [...prev, id]
    );
  };

  const handleBulkApprove = async () => {
    if (!userProfile?.Id || selectedIds.length === 0) return;
    if (!window.confirm(`Êtes-vous sûr de vouloir approuver ces ${selectedIds.length} demandes ?`)) return;

    setIsProcessingBulk(true);
    let successCount = 0;
    try {
      const { ApprobationService } = await import('../../../../shared/services/ApprobationService');
      
      for (const id of selectedIds) {
        const target = demandes.find(d => d.Id === id);
        const isApprobationSource = (target as any)?._isFromApprobations === true;
        const approbationId = (target as any)?._approbationId;
        const isSpecial = target?.Projet === 'Module' || target?.Projet === 'Poste';

        if (isApprobationSource && approbationId) {
          await ApprobationService.approuverRH(approbationId, userProfile.Title || 'RH Admin', "Approbation groupée RH");
          successCount++;
        } else if (isSpecial) {
          await ApprobationService.approuverRH(id, userProfile.Title || 'RH Admin', "Approbation groupée RH");
          successCount++;
        } else {
          const result = await DemandeService.approveDemandeRH(id, userProfile.Id, "Approbation groupée RH");
          if (result.success) successCount++;
        }
      }
      alert(`✅ ${successCount} demandes traitées avec succès.`);
      void loadData();
    } catch (err) {
      console.error('❌ Error in bulk approval:', err);
      alert('Une erreur est survenue lors du traitement groupé.');
    } finally {
      setIsProcessingBulk(false);
    }
  };

  const handleBulkReject = async () => {
    if (!userProfile?.Id || selectedIds.length === 0) return;
    const reason = window.prompt("Motif du refus groupé (obligatoire) :");
    if (!reason) return;

    setIsProcessingBulk(true);
    let successCount = 0;
    try {
      const { ApprobationService } = await import('../../../../shared/services/ApprobationService');
      
      for (const id of selectedIds) {
        const target = demandes.find(d => d.Id === id);
        const isApprobationSource = (target as any)?._isFromApprobations === true;
        const approbationId = (target as any)?._approbationId;
        const isSpecial = target?.Projet === 'Module' || target?.Projet === 'Poste';

        if (isApprobationSource && approbationId) {
          await ApprobationService.rejeterRH(approbationId, userProfile.Title || 'RH Admin', reason);
          successCount++;
        } else if (isSpecial) {
          await ApprobationService.rejeterRH(id, userProfile.Title || 'RH Admin', reason);
          successCount++;
        } else {
          await DemandeService.rejectDemandeRH(id, userProfile.Id, reason);
          successCount++;
        }
      }
      alert(`✅ ${successCount} demandes refusées.`);
      void loadData();
    } catch (err) {
      console.error('❌ Error in bulk rejection:', err);
      alert('Une erreur est survenue lors du traitement groupé.');
    } finally {
      setIsProcessingBulk(false);
    }
  };

  if (loading) {
    return (
      <div className={styles.loadingState}>
        <div className={styles.spinner}></div>
        <p>Chargement des validations...</p>
      </div>
    );
  }

  return (
    <div className={styles.validations}>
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
         <h2 className={styles.pageTitle} style={{ margin: 0 }}>Gestion des Flux d'Approbation</h2>
      </div>
      {/* SÉLECTEUR DE WORKFLOW retiré selon demande (doublon avec catalogue) */}

      {/* Barre de sélection multiple (Choix multiple) */}
      {selectedIds.length > 0 && (
        <div className={styles.bulkActionBar} style={{ 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'space-between', 
          padding: '16px 24px', 
          background: '#1B2559', 
          borderRadius: '16px', 
          marginBottom: '20px',
          color: 'white',
          animation: 'slideDown 0.3s ease'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
            <span style={{ fontWeight: 700, fontSize: '15px' }}>{selectedIds.length} sélectionné(s)</span>
            <button 
              onClick={() => setSelectedIds([])}
              style={{ background: 'rgba(255,255,255,0.1)', border: 'none', color: 'white', padding: '6px 12px', borderRadius: '8px', cursor: 'pointer', fontSize: '13px' }}
            >
              Annuler
            </button>
          </div>
          <div style={{ display: 'flex', gap: '12px' }}>
            <button 
              onClick={handleBulkReject}
              disabled={isProcessingBulk}
              style={{ background: '#EE5D50', color: 'white', border: 'none', padding: '10px 20px', borderRadius: '12px', fontWeight: 700, cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px' }}
            >
              Refuser la sélection
            </button>
            <button 
              onClick={handleBulkApprove}
              disabled={isProcessingBulk}
              style={{ background: '#05CD99', color: 'white', border: 'none', padding: '10px 20px', borderRadius: '12px', fontWeight: 700, cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px' }}
            >
              {isProcessingBulk ? 'Traitement...' : 'Approuver la sélection'}
            </button>
          </div>
        </div>
      )}

      <div className={styles.tableCard}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '20px', marginBottom: '20px' }}>
          <div className={styles.searchContainer} style={{ marginBottom: 0 }}>
            <Search size={18} />
            <input 
              type="text" 
              placeholder="Rechercher une demande..." 
              value={searchTerm}
              onChange={(e) => { setSearchTerm(e.target.value); setCurrentPage(1); }}
            />
          </div>

          <div className={styles.filterTabs} style={{ display: 'flex', gap: '10px' }}>
            <button 
              className={`${styles.filterBtn} ${view === 'pending' ? styles.activeFilter : ''}`}
              onClick={() => setView('pending')}
              style={{ padding: '8px 16px', borderRadius: '8px', border: '1px solid #e2e8f0', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px', backgroundColor: view === 'pending' ? '#E6640D' : 'transparent', color: view === 'pending' ? 'white' : '#64748b' }}
            >
              <Clock size={16} /> En attente
            </button>
            <button 
              className={`${styles.filterBtn} ${view === 'validated' ? styles.activeFilter : ''}`}
              onClick={() => setView('validated')}
              style={{ padding: '8px 16px', borderRadius: '8px', border: '1px solid #e2e8f0', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px', backgroundColor: view === 'validated' ? '#05CD99' : 'transparent', color: view === 'validated' ? 'white' : '#64748b' }}
            >
              <CheckCircle size={16} /> Validées RH
            </button>
          </div>
          <button 
            onClick={handleRefresh}
            style={{
              padding: '10px 20px',
              borderRadius: '12px',
              background: '#E6640D',
              color: 'white',
              border: 'none',
              fontWeight: 700,
              fontSize: '14px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              transition: 'all 0.2s ease',
              boxShadow: '0 4px 10px rgba(230, 100, 13, 0.15)'
            }}
          >
            Actualiser les données
          </button>
        </div>

        <div className={styles.tableResponsive}>
          <table className={styles.modernTable}>
            <thead>
              <tr>
                <th style={{ width: '40px' }}>
                  <input 
                    type="checkbox" 
                    checked={selectedIds.length === filtered.length && filtered.length > 0} 
                    onChange={toggleSelectAll}
                    style={{ width: '18px', height: '18px', cursor: 'pointer' }}
                  />
                </th>
                <th style={{ width: '25%' }}>NAME</th>
                <th>TYPE</th>
                <th>DATE D'EN...</th>
                <th>SUJET/OBJET</th>
                <th>RISQUE (HISTO)</th>
                <th>DÉCISION</th>
                <th>STATUT</th>
                <th>DÉTAILS</th>
              </tr>
            </thead>
            <tbody>
              {filtered.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage).map(d => {
                const createdDate = d.DateSoumission ? new Date(d.DateSoumission).toLocaleDateString('fr-FR') : '---';
                const status = d.Status;
                
                return (
                   <tr key={d.Id}>
                    <td>
                      <input 
                        type="checkbox" 
                        checked={selectedIds.includes(d.Id!)} 
                        onChange={() => toggleSelect(d.Id!)}
                        style={{ width: '18px', height: '18px', cursor: 'pointer' }}
                      />
                    </td>
                    <td className={styles.userCell}>
                       <div className={styles.avatar}>
                         <User size={16} />
                       </div>
                       <span className={styles.userName}>{d.EmployeNom || d.Title}</span>
                    </td>
                    <td>
                      {(() => {
                         let label = 'Inscription';
                         let color = '#8B5CF6';
                         if (d.Projet === 'Module') { label = 'Propos. Module'; color = '#3B82F6'; }
                         if (d.Projet === 'Poste') { label = 'Ouverture Poste'; color = '#6B7280'; }
                         return (
                           <span style={{ 
                             fontSize: '10px', 
                             background: `${color}15`, 
                             color: color, 
                             padding: '4px 8px', 
                             borderRadius: '6px', 
                             fontWeight: 700,
                             textTransform: 'uppercase'
                           }}>
                             {label}
                           </span>
                         );
                      })()}
                    </td>
                    <td className={styles.mutedCell}>{createdDate}</td>
                    <td className={styles.mutedCell}><strong>{d.FormationTitre || d.Title || 'Non spécifié'}</strong></td>
                    <td>
                      <span className={styles.riskBadge} style={{ 
                        color: risks[d.Id!] === 'Élevé' ? '#EE5D50' : risks[d.Id!] === 'Moyen' ? '#F5A623' : '#05CD99',
                        fontWeight: 600,
                        fontSize: '12px'
                      }}>
                        {risks[d.Id!] || 'Calcul...'}
                      </span>
                    </td>
                    <td>
                      {status === 'Approuvee_Manager' ? (
                        <button className={styles.decisionLink} onClick={() => setDecisionModalDemande(d)}>
                          Définir une Décision
                        </button>
                      ) : (
                        <span className={status === 'Acceptee' || status === 'Approuvee_RH' ? styles.approvedText : styles.rejectedText}>
                          {(status === 'Acceptee' || status === 'Approuvee_RH') ? 'Approuvée ✓' : status === 'Rejetee' ? 'Refusée ✗' : 'Traité'}
                        </span>
                      )}
                    </td>
                    <td>
                      <StatusBadge status={status} />
                    </td>
                    <td className={styles.actions}>
                        <div style={{ display: 'flex', gap: '8px' }}>
                          <div 
                            className={styles.actionIcon} 
                            title="Consulter Détails" 
                            onClick={() => setSelectedDemande(d)}
                            style={{ background: '#F4F7FE', color: '#4318FF' }}
                          >
                            <Eye size={16} />
                          </div>
                          {d.CommentaireRH && (
                            <div className={styles.actionIcon} title="Commentaire RH" style={{ background: '#E8FFF3', color: '#05CD99' }}>
                              <MessageSquare size={16} />
                            </div>
                          )}
                        </div>
                    </td>
                  </tr>
                );
              })}
              {filtered.length === 0 && !loading && (
                <tr>
                  <td colSpan={7} style={{ textAlign: 'center', padding: '40px 20px', color: '#94a3b8', fontSize: '14px' }}>
                    Aucune demande trouvée.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {filtered.length > itemsPerPage && (
          <div className={styles.pagination}>
            {Array.from({ length: Math.ceil(filtered.length / itemsPerPage) }).map((_, i) => (
              <button 
                key={i} 
                className={`${styles.pageBtn} ${currentPage === i + 1 ? styles.activePage : ''}`}
                onClick={() => setCurrentPage(i + 1)}
              >
                {i + 1}
              </button>
            ))}
          </div>
        )}
      </div>

      {selectedDemande && (
        <DemandeDetails 
          demande={selectedDemande} 
          onClose={() => setSelectedDemande(null)} 
          onNavigateToBudget={() => pushView('budget')}
        />
      )}

      {decisionModalDemande && (
        <DecisionModal 
          demande={decisionModalDemande} 
          onClose={() => setDecisionModalDemande(null)}
          onConfirm={handleDecisionConfirm}
        />
      )}
    </div>
  );
}
