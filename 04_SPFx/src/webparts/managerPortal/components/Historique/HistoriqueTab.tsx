import * as React from 'react';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { ApprobationService } from '../../../../shared/services/ApprobationService';
import { 
  CheckCircle2, 
  XCircle, 
  Clock, 
  Search, 
  History, 
  ChevronDown, 
  Loader2,
  ArrowLeft,
  Pencil,
  Trash2,
  AlertCircle
} from 'lucide-react';
import { FormationService } from '../../../../shared/services/FormationService';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import styles from './HistoriqueTab.module.scss';

// Type pour affichage uniformisé
interface IDemandeDisplay {
  Id: number;
  FormationId: number;
  FormationTitre: string;
  EmployeNom: string;
  DateModification: string;
  Status: string;
  Projet?: string;
  CommentaireRH?: string;
  RawItem?: any;
}

export default function HistoriqueTab({ context }: { context: any }): JSX.Element {
  const [history, setHistory] = React.useState<IDemandeDisplay[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [searchTerm, setSearchTerm] = React.useState('');
  const [filterStatut, setFilterStatut] = React.useState<string>('Tous');
  const { popView, pushView } = usePortalFlow();

  const loadHistory = async () => {
    try {
      setLoading(true);
      const userEmail = context?.pageContext?.user?.email || context?.pageContext?.user?.loginName;
      let managerId = 0;
      if (userEmail) {
        const currentUser = await EmployeService.getEmployeByEmail(userEmail);
        managerId = currentUser?.Id || 0;
      }

      // UTILISATION DU SERVICE UNIFIÉ (Historique + Propositions + Sync Catalogue)
      const data = managerId > 0 ? await ApprobationService.getUnifiedHistory(managerId, userEmail) : [];
      
      // ✅ On ne garde QUE les propositions du manager lui-même
      // (modules, postes soumis au catalogue) — pas les demandes des employés
      const managerOwnItems = data.filter(d =>
        (d as any).SourceList !== 'DemandesFormation'
      );

      const displayData: IDemandeDisplay[] = managerOwnItems.map(d => ({
        Id: d.Id!,
        FormationId: d.FormationId,
        FormationTitre: d.FormationTitre || '',
        EmployeNom: d.EmployeNom || 'Manager (Proposition)',
        DateModification: d.DateModification || d.DateCreation || new Date().toISOString(),
        Status: d.Statut || 'EnAttente',
        Projet: d.Projet,
        CommentaireRH: d.CommentaireRH,
        RawItem: d
      }));
      
      setHistory(displayData);
    } catch (err) {
      console.error('Error loading history:', err);
    } finally {
      setLoading(false);
    }
  };

  React.useEffect(() => {
    void loadHistory();
  }, []);

  const filtered = history.filter(h => {
    const matchSearch =
      (h.FormationTitre || '').toLowerCase().includes(searchTerm.toLowerCase()) ||
      (h.EmployeNom || '').toLowerCase().includes(searchTerm.toLowerCase());
    
    if (filterStatut === 'Tous') return matchSearch;
    if (filterStatut === 'EnCours') return matchSearch && h.Status === 'Soumise';
    return matchSearch && h.Status === filterStatut;
  });

  const getStatusDisplay = (item: IDemandeDisplay) => {
    switch (item.Status) {
      case 'Approuvee':
        return <div className={`${styles.badge} ${styles.manager}`}><CheckCircle2 size={12} /> Approuvée</div>;
      case 'Rejetee':
        return <div className={`${styles.badge} ${styles.rejected}`}><XCircle size={12} /> Refusée</div>;
      case 'EnAttente':
        return <div className={`${styles.badge} ${styles.admin}`}><Clock size={12} /> En cours</div>;
      default:
        return <div className={styles.badge}>{item.Status}</div>;
    }
  };

  const handleDelete = async (item: IDemandeDisplay) => {
    if (!window.confirm(`Êtes-vous sûr de vouloir supprimer la proposition "${item.FormationTitre}" ?`)) return;
    
    try {
      setLoading(true);
      const sourceList = item.RawItem?.SourceList;
      
      // Helper: ignore 404 errors (item already deleted)
      const safeDelete = async (fn: () => Promise<any>) => {
        try { await fn(); } catch (e: any) {
          const msg = String(e?.message || e || '');
          if (msg.includes('404') || msg.includes('n\'existe pas')) {
            console.warn('Item already deleted, skipping:', e);
          } else {
            throw e;
          }
        }
      };

      if (sourceList === 'DemandesFormation') {
        const { DemandeService } = await import('../../../../shared/services/DemandeService');
        await safeDelete(() => DemandeService.deleteDemande(item.Id));
      } else if (sourceList === 'CatalogueFormations') {
        await safeDelete(() => FormationService.delete(item.Id));
      } else {
        // Proposition standard (Approbations list)
        if (item.FormationId) {
          if (item.Projet === 'Module') {
            await safeDelete(() => FormationService.delete(item.FormationId));
          } else if (item.Projet === 'Poste') {
            const { PosteService } = await import('../../../../shared/services/PosteService');
            await safeDelete(() => PosteService.deletePoste(item.FormationId));
          }
        }
        if (item.Id) {
          await safeDelete(() => ApprobationService.delete(item.Id));
        }
      }
      
      // Mise à jour locale immédiate puis reload
      setHistory(prev => prev.filter(h => !(h.Id === item.Id && h.RawItem?.SourceList === sourceList)));
      alert('🗑️ Proposition supprimée avec succès.');
      await loadHistory();
    } catch (err) {
      console.error('Error deleting:', err);
      alert('Erreur lors de la suppression.');
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (item: IDemandeDisplay) => {
    // Naviguer vers la création avec les données pré-remplies
    pushView('creation', { 
      editMode: true, 
      item: item.RawItem 
    });
  };

  const getStepLabel = (status: string) => {
    switch (status) {
      case 'EnAttente': return 'En cours de validation';
      case 'Approuvee': return 'Validée / Actif';
      case 'Rejetee': return 'Refusée';
      default: return 'Suivi';
    }
  };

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
      <header className={styles.header}>
        <div className={styles.titleArea}>
          <div className={styles.iconBox}><History size={24} /></div>
          <div>
            <h2>Suivi & Historique</h2>
            <p>Retrouvez l'état d'avancement de vos propositions soumises au RH</p>
          </div>
        </div>

        <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
          <div className={styles.searchBox}>
            <Search size={18} />
            <input
              type="text"
              placeholder="Rechercher..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
          <div style={{ position: 'relative' }}>
            <select
              value={filterStatut}
              onChange={e => setFilterStatut(e.target.value)}
              style={{
                padding: '10px 36px 10px 14px',
                borderRadius: '12px',
                border: '1px solid #E9EDF7',
                appearance: 'none',
                cursor: 'pointer',
                fontWeight: 700,
                fontSize: '13px',
                background: 'white',
                minWidth: '160px'
              }}
            >
              <option value="Tous">Tous les statuts</option>
              <option value="EnAttente">⏳ En cours</option>
              <option value="Approuvee">✅ Finalisées</option>
              <option value="Rejetee">❌ Refusées</option>
            </select>
            <ChevronDown size={14} style={{ position: 'absolute', right: '12px', top: '50%', transform: 'translateY(-50%)', pointerEvents: 'none', color: '#A3AED0' }} />
          </div>
        </div>
      </header>

      {loading ? (
        <div className={styles.loader}>
          <Loader2 className={styles.spin} size={40} />
          <h3 style={{ marginTop: '16px' }}>Mise à jour du suivi...</h3>
        </div>
      ) : filtered.length === 0 ? (
        <div className={styles.empty}>
          <History size={48} style={{ opacity: 0.1, marginBottom: '16px' }} />
          <h3>Aucune proposition</h3>
          <p>Vos propositions de formations et de modules soumises au RH apparaîtront ici.</p>
        </div>
      ) : (
        <div className={styles.tableContainer}>
          <div className={styles.tableRow} style={{ background: '#F4F7FE', borderBottom: 'none', borderRadius: '12px 12px 0 0' }}>
            <div style={{ color: '#A3AED0', fontSize: '11px', fontWeight: 700, textTransform: 'uppercase' }}>Date</div>
            <div style={{ color: '#A3AED0', fontSize: '11px', fontWeight: 700, textTransform: 'uppercase' }}>Type / Info</div>
            <div style={{ color: '#A3AED0', fontSize: '11px', fontWeight: 700, textTransform: 'uppercase' }}>Objet / formation</div>
            <div style={{ color: '#A3AED0', fontSize: '11px', fontWeight: 700, textTransform: 'uppercase' }}>Étape Actuelle</div>
            <div style={{ color: '#A3AED0', fontSize: '11px', fontWeight: 700, textTransform: 'uppercase' }}>Statut</div>
            <div style={{ textAlign: 'right', color: '#A3AED0', fontSize: '11px', fontWeight: 700, textTransform: 'uppercase' }}>Actions</div>
          </div>

          {filtered.map(item => (
            <div key={`${item.RawItem?.SourceList || 'unknown'}-${item.Id}`} className={styles.tableRow}>
              <div className={styles.dateCol}>
                {new Date(item.DateModification).toLocaleDateString('fr-FR')}
              </div>
              
              <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', paddingLeft: '10px' }}>
                {(() => {
                  let color = '#8B5CF6';
                  let label = 'FORMATION';
                  if (item.Projet === 'Module') { color = '#3B82F6'; label = 'MODULE'; }
                  if (item.Projet === 'Poste') { color = '#6B7280'; label = 'POSTE'; }
                  
                  return (
                    <span style={{ 
                      fontSize: '9px', 
                      background: `${color}15`, 
                      color: color, 
                      padding: '2px 6px', 
                      borderRadius: '4px', 
                      fontWeight: 800,
                      width: 'fit-content'
                    }}>
                      {label}
                    </span>
                  );
                })()}
                <div style={{ fontSize: '12px', fontWeight: 600 }}>{item.EmployeNom || 'Employé'}</div>
              </div>

              <div className={styles.formationCol}>
                <div className={styles.title}>{item.FormationTitre}</div>
              </div>

              <div className={styles.stepCol}>
                <span className={styles.label}>ÉTAPE</span>
                <span className={styles.value}>{getStepLabel(item.Status)}</span>
              </div>

              <div className={styles.statusCol}>
                {getStatusDisplay(item)}
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px' }}>
                <button 
                  onClick={() => handleEdit(item)}
                  title="Modifier"
                  style={{ background: '#F4F7FE', border: 'none', color: '#4318FF', padding: '8px', borderRadius: '8px', cursor: 'pointer' }}
                >
                  <Pencil size={14} />
                </button>
                <button 
                  onClick={() => handleDelete(item)}
                  title="Supprimer"
                  style={{ background: '#FFF5F5', border: 'none', color: '#EE5D50', padding: '8px', borderRadius: '8px', cursor: 'pointer' }}
                >
                  <Trash2 size={14} />
                </button>
              </div>

              {/* Affichage du retour RH si rejeté */}
              {item.Status === 'Rejetee' && item.CommentaireRH && (
                <div style={{ 
                  gridColumn: '1 / -1', 
                  marginTop: '10px', 
                  background: '#FFF5F5', 
                  borderLeft: '4px solid #EE5D50', 
                  padding: '12px 16px', 
                  borderRadius: '0 8px 8px 0',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '10px'
                }}>
                  <AlertCircle size={16} color="#EE5D50" />
                  <div>
                    <strong style={{ fontSize: '12px', color: '#2B3674' }}>Retour RH :</strong>
                    <p style={{ margin: '4px 0 0 0', fontSize: '13px', color: '#718096' }}>{item.CommentaireRH}</p>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
