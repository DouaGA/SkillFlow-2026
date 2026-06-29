import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { BudgetService } from '../../../../shared/services/BudgetService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import styles from './BudgetTab.module.scss';
import { 
  TrendingUp, 
  Wallet, 
  Info,
  Loader2,
  ArrowLeft,
  Users
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';

export default function BudgetTab({ context }: { context: any }): JSX.Element {
  const [loading, setLoading] = useState(true);
  const [budgetStats, setBudgetStats] = useState({
    total: 0,
    utilise: 0,
    restant: 0,
    departement: '',
    parEmploye: [] as any[]
  });
  const [trainingSummary, setTrainingSummary] = useState<any[]>([]);
  const [quarterlyAllocations, setQuarterlyAllocations] = useState<any[]>([]);
  const [editingEmployee, setEditingEmployee] = useState<any | null>(null);
  const [newBudgetVal, setNewBudgetVal] = useState<number>(0);
  const [generatingTeam, setGeneratingTeam] = useState(false);
  const [managerData, setManagerData] = useState<any>(null);
  const { popView, pushView } = usePortalFlow();
  
  const { initialized } = useContext(SharePointContext);

  useEffect(() => {
    let isMounted = true;
    const loadBudgetData = async () => {
      if (!initialized) return;
      
      try {
        setLoading(true);
        const userEmail = context.pageContext.user.email || context.pageContext.user.loginName;
        const manager = await EmployeService.getEmployeByEmail(userEmail);
        
        if (manager && manager.Id) {
          setManagerData(manager);
          // 1. Récupérer l'équipe (avec multi-critères: ID, Email, Nom)
          const team = await EmployeService.getDirectReports(manager.Id, manager.Departement, manager.Email, manager.Title);
          
          // 2. Récupérer le budget du département (Alloué par RH)
          const deptBudget = await BudgetService.getBudgetByDepartmentName(manager.Departement);
          const totalDeptBudget = deptBudget?.AnnualBudget || 0;

          // 3. Mapper les statistiques par employé
          const statsByEmp = team.map(emp => {
            const utilise = emp.BudgetConsomme || 0;
            const allocation = emp.BudgetAnnuel || 0; 
            return {
              id: emp.Id,
              nom: emp.Title,
              email: emp.Email,
              utilise: utilise,
              total: allocation,
              progression: allocation > 0 ? Math.round((utilise / allocation) * 100) : 0
            };
          });

          // 4. Récupérer et grouper les formations validées
          const { ApprobationService } = await import('../../../../shared/services/ApprobationService');
          const validated = await ApprobationService.getValidatedTeamFormations(manager.Id);
          const grouped: Record<string, { title: string; count: number; totalBudget: number }> = {};
          validated.forEach(item => {
            const title = item.FormationTitre;
            const cost = item.BudgetApprouve || item.BudgetDemande || 0;
            if (!grouped[title]) {
              grouped[title] = { title, count: 0, totalBudget: 0 };
            }
            grouped[title].count += 1;
            grouped[title].totalBudget += cost;
          });
          const summary = Object.values(grouped).sort((a, b) => b.totalBudget - a.totalBudget);

          // 5. Récupérer les allocations trimestrielles
          const breakdown = await BudgetService.getQuarterlyBreakdown(manager.Departement);

          if (isMounted) {
            const totalUtilise = statsByEmp.reduce((sum, e) => sum + e.utilise, 0);
            const totalAlloueAuxEmps = statsByEmp.reduce((sum, e) => sum + e.total, 0);
            
            setTrainingSummary(summary);
            setQuarterlyAllocations(breakdown);
            setBudgetStats({
              total: totalDeptBudget,
              utilise: totalUtilise,
              restant: totalDeptBudget - totalAlloueAuxEmps,
              departement: manager.Departement,
              parEmploye: statsByEmp
            });
          }
        }
      } catch (err) {
        console.error('❌ Error loading budget data:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    void loadBudgetData();
    return () => { isMounted = false; };
  }, [initialized, context]);

  const handleUpdateEmployeeBudget = async () => {
    if (!editingEmployee) return;
    
    // Calculer le nouveau reliquat départemental
    const otherEmpsBudget = budgetStats.parEmploye
      .filter(e => e.id !== editingEmployee.id)
      .reduce((sum: number, e: any) => sum + e.total, 0);
    
    if (otherEmpsBudget + newBudgetVal > budgetStats.total) {
      alert(`⚠️ Budget départemental dépassé ! \nTotal disponible: ${budgetStats.total} DT\nSomme demandée: ${otherEmpsBudget + newBudgetVal} DT`);
      return;
    }

    try {
      setLoading(true);
      await EmployeService.updateEmploye(editingEmployee.id, {
        BudgetAnnuel: newBudgetVal
      });
      
      // Refresh local state
      setBudgetStats(prev => {
        const updatedEmps = prev.parEmploye.map(emp => 
          emp.id === editingEmployee.id ? { ...emp, total: newBudgetVal, progression: newBudgetVal > 0 ? Math.round((emp.utilise / newBudgetVal) * 100) : 0 } : emp
        );
        const totalAlloue = updatedEmps.reduce((sum, e) => sum + e.total, 0);
        return {
          ...prev,
          parEmploye: updatedEmps,
          restant: prev.total - totalAlloue
        };
      });
      
      setEditingEmployee(null);
      alert(`✅ Budget de ${editingEmployee.nom} mis à jour avec succès !`);
    } catch (err) {
      console.error('❌ Error updating employee budget:', err);
      alert('Erreur lors de la mise à jour du budget.');
    } finally {
      setLoading(false);
    }
  };

  const handleAutoDistribute = async () => {
    if (budgetStats.total <= 0 || budgetStats.parEmploye.length === 0) return;
    
    if (window.confirm(`Voulez-vous répartir équitablement le budget de ${budgetStats.total} DT entre vos ${budgetStats.parEmploye.length} collaborateurs ? \nCela écrasera les allocations actuelles.`)) {
      const equalShare = Math.floor(budgetStats.total / budgetStats.parEmploye.length);
      
      try {
        setLoading(true);
        // Bulk update SharePoint
        for (const emp of budgetStats.parEmploye) {
          await EmployeService.updateEmploye(emp.id, { BudgetAnnuel: equalShare });
        }
        
        // Update local state
        setBudgetStats(prev => {
          const updatedEmps = prev.parEmploye.map(emp => ({
            ...emp,
            total: equalShare,
            progression: equalShare > 0 ? Math.round((emp.utilise / equalShare) * 100) : 0
          }));
          const totalAlloue = updatedEmps.reduce((sum, e) => sum + e.total, 0);
          return {
            ...prev,
            parEmploye: updatedEmps,
            restant: prev.total - totalAlloue
          };
        });
        
        alert(`✅ Répartition automatique terminée : ${equalShare} DT ont été attribués à chaque collaborateur.`);
      } catch (err) {
        console.error('❌ Error auto-distributing budget:', err);
        alert('Erreur lors de la répartition automatique.');
      } finally {
        setLoading(false);
      }
    }
  };

  const handleCreateTestTeam = async () => {
    if (!managerData) return;
    try {
      setGeneratingTeam(true);
      
      const testEmployees = [
        { Title: 'Ahmed Ben Ali', Email: 'ahmed.benali@demo.com', Poste: 'Développeur Senior' },
        { Title: 'Sara Mansour', Email: 'sara.mansour@demo.com', Poste: 'Designer UX' },
        { Title: 'Youssef Jarray', Email: 'youssef.jarray@demo.com', Poste: 'Chef de Projet' }
      ];

      for (const emp of testEmployees) {
        await EmployeService.createEmploye({
          Title: emp.Title,
          Email: emp.Email,
          Departement: managerData.Departement || 'IT',
          JobTitle: emp.Poste,
          Role: 'Employe',
          Actif: true,
          ManagerId: managerData.Id,
          ManagerNom: managerData.Title,
          ManagerEmail: managerData.Email,
          BudgetAnnuel: 0,
          BudgetConsomme: 0
        });
      }

      alert('✅ Équipe de test générée avec succès ! La page va se recharger.');
      window.location.reload();
    } catch (err) {
      console.error('❌ Error generating test team:', err);
      alert('Erreur lors de la création de l\'équipe.');
    } finally {
      setGeneratingTeam(false);
    }
  };

  if (!initialized || (loading && budgetStats.parEmploye.length === 0)) {
    return (
      <div className={styles.wrapper}>
        <div className={styles.loading}>
            <Loader2 className={styles.spin} size={40} style={{ color: '#4318FF', marginBottom: '16px' }} />
            <p style={{ fontWeight: 800 }}>Synchronisation des budgets RH...</p>
        </div>
      </div>
    );
  }
  const totalAlloue = budgetStats.parEmploye.reduce((sum, e) => sum + e.total, 0);
  const totalConsomme = budgetStats.parEmploye.reduce((sum, e) => sum + e.utilise, 0);
  const reliquatGlobal = budgetStats.total - totalConsomme;
  const distributionRate = budgetStats.total > 0 ? Math.round((totalAlloue / budgetStats.total) * 100) : 0;
  const consommeRate = budgetStats.total > 0 ? Math.round((totalConsomme / budgetStats.total) * 100) : 0;

  return (
    <div className={styles.wrapper}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '24px' }}>
         <button onClick={popView} className={styles.backBtn}>
           <ArrowLeft size={16} /> Retour
         </button>
      </div>

      <div className={styles.header}>
        <div>
          <h2>Gestion Budgétaire - {budgetStats.departement}</h2>
          <p className={styles.subTitle}>Répartition de l'enveloppe RH entre vos collaborateurs</p>
        </div>
        <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
          <button 
            className={styles.autoBtn} 
            onClick={() => pushView('equipe')}
            style={{ background: '#4318FF', color: 'white', padding: '10px 20px', borderRadius: '8px', border: 'none', fontWeight: 600, cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px' }}
            title="Créer une nouvelle équipe"
          >
            <Users size={16} />
            Créer une équipe
          </button>
          <button className={styles.autoBtn} onClick={handleAutoDistribute}>
            Répartition Automatique ⚡
          </button>
        </div>
      </div>

      <div className={styles.statsGrid}>
        {/* Card 1: Budget Départemental Total */}
        <div className={styles.card}>
            <div className={styles.cardTop}>
                <div className={styles.iconBox}><Wallet size={24} /></div>
                <span className={styles.cardSubtext}>ALLOCATION RH</span>
            </div>
            <span className={styles.cardLabel}>Budget Départemental Total</span>
            <span className={styles.cardValue}>{budgetStats.total.toLocaleString()} DT</span>
        </div>

        {/* Card 2: Budget alloué aux collaborateurs */}
        <div className={styles.card}>
            <div className={styles.cardTop}>
                <div className={styles.iconBox} style={{backgroundColor: '#E6FFF5', color: '#01B574'}}><TrendingUp size={24} /></div>
                <span className={styles.cardSubtext}>{distributionRate}% DISTRIBUÉ</span>
            </div>
            <span className={styles.cardLabel}>Budget alloué aux collaborateurs</span>
            <span className={styles.cardValue}>{totalAlloue.toLocaleString()} DT</span>
            <div className={styles.progressContainer}>
                <div className={styles.progressBar} style={{ width: `${Math.min(100, distributionRate)}%`, backgroundColor: distributionRate > 100 ? '#EE5D50' : '#01B574' }} />
            </div>
        </div>

        {/* Card 3: Budget Consommé (Validé) */}
        <div className={styles.card}>
            <div className={styles.cardTop}>
                <div className={styles.iconBox} style={{backgroundColor: '#FFF9EC', color: '#FFB547'}}><Wallet size={24} /></div>
                <span className={styles.cardSubtext}>DÉPENSES RÉELLES</span>
            </div>
            <span className={styles.cardLabel}>Budget Consommé (Validé)</span>
            <span className={styles.cardValue}>{totalConsomme.toLocaleString()} DT</span>
            <div className={styles.progressContainer}>
                <div className={styles.progressBar} style={{ width: `${Math.min(100, consommeRate)}%`, backgroundColor: '#FFB547' }} />
            </div>
        </div>

        {/* Card 4: Reliquat Global Restant */}
        <div className={styles.card}>
            <div className={styles.cardTop}>
                <div className={styles.iconBox} style={{backgroundColor: '#F0EDFF', color: '#4318FF'}}><Wallet size={24} /></div>
                <span className={styles.cardSubtext}>DISPONIBILITÉ RÉELLE</span>
            </div>
            <span className={styles.cardLabel}>Reliquat Global Restant</span>
            <span className={styles.cardValue}>{reliquatGlobal.toLocaleString()} DT</span>
            <div className={styles.progressContainer} style={{ background: '#F4F7FE' }}>
                <div className={styles.progressBar} style={{ width: `${Math.max(0, Math.min(100, (reliquatGlobal / budgetStats.total) * 100))}%`, backgroundColor: '#4318FF' }} />
            </div>
        </div>
      </div>

      {/* ✅ US19: Section Allocations Trimestrielles Détaillées */}
      <div className={styles.tableSection}>
        <div className={styles.tableHeader}>
          <h3>Allocations Trimestrielles Restantes</h3>
          <div style={{ fontSize: '13px', color: '#A3AED0', fontWeight: 600 }}>
            <Info size={14} style={{ verticalAlign: 'middle', marginRight: '4px' }} /> 
            Suivi des budgets et limites par trimestre (Q1 - Q4)
          </div>
        </div>
        
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))', gap: '20px', marginTop: '16px' }}>
          {quarterlyAllocations.map((q) => {
            const isCurrentQuarter = q.quarter === Math.floor(new Date().getMonth() / 3) + 1;
            return (
              <div 
                key={q.quarter} 
                style={{ 
                  background: isCurrentQuarter ? '#F4F7FE' : '#FFFFFF',
                  border: isCurrentQuarter ? '2px solid #4318FF' : '1px solid #E9EDF7',
                  borderRadius: '20px',
                  padding: '20px',
                  position: 'relative',
                  boxShadow: isCurrentQuarter ? '0 10px 20px rgba(67, 24, 255, 0.05)' : 'none'
                }}
              >
                {isCurrentQuarter && (
                  <span 
                    style={{ 
                      position: 'absolute', 
                      top: '12px', 
                      right: '12px', 
                      background: '#4318FF', 
                      color: 'white', 
                      fontSize: '10px', 
                      fontWeight: 800, 
                      padding: '2px 8px', 
                      borderRadius: '10px',
                      textTransform: 'uppercase'
                    }}
                  >
                    Actuel
                  </span>
                )}
                <h4 style={{ margin: '0 0 12px 0', fontSize: '16px', color: '#1B2559', fontWeight: 800 }}>
                  Trimestre Q{q.quarter}
                </h4>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px' }}>
                    <span style={{ color: '#A3AED0', fontWeight: 600 }}>Budget Q{q.quarter} :</span>
                    <span style={{ color: '#1B2559', fontWeight: 700 }}>{q.budget.toLocaleString()} DT</span>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px' }}>
                    <span style={{ color: '#A3AED0', fontWeight: 600 }}>Consommé :</span>
                    <span style={{ color: '#FFB547', fontWeight: 700 }}>{q.spent.toLocaleString()} DT</span>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', borderTop: '1px dashed #E9EDF7', paddingTop: '8px', marginTop: '4px' }}>
                    <span style={{ color: '#A3AED0', fontWeight: 600 }}>Reste :</span>
                    <span style={{ color: q.remaining > 0 ? '#01B574' : '#EE5D50', fontWeight: 800 }}>
                      {q.remaining.toLocaleString()} DT
                    </span>
                  </div>
                </div>

                <div style={{ height: '6px', background: '#F4F7FE', borderRadius: '3px', overflow: 'hidden', marginTop: '16px' }}>
                  <div 
                    style={{ 
                      height: '100%', 
                      width: `${Math.min(100, q.percentage)}%`, 
                      backgroundColor: q.percentage > 85 ? '#EE5D50' : q.percentage > 60 ? '#FFB547' : '#01B574',
                      borderRadius: '3px',
                      transition: 'width 0.5s ease-out'
                    }} 
                  />
                </div>
                <div style={{ textAlign: 'right', fontSize: '11px', fontWeight: 800, color: '#A3AED0', marginTop: '6px' }}>
                  {q.percentage}% utilisé
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Dépenses par Formation Section */}
      <div className={styles.tableSection}>
        <div className={styles.tableHeader}>
          <h3>Dépenses par Module de Formation</h3>
          <div style={{ fontSize: '13px', color: '#A3AED0', fontWeight: 600 }}>
            <Info size={14} style={{ verticalAlign: 'middle', marginRight: '4px' }} /> 
            Suivi de la consommation réelle par formation validée
          </div>
        </div>
        <div className={styles.tableContainer}>
          <table className={styles.table}>
            <thead>
              <tr>
                <th>Nom de la Formation</th>
                <th>Nombre d'inscrits (Validés)</th>
                <th>Budget Consommé (Total)</th>
              </tr>
            </thead>
            <tbody>
              {trainingSummary.length === 0 ? (
                <tr>
                  <td colSpan={3} style={{ textAlign: 'center', padding: '30px', color: '#A3AED0', fontWeight: 600 }}>
                    Aucune formation validée pour le moment.
                  </td>
                </tr>
              ) : (
                trainingSummary.map(item => (
                  <tr key={item.title}>
                    <td style={{ fontWeight: 800, color: '#1B2559' }}>{item.title}</td>
                    <td>
                      <span style={{ 
                        background: '#E6FAF5', 
                        color: '#05CD99', 
                        padding: '4px 12px', 
                        borderRadius: '20px', 
                        fontSize: '12px', 
                        fontWeight: 700 
                      }}>
                        {item.count} {item.count > 1 ? 'employés' : 'employé'}
                      </span>
                    </td>
                    <td style={{ fontWeight: 800, color: '#4318FF' }}>{item.totalBudget.toLocaleString()} DT</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className={styles.tableSection}>
        <div className={styles.tableHeader}>
          <h3>Répartition par collaborateur</h3>
          <div style={{ fontSize: '13px', color: '#A3AED0', fontWeight: 600 }}>
            <Info size={14} style={{ verticalAlign: 'middle', marginRight: '4px' }} /> 
            Attribuez un budget annuel à chaque membre
          </div>
        </div>
        <div className={styles.tableContainer}>
          <table className={styles.table}>
            <thead>
              <tr>
                <th>Collaborateur</th>
                <th>Budget Consommé</th>
                <th>Budget Alloué</th>
                <th>Disponible</th>
                <th>Consommation</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {budgetStats.parEmploye.length === 0 ? (
                <tr>
                  <td colSpan={6} style={{ textAlign: 'center', padding: '60px' }}>
                    <div style={{ fontSize: '40px', marginBottom: '16px' }}>👥</div>
                    <p style={{ color: '#1B2559', fontWeight: 800, fontSize: '18px', margin: '0 0 8px 0' }}>Aucun collaborateur trouvé</p>
                    <p style={{ color: '#A3AED0', fontSize: '14px', maxWidth: '450px', margin: '0 auto', marginBottom: '24px' }}>
                      Pour voir votre équipe, assurez-vous que vos collègues ont le département <b>"{budgetStats.departement}"</b> 
                      configuré dans SharePoint, ou que vous êtes défini comme leur manager direct.
                    </p>
                    <button 
                      onClick={handleCreateTestTeam} 
                      disabled={generatingTeam}
                      style={{ 
                        background: '#4318FF', 
                        color: 'white', 
                        padding: '12px 24px', 
                        borderRadius: '8px', 
                        border: 'none', 
                        fontWeight: 'bold', 
                        cursor: generatingTeam ? 'not-allowed' : 'pointer',
                        opacity: generatingTeam ? 0.7 : 1,
                        boxShadow: '0 4px 12px rgba(67, 24, 255, 0.2)'
                      }}
                    >
                      {generatingTeam ? 'Création en cours...' : 'Générer une équipe de test 🚀'}
                    </button>
                  </td>
                </tr>
              ) : (
                budgetStats.parEmploye.map(emp => (
                <tr key={emp.email}>
                  <td>
                    <div className={styles.empCell}>
                      <div className={styles.avatar}>
                        {emp.nom.split(' ').map((n: string) => n[0]).join('').toUpperCase()}
                      </div>
                      <div>
                        <span className={styles.empName}>{emp.nom}</span>
                        <span className={styles.empEmail}>{emp.email}</span>
                      </div>
                    </div>
                  </td>
                  <td className={styles.amountCell}>{emp.utilise.toLocaleString()} DT</td>
                  <td style={{ fontWeight: 800, color: '#1B2559' }}>{emp.total.toLocaleString()} DT</td>
                  <td style={{ color: emp.total - emp.utilise > 0 ? '#01B574' : '#EE5D50', fontWeight: 800 }}>
                    {(emp.total - emp.utilise).toLocaleString()} DT
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                      <div className={styles.progressContainer} style={{ flex: 1, marginTop: 0 }}>
                        <div className={styles.progressBar} style={{
                          width: `${Math.min(100, emp.progression)}%`,
                          backgroundColor: emp.progression > 90 ? '#EE5D50' : emp.progression > 70 ? '#FFB547' : '#4318FF',
                        }} />
                      </div>
                      <span style={{ fontSize: '12px', fontWeight: 800, color: '#1B2559' }}>{emp.progression}%</span>
                    </div>
                  </td>
                  <td>
                    <button 
                      className={styles.editBtn}
                      onClick={() => { setEditingEmployee(emp); setNewBudgetVal(emp.total); }}
                    >
                      Modifier
                    </button>
                  </td>
                </tr>
              )))}
            </tbody>
          </table>
        </div>
      </div>

      {editingEmployee && (
        <div className={styles.modalOverlay}>
          <div className={styles.modal}>
            <h3>Allocation Budget : {editingEmployee.nom}</h3>
            <div className={styles.modalBody}>
              <label>Montant Annuel (DT)</label>
              <input 
                type="number" 
                value={newBudgetVal} 
                onChange={(e) => setNewBudgetVal(Number(e.target.value))}
                autoFocus
              />
              <div className={styles.modalInfo}>
                <span>Budget départemental max : {budgetStats.total.toLocaleString()} DT</span>
                <span>Déjà distribué : {(budgetStats.total - budgetStats.restant - editingEmployee.total).toLocaleString()} DT</span>
              </div>
            <div className={styles.modalActions}>
              <button onClick={handleUpdateEmployeeBudget} className={styles.saveBtn} disabled={loading}>
                {loading ? 'Enregistrement...' : 'Confirmer l\'allocation'}
              </button>
              <button onClick={() => setEditingEmployee(null)} className={styles.cancelBtn}>
                Annuler
              </button>
            </div>
          </div>
        </div>
      </div>
      )}
    </div>
  );
}





