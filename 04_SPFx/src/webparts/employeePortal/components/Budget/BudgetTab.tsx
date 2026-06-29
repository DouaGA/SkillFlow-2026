import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import { BudgetService } from '../../../../shared/services/BudgetService';
import { DemandeService, IDemande } from '../../../../shared/services/DemandeService';
import { EmployeService, IEmploye } from '../../../../shared/services/EmployeService';
import styles from './BudgetTab.module.scss';
import { 
  Wallet, 
  TrendingUp, 
  Gift, 
  Clock, 
  Info,
  CheckCircle,
  Loader2,
  Calendar,
  Zap,
  Star,
  ArrowLeft
} from 'lucide-react';

export default function BudgetTab({ context }: { context: any }): JSX.Element {
  const { pushView } = usePortalFlow();
  const [loading, setLoading] = useState(true);
  const [employeeData, setEmployeeData] = useState<IEmploye | null>(null);
  const [myDemandes, setMyDemandes] = useState<IDemande[]>([]);
  const [deptBudget, setDeptBudget] = useState<any>(null);
  const { initialized, userProfile } = useContext(SharePointContext);

  useEffect(() => {
    let isMounted = true;
    const loadData = async () => {
      if (!initialized || !userProfile) return;
      
      try {
        setLoading(true);
        // 1. Get employee detailed profile
        const profile = await EmployeService.getEmployeByEmail(userProfile.Email);
        if (isMounted) setEmployeeData(profile);

        if (profile) {
          // 2. Get personal requests history
          const demandes = await DemandeService.getDemandesByEmploye(profile.Id!);
          if (isMounted) setMyDemandes(demandes.filter(d => d.Status === 'Acceptee' || d.Status === 'Approuvee_RH'));

          // 3. Get department context
          if (profile.Departement) {
            const budgets = await BudgetService.getAllBudgets();
            const dept = budgets.find(b => b.Title === profile.Departement);
            if (isMounted) setDeptBudget(dept);
          }
        }
      } catch (err) {
        console.error('❌ Error loading employee budget data:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    void loadData();
    return () => { isMounted = false; };
  }, [initialized, userProfile]);

  if (loading) {
    return (
      <div className={styles.loading}>
        <Loader2 className={styles.spin} size={40} />
        <p>Analyse de votre enveloppe budgétaire...</p>
      </div>
    );
  }

  const annualBudget = employeeData?.BudgetAnnuel || 0;
  const spentBudget = myDemandes.reduce((sum, d) => sum + (d.BudgetDemande || 0), 0);
  const remainingBudget = annualBudget - spentBudget;
  const rewardWallet = employeeData?.BudgetRecompense || 0;
  const consumptionRate = annualBudget > 0 ? Math.round((spentBudget / annualBudget) * 100) : 0;

  return (
    <div className={styles.container}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '24px' }}>
        <button
          onClick={() => pushView('accueil')}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            padding: '8px 16px',
            background: 'white',
            border: '1px solid #E0E5F2',
            borderRadius: '8px',
            color: '#1B2559',
            fontWeight: 600,
            cursor: 'pointer',
            boxShadow: '0 2px 4px rgba(0,0,0,0.02)',
            transition: 'all 0.2s ease'
          }}
          onMouseEnter={(e) => {
            (e.target as HTMLButtonElement).style.background = '#F4F7FE';
          }}
          onMouseLeave={(e) => {
            (e.target as HTMLButtonElement).style.background = 'white';
          }}
        >
          <ArrowLeft size={16} /> Retour
        </button>
      </div>

      <header className={styles.header}>
        <div className={styles.titleSection}>
          <h1>Mon Budget Formation</h1>
          <p>Suivez vos allocations annuelles et vos récompenses d'expertise.</p>
        </div>
        <div className={styles.fiscalYear}>
          <Calendar size={16} />
          <span>Année Fiscale 2026</span>
        </div>
      </header>

      <section className={styles.kpiGrid}>
        {/* PERSONAL ALLOCATION */}
        <div className={styles.card}>
          <div className={`${styles.iconBox} ${styles.blue}`}>
            <Wallet size={24} />
          </div>
          <div className={styles.cardInfo}>
            <span className={styles.label}>Budget Restant</span>
            <span className={styles.value}>{remainingBudget.toLocaleString()} DT</span>
          </div>
          <div className={styles.cardFooter}>
            <TrendingUp size={14} />
            <span>sur {annualBudget.toLocaleString()} DT</span>
          </div>
        </div>

        {/* SPENT */}
        <div className={styles.card}>
          <div className={`${styles.iconBox} ${styles.teal}`}>
            <CheckCircle size={24} />
          </div>
          <div className={styles.cardInfo}>
            <span className={styles.label}>Budget Consommé</span>
            <span className={styles.value}>{spentBudget.toLocaleString()} DT</span>
          </div>
          <div className={styles.progressWrapper}>
            <div className={styles.progressBar}>
              <div className={styles.fill} style={{ width: `${consumptionRate}%` }} />
            </div>
            <span className={styles.progressText}>{consumptionRate}%</span>
          </div>
        </div>

        {/* REWARD WALLET */}
        <div className={styles.card}>
          <div className={`${styles.iconBox} ${styles.gold}`}>
            <Gift size={24} />
          </div>
          <div className={styles.cardInfo}>
            <span className={styles.label}>Portefeuille Récompenses</span>
            <span className={styles.value}>{rewardWallet.toLocaleString()} DT</span>
          </div>
          <div className={styles.cardFooter}>
            <Star size={14} />
            <span>Gain expertise (10%)</span>
          </div>
        </div>
      </section>

      <div className={styles.mainGrid}>
        {/* HISTORY */}
        <div className={styles.tableSection}>
          <div className={styles.sectionHeader}>
            <Clock size={20} />
            <h2>Historique des Consommations</h2>
          </div>
          <div className={styles.tableContainer}>
            <table className={styles.table}>
              <thead>
                <tr>
                  <th>Formation</th>
                  <th>Date Validation</th>
                  <th>Coût</th>
                  <th>Récompense</th>
                </tr>
              </thead>
              <tbody>
                {myDemandes.length === 0 ? (
                  <tr>
                    <td colSpan={4} className={styles.empty}>Aucune dépense enregistrée cette année.</td>
                  </tr>
                ) : (
                  myDemandes.map(d => (
                    <tr key={d.Id}>
                      <td className={styles.formationCell}>{d.FormationTitre}</td>
                      <td>{d.DateApprobationRH ? new Date(d.DateApprobationRH).toLocaleDateString() : '-'}</td>
                      <td className={styles.amount}>{d.BudgetDemande?.toLocaleString()} DT</td>
                      <td className={styles.reward}>+{(d.BudgetDemande! * 0.1).toFixed(0)} DT</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* DEPT CONTEXT */}
        <aside className={styles.aside}>
          <div className={styles.asideCard}>
            <div className={styles.asideHeader}>
              <Zap size={20} color="#4318FF" />
              <h3>Contexte Départemental</h3>
            </div>
            <div className={styles.deptInfo}>
              <span className={styles.deptName}>{employeeData?.Departement}</span>
              <div className={styles.deptStats}>
                <div className={styles.statRow}>
                  <span>Statut Global</span>
                  <span className={styles.statusOk}>Sain</span>
                </div>
                {deptBudget && (
                  <div className={styles.statRow}>
                    <span>Consommation Dept.</span>
                    <span>{Math.round((deptBudget.Spent / deptBudget.AnnualBudget) * 100)}%</span>
                  </div>
                )}
              </div>
            </div>
            <div className={styles.tip}>
              <Info size={16} />
              <p>Chaque formation validée par les RH vous rapporte 10% de sa valeur en budget virtuel pour vos projets personnels.</p>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}
