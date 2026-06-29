import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { BudgetService, IBudget } from '../../../../shared/services/BudgetService';
import { DemandeService, IDemande } from '../../../../shared/services/DemandeService';
import { EmployeService, IEmploye } from '../../../../shared/services/EmployeService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import {
  Wallet,
  CheckCircle,
  BarChart2,
  AlertTriangle,
  Eye,
  Plus,
  Pencil,
  Trash2,
  X,
  ArrowLeft,
  TrendingUp
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import styles from './BudgetRHTab.module.scss';

class ErrorBoundary extends React.Component<{ children: any }, { hasError: boolean }> {
  constructor(props: any) { super(props); this.state = { hasError: false }; }
  static getDerivedStateFromError(error: any) { return { hasError: true }; }
  componentDidCatch(error: any, errorInfo: any) { console.error('BudgetRHTab Render Error:', error, errorInfo); }
  render() { if (this.state.hasError) return <div style={{ padding: 20 }}>Erreur d\'affichage du budget.</div>; return this.props.children; }
}

export default function BudgetRHTabWrapper(): JSX.Element {
  return (
    <ErrorBoundary>
      <BudgetRHTab />
    </ErrorBoundary>
  );
}

function BudgetRHTab(): JSX.Element {
  const [budgets, setBudgets] = useState<IBudget[]>([]);
  const [expenditures, setExpenditures] = useState<IDemande[]>([]);
  const [employees, setEmployees] = useState<IEmploye[]>([]);
  const [selectedDept, setSelectedDept] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingBudget, setEditingBudget] = useState<IBudget | null>(null);
  const [formData, setFormData] = useState<Partial<IBudget>>({});
  const { popView } = usePortalFlow();
  
  const { initialized } = useContext(SharePointContext);

  const loadBudgets = async (): Promise<void> => {
    try {
      setLoading(true);
      // 1. Charger les budgets par département
      const data = await BudgetService.getAllBudgets();
      setBudgets(data || []);

      // 2. Charger les dépenses réelles (demandes acceptées)
      const allDemandes = await DemandeService.getAllDemandes() || [];
      const approved = allDemandes.filter(d => d && (d.Status === 'Acceptee' || d.Status === 'Approuvee_RH'));
      setExpenditures(approved);

      // 3. Charger les employés pour voir l'allocation
      const allEmployees = await EmployeService.getAll();
      setEmployees(allEmployees || []);
      
      console.log(`📊 [BudgetRHTab] Found ${approved.length} approved demandes and ${allEmployees.length} employees`);
      setExpenditures(approved);
    } catch (err: any) {
      console.error('❌ Echec du chargement budgets:', err.message || err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (initialized) {
      void loadBudgets();
    }
  }, [initialized]);

  const handleOpenModal = (budget?: IBudget): void => {
    if (budget) {
      setEditingBudget(budget);
      setFormData(budget);
    } else {
      setEditingBudget(null);
      setFormData({
        Title: '',
        AnnualBudget: 0,
        Spent: 0,
        Forecast: 0,
        FiscalYear: new Date().getFullYear(),
        AlertThreshold: 80
      });
    }
    setIsModalOpen(true);
  };

  const handleSave = async (): Promise<void> => {
    try {
      if (editingBudget && editingBudget.Id) {
        await BudgetService.updateBudget(editingBudget.Id, formData as IBudget);
      } else {
        await BudgetService.createBudget(formData as IBudget);
      }
      setIsModalOpen(false);
      void loadBudgets();
    } catch (err) {
      console.error('Error saving budget:', err);
    }
  };

  const handleDelete = async (id: number): Promise<void> => {
    if (window.confirm('Êtes-vous sûr de vouloir supprimer ce budget ?')) {
      try {
        await BudgetService.deleteBudget(id);
        void loadBudgets();
      } catch (err) {
        console.error('Error deleting budget:', err);
      }
    }
  };

  const safeBudgets = budgets || [];
  const enrichedBudgets = safeBudgets.map(b => {
    const deptKey = String(b.Title || '').trim();
    const matchingSpent = expenditures
      .filter(d => String(d.Departement || '').trim().toLowerCase() === deptKey.toLowerCase())
      .reduce((sum, d) => sum + (d.BudgetDemande || 0), 0);
    
    const spent = matchingSpent > 0 ? matchingSpent : (b.Spent || 0);
    const remaining = (b.AnnualBudget || 0) - spent;
    const pct = (b.AnnualBudget || 0) > 0 ? (spent / (b.AnnualBudget || 1)) * 100 : 0;
    
    return {
      ...b,
      Spent: spent,
      Remaining: remaining,
      Pct: pct
    };
  });

  const totalBudget = enrichedBudgets.reduce((acc, b) => acc + (b?.AnnualBudget || 0), 0);
  const totalForecast = enrichedBudgets.reduce((acc, b) => acc + (b?.Forecast || 0), 0);
  const totalSpent = enrichedBudgets.reduce((acc, b) => acc + (b?.Spent || 0), 0);
  
  const totalAvailable = totalBudget - totalSpent;
  const consumptionRate = totalBudget > 0 ? (totalSpent / totalBudget) * 100 : 0;

  if (loading) {
    return (
      <div className={styles.loadingState}>
        <div className={styles.spinner}></div>
        <p>Chargement du budget...</p>
      </div>
    );
  }

  if (!loading && safeBudgets.length === 0) {
    return (
      <div className={styles.budget}>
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
        <h2 className={styles.pageTitle}>Gestion du Budget de Formation</h2>
        <div style={{ padding: '40px', textAlign: 'center', background: '#fff', borderRadius: '16px', marginTop: '20px' }}>
            <div style={{ fontSize: '48px', marginBottom: '16px' }}>💰</div>
            <p style={{ color: '#A3AED0', fontWeight: 600, marginBottom: '20px' }}>Aucun budget trouvé ou configuré pour le moment.</p>
            <button className={styles.addBtn} onClick={() => handleOpenModal()}>
              <Plus size={18} /> Créer le premier budget
            </button>
        </div>

        {/* Modal must be available even in empty state */}
        {isModalOpen && (
          <div className={styles.modalOverlay}>
            <div className={styles.modalContent}>
              <div className={styles.modalHeader}>
                <h3>Nouveau budget</h3>
                <button onClick={() => setIsModalOpen(false)}><X size={20}/></button>
              </div>
              <div className={styles.modalBody}>
                <div className={styles.formGroup}>
                  <label>Département / Titre</label>
                  <input type="text" value={formData.Title} onChange={e => setFormData({...formData, Title: e.target.value})} />
                </div>
                <div className={styles.formGroup}>
                  <label>Budget Annuel (DT)</label>
                  <input type="number" value={formData.AnnualBudget} onChange={e => setFormData({...formData, AnnualBudget: Number(e.target.value)})} />
                </div>
                <div className={styles.formGroup}>
                  <label>Seuil d'Alerte (%)</label>
                  <input type="number" value={formData.AlertThreshold} onChange={e => setFormData({...formData, AlertThreshold: Number(e.target.value)})} />
                </div>
              </div>
              <div className={styles.modalFooter}>
                <button className={styles.cancelBtn} onClick={() => setIsModalOpen(false)}>Annuler</button>
                <button className={styles.saveBtn} onClick={handleSave}>Enregistrer</button>
              </div>
            </div>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className={styles.budget}>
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
      <h2 className={styles.pageTitle}>Gestion du Budget de Formation</h2>

      {/* DEBUG SECTION */}
      <div style={{ background: '#f4f7fe', padding: '12px', borderRadius: '12px', marginBottom: '20px', fontSize: '11px', color: '#1b2559', display: 'flex', gap: '20px', flexWrap: 'wrap' }}>
        <span><strong>Diagnostic :</strong></span>
        <span>Demandes approuvées : {expenditures.length}</span>
        <span>Somme réelle : {totalSpent.toLocaleString()} DT</span>
        <span>Filtre actuel : {selectedDept || 'Tous les départements'}</span>
        <button onClick={() => void loadBudgets()} style={{ background: 'white', border: '1px solid #e0e5f2', borderRadius: '4px', padding: '2px 8px', cursor: 'pointer' }}>Actualiser 🔄</button>
      </div>
      <div className={styles.kpiGrid}>
        <BudgetKpiCard
          label="Budget annuel total"
          value={`${totalBudget.toLocaleString()} DT`}
          icon={<Wallet size={24} color="#F5A623" />}
          bg="#FFF8EC"
        />
        <BudgetKpiCard
          label="Budget prévisionnel (Forecast)"
          value={`${totalForecast.toLocaleString()} DT`}
          icon={<TrendingUp size={24} color="#EA580C" />}
          bg="#FFF7ED"
        />
        <BudgetKpiCard
          label="Budget engagé"
          value={`${totalSpent.toLocaleString()} DT`}
          icon={<CheckCircle size={24} color="#05CD99" />}
          bg="#E6FAF5"
        />
        <BudgetKpiCard
          label="Budget disponible"
          value={`${totalAvailable.toLocaleString()} DT`}
          icon={<BarChart2 size={24} color="#4318FF" />}
          bg="#EEE9FF"
        />
        <BudgetKpiCard
          label="Taux consommation"
          value={`${consumptionRate.toFixed(0)}%`}
          icon={<AlertTriangle size={24} color="#EE5D50" />}
          bg="#FEE9E7"
        />
      </div>

      <div className={styles.tablesGrid}>
        {/* ─── BUDGET BY DEPT ─── */}
        <div className={styles.tableCard}>
          <div className={styles.tableHeader}>
            <h3>Budget par département</h3>
            <button className={styles.addBtn} onClick={() => handleOpenModal()}>
              <Plus size={18} /> Ajouter un budget
            </button>
          </div>
          <div className={styles.tableResponsive}>
               <table className={styles.modernTable}>
            <thead>
              <tr>
                <th>DÉPARTEMENT</th>
                <th>ALLOUÉ (DT)</th>
                <th>PRÉVISIONNEL (DT)</th>
                <th>CONSOMMÉ (DT)</th>
                <th>RESTE (DT)</th>
                <th>TAUX</th>
                <th>RISQUE FORECAST</th>
                <th>ACTIONS</th>
              </tr>
            </thead>
            <tbody>
              {enrichedBudgets.map(b => {
                const pct = b.Pct;
                const overForecast = (b?.Forecast || 0) > (b?.AnnualBudget || 0);
                const forecastRisk = overForecast ? 'Élevé' : ((b?.Forecast || 0) > (b?.AnnualBudget || 0) * 0.95 ? 'Moyen' : 'Aucun');
                return (
                  <tr key={b.Id}>
                    <td className={styles.deptName}>{b?.Title || 'N/A'}</td>
                    <td>{b?.AnnualBudget?.toLocaleString() || 0} DT</td>
                    <td style={{ fontWeight: 600, color: '#312E81' }}>{b?.Forecast?.toLocaleString() || 0} DT</td>
                    <td>{b?.Spent?.toLocaleString() || 0} DT</td>
                    <td>{b.Remaining.toLocaleString()} DT</td>
                    <td>
                      <span className={`${styles.badge} ${pct > 80 ? styles.badgeErr : pct > 50 ? styles.badgeOk : styles.badgeWarn}`}>
                        ● {pct.toFixed(0)}%
                      </span>
                    </td>
                    <td>
                      <span className={`${styles.badge} ${overForecast ? styles.badgeErr : (b?.Forecast || 0) > (b?.AnnualBudget || 0) * 0.95 ? styles.badgeWarn : styles.badgeOk}`}>
                        {forecastRisk}
                      </span>
                    </td>
                    <td className={styles.actions}>
                      <button 
                        className={styles.actionIcon} 
                        title="Filtrer les dépenses" 
                        onClick={(e) => {
                          e.stopPropagation();
                          console.log('👁️ Filter clicked for dept:', b.Title);
                          setSelectedDept(b.Title || null);
                        }}
                      >
                        <Eye size={16} />
                      </button>
                      <button className={styles.actionIcon} title="Modifier" onClick={() => handleOpenModal(b)}>
                        <Pencil size={16} />
                      </button>
                      <button className={styles.actionIcon} title="Supprimer" onClick={() => b.Id && handleDelete(b.Id)}>
                        <Trash2 size={16} color="#EE5D50" />
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          </div>
        </div>

        {/* ─── EXPENDITURE DRILL-DOWN (Filtered by Dept) ─── */}
        <div className={styles.tableCard} style={{ gridColumn: 'span 2' }}>
          <div className={styles.tableHeader} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <h3>Dépenses détaillées {selectedDept ? ` - ${selectedDept}` : ''}</h3>
              <p style={{ fontSize: '12px', color: '#A3AED0' }}>Flux temps réel des approbations</p>
            </div>
            {selectedDept && (
              <button 
                onClick={() => setSelectedDept(null)}
                style={{ background: '#F4F7FE', border: 'none', padding: '6px 12px', borderRadius: '8px', cursor: 'pointer', fontSize: '11px', fontWeight: 700, color: '#4318FF' }}
              >
                Réinitialiser le filtre
              </button>
            )}
          </div>
          <div className={styles.tableResponsive}>
          <table className={styles.modernTable}>
            <thead>
              <tr>
                <th>COLLABORATEUR</th>
                <th>MANAGER</th>
                <th>FORMATION</th>
                <th>MONTANT</th>
                <th>DATE RH</th>
                <th>DEP.</th>
              </tr>
            </thead>
            <tbody>
              {(selectedDept 
                ? expenditures.filter(e => {
                    const dept = String(e.Departement || '').trim().toLowerCase();
                    const target = String(selectedDept).trim().toLowerCase();
                    return dept === target || (dept.length === 0 && target === 'inconnu');
                  }) 
                : expenditures).length === 0 ? (
                <tr><td colSpan={6} style={{ textAlign: 'center', padding: '40px', color: '#A3AED0' }}>
                  <AlertTriangle size={24} style={{ margin: '0 auto 10px', display: 'block' }} />
                  Aucune dépense détaillée trouvée {selectedDept ? `pour ${selectedDept}` : ''}.<br/>
                  <span style={{ fontSize: '12px' }}>Vérifiez que vos demandes dans SharePoint ont le statut "Validée RH" et un département assigné.</span>
                </td></tr>
              ) : (
                (selectedDept 
                  ? expenditures.filter(e => {
                      const dept = String(e.Departement || '').trim().toLowerCase();
                      const target = String(selectedDept).trim().toLowerCase();
                      return dept === target || (dept.length === 0 && target === 'inconnu');
                    }) 
                  : expenditures).slice(0, 15).map(exp => (
                  <tr key={exp.Id}>
                    <td className={styles.supplierName}>{exp.EmployeNom || exp.EmployeEmail}</td>
                    <td style={{ fontSize: '12px', color: '#6B7280' }}>{exp.ManagerNom || '-'}</td>
                    <td>{exp.FormationTitre}</td>
                    <td style={{ fontWeight: 700, color: '#4318FF' }}>{exp.BudgetDemande?.toLocaleString()} DT</td>
                    <td style={{ fontSize: '12px' }}>{exp.DateApprobationRH ? new Date(exp.DateApprobationRH).toLocaleDateString() : '-'}</td>
                    <td><span className={styles.badge} style={{ background: '#F4F7FE', color: '#1B2559' }}>{exp.Departement}</span></td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
          </div>
        </div>

        {/* Modal Simple implementation */}
        {isModalOpen && (
          <div className={styles.modalOverlay}>
            <div className={styles.modalContent}>
              <div className={styles.modalHeader}>
                <h3>{editingBudget ? 'Modifier le budget' : 'Nouveau budget'}</h3>
                <button onClick={() => setIsModalOpen(false)}><X size={20}/></button>
              </div>
              <div className={styles.modalBody}>
                <div className={styles.formGroup}>
                  <label>Département / Titre</label>
                  <input 
                    type="text" 
                    value={formData.Title} 
                    onChange={e => setFormData({...formData, Title: e.target.value})}
                  />
                </div>
                <div className={styles.formGroup}>
                  <label>Budget Annuel (DT)</label>
                  <input 
                    type="number" 
                    value={formData.AnnualBudget} 
                    onChange={e => setFormData({...formData, AnnualBudget: Number(e.target.value)})}
                  />
                </div>

                <div className={styles.formGroup}>
                  <label>Budget Prévisionnel (Forecast - DT)</label>
                  <input 
                    type="number" 
                    value={formData.Forecast || 0} 
                    onChange={e => setFormData({...formData, Forecast: Number(e.target.value)})}
                  />
                </div>

                <div className={styles.formGroup}>
                  <label>Année Fiscale</label>
                  <input 
                    type="number" 
                    value={formData.FiscalYear} 
                    onChange={e => setFormData({...formData, FiscalYear: Number(e.target.value)})}
                  />
                </div>
                <div className={styles.formGroup}>
                  <label>Seuil d'Alerte (%)</label>
                  <input 
                    type="number" 
                    value={formData.AlertThreshold} 
                    onChange={e => setFormData({...formData, AlertThreshold: Number(e.target.value)})}
                  />
                </div>

              </div>
              <div className={styles.modalFooter}>
                <button className={styles.cancelBtn} onClick={() => setIsModalOpen(false)}>Annuler</button>
                <button className={styles.saveBtn} onClick={handleSave}>Enregistrer</button>
              </div>
            </div>
          </div>
        )}

        {/* ─── BUDGET BY MANAGER ─── */}
        <div className={styles.tableCard}>
          <div className={styles.tableHeader}>
            <h3>Consommation par Manager</h3>
          </div>
          <div className={styles.tableResponsive}>
          <table className={styles.modernTable}>
            <thead>
              <tr>
                <th>MANAGER</th>
                <th>ALLOUÉ (DT)</th>
                <th>DÉPENSÉ (DT)</th>
                <th>EFFECTIF</th>
              </tr>
            </thead>
            <tbody>
              {employees.length === 0 ? (
                <tr><td colSpan={4} style={{ textAlign: 'center', padding: '20px', color: '#A3AED0' }}>Aucune donnée disponible</td></tr>
              ) : (
                Object.entries(
                  employees.reduce((acc, emp) => {
                    const key = emp.ManagerNom || emp.ManagerEmail || 'Non spécifié';
                    if (!acc[key]) acc[key] = { nom: key, alloue: 0, depense: 0, count: 0 };
                    acc[key].alloue += emp.BudgetAnnuel || 0;
                    acc[key].depense += emp.BudgetConsomme || 0;
                    acc[key].count += 1;
                    return acc;
                  }, {} as any)
                ).filter(([key, data]: [string, any]) => data.alloue > 0 || data.depense > 0).map(([name, data]: [string, any]) => (
                  <tr key={name}>
                    <td className={styles.supplierName}>{data.nom}</td>
                    <td style={{ fontWeight: 800, color: '#4318FF' }}>{data.alloue.toLocaleString()} DT</td>
                    <td style={{ fontWeight: 600, color: '#01B574' }}>{data.depense.toLocaleString()} DT</td>
                    <td style={{ fontSize: '12px' }}>{data.count} pers.</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
          </div>
        </div>

        {/* ─── BUDGET BY EMPLOYEE ─── */}
        <div className={styles.tableCard} style={{ gridColumn: 'span 2' }}>
          <div className={styles.tableHeader}>
            <h3>Consommation par collaborateur</h3>
          </div>
          <div className={styles.tableResponsive}>
          <table className={styles.modernTable}>
            <thead>
              <tr>
                <th>COLLABORATEUR</th>
                <th>DÉPARTEMENT</th>
                <th>TOTAL DÉPENSÉ (DT)</th>
                <th>NOMBRE FORMATIONS</th>
                <th>DERNIÈRE ACTIVITÉ</th>
              </tr>
            </thead>
            <tbody>
              {expenditures.length === 0 ? (
                <tr><td colSpan={5} style={{ textAlign: 'center', padding: '20px', color: '#A3AED0' }}>Aucune donnée individuelle disponible</td></tr>
              ) : (
                Object.entries(
                  expenditures.reduce((acc, exp) => {
                    const key = exp.EmployeEmail || exp.EmployeNom || 'Inconnu';
                    if (!acc[key]) acc[key] = { nom: exp.EmployeNom || key, dept: exp.Departement || 'N/A', total: 0, count: 0, last: exp.DateApprobationRH };
                    acc[key].total += exp.BudgetDemande || 0;
                    acc[key].count += 1;
                    if (exp.DateApprobationRH && (!acc[key].last || new Date(exp.DateApprobationRH) > new Date(acc[key].last))) acc[key].last = exp.DateApprobationRH;
                    return acc;
                  }, {} as any)
                ).map(([email, data]: [string, any]) => (
                  <tr key={email}>
                    <td className={styles.deptName}>{data.nom}</td>
                    <td>{data.dept}</td>
                    <td style={{ fontWeight: 800 }}>{data.total.toLocaleString()} DT</td>
                    <td>{data.count}</td>
                    <td>{data.last ? new Date(data.last).toLocaleDateString() : '-'}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
          </div>
        </div>
      </div>
    </div>
  );
}

function BudgetKpiCard({ label, value, icon, bg }: any) {
  return (
    <div className={styles.kpiCard}>
      <div className={styles.iconBox} style={{ backgroundColor: bg }}>{icon}</div>
      <div className={styles.kpiContent}>
        <div className={styles.kpiValue}>{value}</div>
        <div className={styles.kpiLabel}>{label}</div>
      </div>
    </div>
  );
}
