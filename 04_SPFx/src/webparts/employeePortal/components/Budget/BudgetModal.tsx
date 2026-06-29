import * as React from 'react';
import { useState, useEffect, useMemo } from 'react';
import { DemandeService, IDemande } from '../../../../shared/services/DemandeService';
import { IEmploye } from '../../../../shared/services/EmployeService';
import styles from './BudgetTab.module.scss';
import { 
  Wallet, 
  Gift, 
  Clock, 
  X,
  CheckCircle,
  Loader2,
  Info
} from 'lucide-react';

interface IBudgetModalProps {
  employeeData: IEmploye | null;
  onClose: () => void;
}

export default function BudgetModal({ employeeData, onClose }: IBudgetModalProps): JSX.Element {
  const [loading, setLoading] = useState(true);
  const [myDemandes, setMyDemandes] = useState<IDemande[]>([]);

  useEffect(() => {
    const loadData = async () => {
      if (!employeeData) return;
      
      try {
        setLoading(true);
        // 1. Get personal requests history using both ID (if available) and Email
        // This ensures we catch all demands even if IDs differ between lists
        const demandes = await DemandeService.getDemandesByEmploye(employeeData.Id || 0, employeeData.Email);
        setMyDemandes(demandes.filter(d => 
          d.Status === 'Acceptee' || 
          d.Status === 'Approuvee_RH' || 
          (d as any).Status === 'Validée RH'
        ));

        // 2. Get department context
        if (employeeData.Departement) {
          // Logique potentielle pour le département si besoin plus tard
        }
      } catch (err) {
        console.error('❌ Error loading modal budget data:', err);
      } finally {
        setLoading(false);
      }
    };

    void loadData();
  }, [employeeData]);

  // Deduplicate items
  const uniqueDemandes = useMemo(() => {
    const seen = new Set();
    return myDemandes.filter(d => {
      if (seen.has(d.Id)) return false;
      seen.add(d.Id);
      return true;
    });
  }, [myDemandes]);

  const annualBudget = employeeData?.BudgetAnnuel || 3000;
  const spentBudget = uniqueDemandes.reduce((sum, d) => sum + (d.BudgetDemande || 0), 0);
  const remainingBudget = Math.max(0, annualBudget - spentBudget);
  const rewardWallet = employeeData?.BudgetRecompense || 0;
  const consumptionRate = annualBudget > 0 ? Math.round((spentBudget / annualBudget) * 100) : 0;

  return (
    <div className={styles.modalOverlay}>
      <div className={styles.modalContent}>
        <div className={styles.modalHeader}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
             <Wallet size={24} color="#4318FF" />
             <h2 style={{ margin: 0, fontSize: '20px', fontWeight: 800 }}>Détails de mon Budget</h2>
          </div>
          <button onClick={onClose} className={styles.closeBtn}>
            <X size={20} />
          </button>
        </div>

        {loading ? (
          <div className={styles.modalLoading}>
            <Loader2 className={styles.spin} size={40} />
            <p>Chargement de vos données financières...</p>
          </div>
        ) : (
          <div className={styles.modalBody}>
            <div className={styles.kpiGrid}>
              <div className={styles.card}>
                <div className={`${styles.iconBox} ${styles.blue}`}>
                  <Wallet size={20} />
                </div>
                <div className={styles.cardInfo}>
                  <span className={styles.label}>Restant</span>
                  <span className={styles.value} style={{ fontSize: '18px' }}>{remainingBudget.toLocaleString()} DT</span>
                </div>
              </div>

              <div className={styles.card}>
                <div className={`${styles.iconBox} ${styles.teal}`}>
                  <CheckCircle size={20} />
                </div>
                <div className={styles.cardInfo}>
                  <span className={styles.label}>Consommé</span>
                  <span className={styles.value} style={{ fontSize: '18px' }}>{spentBudget.toLocaleString()} DT</span>
                </div>
                <div className={styles.progressBar} style={{ height: '4px', marginTop: '8px' }}>
                    <div className={styles.fill} style={{ width: `${consumptionRate}%` }} />
                </div>
              </div>

              <div className={styles.card}>
                <div className={`${styles.iconBox} ${styles.gold}`}>
                  <Gift size={20} />
                </div>
                <div className={styles.cardInfo}>
                  <span className={styles.label}>Récompenses</span>
                  <span className={styles.value} style={{ fontSize: '18px' }}>{rewardWallet.toLocaleString()} DT</span>
                </div>
              </div>
            </div>

            <div className={styles.tableSection}>
               <div className={styles.sectionHeader} style={{ marginBottom: '12px' }}>
                  <Clock size={18} />
                  <h3 style={{ margin: 0, fontSize: '16px' }}>Historique</h3>
               </div>
               <div className={styles.tableContainer} style={{ maxHeight: '250px' }}>
                  <table className={styles.table}>
                    <thead>
                      <tr>
                        <th>Formation</th>
                        <th>Coût</th>
                        <th>Gain</th>
                      </tr>
                    </thead>
                    <tbody>
                      {uniqueDemandes.length === 0 ? (
                        <tr>
                          <td colSpan={3} className={styles.empty}>Aucun historique.</td>
                        </tr>
                      ) : (
                        uniqueDemandes.map(d => (
                          <tr key={d.Id}>
                            <td className={styles.formationCell}>{d.FormationTitre}</td>
                            <td className={styles.amount}>{d.BudgetDemande?.toLocaleString()} DT</td>
                            <td className={styles.reward}>+{(d.BudgetDemande! * 0.1).toFixed(0)} DT</td>
                          </tr>
                        ))
                      )}
                    </tbody>
                  </table>
               </div>
            </div>

            <div className={styles.modalFooter}>
               <Info size={16} color="#A3AED0" />
               <p style={{ margin: 0, fontSize: '12px', color: '#A3AED0' }}>
                 Toutes vos formations validées par les RH génèrent 10% de récompenses.
               </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
