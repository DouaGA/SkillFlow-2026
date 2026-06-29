import * as React from 'react';
import { useState, useEffect } from 'react';
import { ApprobationService, type IApprobation } from '../../../../shared/services/ApprobationService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import styles from './PropositionsTab.module.scss';
import { 
  Loader2, 
  Search, 
  Edit3, 
  Trash2, 
  X,
  CheckCircle,
  Clock,
  AlertTriangle,
  Calendar,
  Wallet,
  ArrowRight,
  GraduationCap,
  Briefcase,
  ArrowLeft
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';

interface IPropositionsTabProps {
  context: any;
}

export default function PropositionsTab({ context }: IPropositionsTabProps): JSX.Element {
  const [propositions, setPropositions] = useState<IApprobation[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedProp, setSelectedProp] = useState<IApprobation | null>(null);
  const [showEditModal, setShowEditModal] = useState(false);
  const [editData, setEditData] = useState<Partial<IApprobation>>({});
  const { popView } = usePortalFlow();

  useEffect(() => {
    loadPropositions();
  }, []);

  const loadPropositions = async () => {
    try {
      setLoading(true);
      const userEmail = context.pageContext.user.email;
      const currentUser = await EmployeService.getEmployeByEmail(userEmail);
      
      if (currentUser && currentUser.Id) {
        const data = await ApprobationService.getPropositionsByManager(currentUser.Id);
        setPropositions(data);
      }
    } catch (err) {
      console.error('Error loading propositions:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async (id: number) => {
    if (!window.confirm('Êtes-vous sûr de vouloir annuler cette proposition ?')) return;
    
    try {
      const success = await ApprobationService.annulerApprobation(id, "Annulation par le manager");
      if (success) {
        alert('Proposition annulée avec succès');
        await loadPropositions();
      }
    } catch (err) {
      console.error('Error cancelling:', err);
    }
  };

  const handleUpdate = async () => {
    if (!selectedProp || !selectedProp.Id) return;
    
    try {
      const success = await ApprobationService.updateApprobation(selectedProp.Id, editData);
      if (success) {
        alert('Proposition mise à jour');
        setShowEditModal(false);
        await loadPropositions();
      }
    } catch (err) {
      console.error('Error updating:', err);
    }
  };

  const getBudgetBadge = (prop: IApprobation) => {
    const budget = prop.BudgetDemande || 0;
    let status = 'normal';
    let label = 'Standard';
    let color = '#05CD99';
    let bgColor = '#E6FAF5';
    
    if (budget > 5000) {
      status = 'high';
      label = 'ÉLEVÉ';
      color = '#EE5D50';
      bgColor = '#FFF5F5';
    } else if (budget > 2000) {
      status = 'medium';
      label = 'MOYEN';
      color = '#F5A623';
      bgColor = '#FFF9E9';
    } else {
      status = 'low';
      label = 'ÉCONOME';
      color = '#05CD99';
      bgColor = '#E6FAF5';
    }
    
    return { status, label, color, bgColor, budget };
  };

  const getStatusBadge = (prop: IApprobation) => {
    let config = { label: 'Inconnu', className: styles.archivée, icon: <AlertTriangle size={14} /> };

    if (prop.Statut === 'Rejetee') {
      config = { label: 'Rejetée', className: styles.rejetée, icon: <AlertTriangle size={14} /> };
    } else if (prop.Statut === 'Approuvee') {
      config = { label: 'Validée', className: styles.validée, icon: <CheckCircle size={14} /> };
    } else {
      config = { label: 'En attente', className: styles.enAttente, icon: <Clock size={14} /> };
    }
    
    return (
      <span className={`${styles.statusBadge} ${config.className}`}>
        {config.icon} {config.label}
      </span>
    );
  };

  const getTypeLabel = (prop: IApprobation): { label: string; icon: JSX.Element; color: string; className: string } => {
    if (prop.Projet === 'Poste') {
      return { 
        label: 'Poste de Travail', 
        icon: <Briefcase size={14} />, 
        color: '#4318FF',
        className: 'typePoste'
      };
    } else if (prop.Projet === 'Module') {
      return { 
        label: 'Nouveau Module', 
        icon: <GraduationCap size={14} />, 
        color: '#05CD99',
        className: 'typeModule'
      };
    } else {
      return { 
        label: 'Inscription', 
        icon: <GraduationCap size={14} />, 
        color: '#9B59B6',
        className: 'typeInscription'
      };
    }
  };

  const getColleagueLabel = (prop: IApprobation): string => {
    if (prop.Projet === 'Poste') {
      return 'Recrutement / Ouverture';
    }
    return prop.EmployeNom;
  };

  const filtered = propositions.filter(p => 
    p.FormationTitre.toLowerCase().includes(searchTerm.toLowerCase()) ||
    p.EmployeNom.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) {
    return (
      <div className={styles.loading}>
        <Loader2 className={styles.spin} size={40} />
        <p>Chargement de vos propositions...</p>
      </div>
    );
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
        <div>
          <h2>Mes Propositions</h2>
          <p>Suivez et gérez les formations suggérées à votre équipe</p>
        </div>
        <div className={styles.searchWrapper}>
          <Search size={18} className={styles.searchIcon} />
          <input 
            type="text" 
            placeholder="Rechercher une formation ou un employé..." 
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
      </div>

      <div style={{ background: '#F8FAFE', padding: '16px', borderRadius: '16px', marginBottom: '24px', borderLeft: '4px solid #4318FF', display: 'flex', gap: '12px', alignItems: 'center' }}>
        <Briefcase size={24} color="#4318FF" />
        <div>
          <h4 style={{ margin: 0, fontSize: '14px', fontWeight: 800, color: '#1B2559' }}>Anticipation des Besoins (Postes & Modules)</h4>
          <p style={{ margin: 0, fontSize: '13px', color: '#707EAE', fontWeight: 600 }}>
            Proposez de nouveaux <strong>Postes de travail</strong> pour anticiper un recrutement ou des <strong>Modules</strong> pour enrichir le catalogue de formation.
          </p>
        </div>
      </div>

      <div className={styles.proposalsGrid}>
        {filtered.length === 0 ? (
          <div className={styles.empty}>
            <p>Aucune proposition trouvée dans vos archives.</p>
          </div>
        ) : (
          filtered.map(prop => {
            const typeInfo = getTypeLabel(prop);
            const typeClassName = typeInfo.className as keyof typeof styles;
            return (
            <div key={prop.Id} className={`${styles.proposalCard} ${styles[typeClassName]}`}>
              <div className={styles.cardHeader}>
                <div className={styles.titleGroup}>
                  <h4>{prop.Projet === 'Poste' ? prop.FormationTitre : prop.FormationTitre}</h4>
                  <span className={styles.collab}>{getColleagueLabel(prop)}</span>
                </div>
                <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                  {/* Type Badge */}
                  <span style={{ 
                    fontSize: '11px', 
                    background: `${typeInfo.color}15`, 
                    color: typeInfo.color, 
                    padding: '4px 8px', 
                    borderRadius: '6px', 
                    fontWeight: 600,
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                    whiteSpace: 'nowrap'
                  }}>
                    {typeInfo.icon}
                    {typeInfo.label}
                  </span>
                  {getStatusBadge(prop)}
                </div>
              </div>

              <div className={styles.cardBody}>
                <div className={styles.infoRow}>
                  <div className={styles.label}><Calendar size={12} style={{marginRight: 4}} /> Date</div>
                  <div className={styles.value}>{new Date(prop.DateCreation).toLocaleDateString()}</div>
                </div>
                <div className={styles.infoRow}>
                  <div className={styles.label}><Wallet size={12} style={{marginRight: 4}} /> Budget</div>
                  <div style={{
                    display: 'flex',
                    gap: '8px',
                    alignItems: 'center'
                  }}>
                    <span style={{
                      fontSize: '16px',
                      fontWeight: 800,
                      color: '#4318FF',
                      background: '#F4F7FE',
                      padding: '8px 12px',
                      borderRadius: '8px',
                      whiteSpace: 'nowrap'
                    }}>
                      {prop.BudgetDemande} DT
                    </span>
                    <span style={{
                      fontSize: '12px',
                      fontWeight: 700,
                      color: getBudgetBadge(prop).color,
                      background: getBudgetBadge(prop).bgColor,
                      padding: '6px 10px',
                      borderRadius: '6px',
                      whiteSpace: 'nowrap'
                    }}>
                      {getBudgetBadge(prop).label}
                    </span>
                  </div>
                </div>
              </div>

              <div className={styles.cardFooter}>
                <div style={{ display: 'flex', gap: '8px' }}>
                   {/* Badge Domaine si existant */}
                   {prop.Domaine && (
                     <span style={{ fontSize: '10px', background: '#F4F7FE', color: '#4318FF', padding: '4px 8px', borderRadius: '6px', fontWeight: 700 }}>
                       {prop.Domaine.toUpperCase()}
                     </span>
                   )}
                </div>
                <div className={styles.actions}>
                  <button 
                    title="Modifier"
                    onClick={() => {
                      setSelectedProp(prop);
                      setEditData({ 
                        FormationTitre: prop.FormationTitre, 
                        CommentaireManager: prop.CommentaireManager,
                        BudgetDemande: prop.BudgetDemande,
                        Priorite: prop.Priorite
                      });
                      setShowEditModal(true);
                    }}
                    disabled={prop.Statut !== 'EnAttente'}
                  >
                    <Edit3 size={16} />
                  </button>
                  <button 
                    title="Annuler" 
                    className={styles.cancelBtn}
                    onClick={() => handleCancel(prop.Id!)}
                    disabled={prop.Statut !== 'EnAttente'}
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            </div>
            );
          })
        )}
      </div>

      {showEditModal && (
        <div className={styles.modalOverlay}>
          <div className={styles.modal}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <h2>Modifier la proposition</h2>
                {selectedProp && (() => {
                  const typeInfo = getTypeLabel(selectedProp);
                  return (
                    <span style={{ 
                      fontSize: '12px', 
                      color: typeInfo.color, 
                      display: 'flex',
                      alignItems: 'center',
                      gap: '4px',
                      marginTop: '4px'
                    }}>
                      {typeInfo.icon}
                      {typeInfo.label}
                    </span>
                  );
                })()}
              </div>
              <button style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: '#A3AED0' }} onClick={() => setShowEditModal(false)}>
                <X size={24} />
              </button>
            </div>

            <div className={styles.inputGroup}>
              <label><Calendar size={14} color="#4318FF" /> {selectedProp?.Projet === 'Poste' ? 'Titre du Poste' : 'Titre de la formation'}</label>
              <input 
                type="text" 
                value={editData.FormationTitre}
                onChange={(e) => setEditData({...editData, FormationTitre: e.target.value})}
              />
            </div>

            <div className={styles.inputGroup}>
              <label><ArrowRight size={14} color="#4318FF" /> Description / Justification</label>
              <textarea 
                value={editData.CommentaireManager || ''}
                onChange={(e) => setEditData({...editData, CommentaireManager: e.target.value})}
                rows={3}
              />
            </div>

            {selectedProp?.Projet !== 'Poste' && (
              <div className={styles.inputGroup}>
                <label><Wallet size={14} color="#4318FF" /> Budget Estimé (DT)</label>
                <input 
                  type="number" 
                  value={editData.BudgetDemande}
                  onChange={(e) => setEditData({...editData, BudgetDemande: Number(e.target.value)})}
                />
              </div>
            )}

            {selectedProp?.Projet !== 'Poste' && (
              <div className={styles.inputGroup}>
                <label><ArrowRight size={14} color="#4318FF" /> Priorité</label>
                <select 
                  value={editData.Priorite || 'Normale'}
                  onChange={(e) => setEditData({...editData, Priorite: e.target.value as any})}
                  style={{ padding: '8px 12px', borderRadius: '6px', border: '1px solid #DBE5EC' }}
                >
                  <option value="Basse">Basse</option>
                  <option value="Normale">Normale</option>
                  <option value="Haute">Haute</option>
                  <option value="Critique">Critique</option>
                </select>
              </div>
            )}

            <div className={styles.modalActions}>
              <button className={styles.btnCancel} onClick={() => setShowEditModal(false)}>Annuler</button>
              <button className={styles.btnSubmit} onClick={handleUpdate}>Sauvegarder</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
