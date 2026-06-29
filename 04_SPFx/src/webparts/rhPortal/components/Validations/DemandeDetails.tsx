import * as React from 'react';
import { IDemande } from '../../../../shared/services/DemandeService';
import { BudgetService, IBudget } from '../../../../shared/services/BudgetService';
import { useState, useEffect } from 'react';
import { X, Calendar, User, FileText, Briefcase, CreditCard, Clock, Activity, AlertTriangle, LayoutDashboard, CheckCircle } from 'lucide-react';
import styles from './ValidationsTab.module.scss';

interface IDemandeDetailsProps {
  demande: IDemande;
  onClose: () => void;
  onNavigateToBudget?: () => void;
}

export default function DemandeDetails({ demande, onClose, onNavigateToBudget }: IDemandeDetailsProps): JSX.Element {
  const [budget, setBudget] = useState<IBudget | null>(null);
  const [budgetLoading, setBudgetLoading] = useState(true);

  useEffect(() => {
    const loadBudget = async () => {
      if (!demande.Departement) {
        setBudgetLoading(false);
        return;
      }
      try {
        setBudgetLoading(true);
        const budgetData = await BudgetService.getBudgetByDepartmentName(demande.Departement);
        setBudget(budgetData);
      } catch (err) {
        console.warn('⚠️ Impossible de charger le budget du département:', err);
        setBudget(null);
      } finally {
        setBudgetLoading(false);
      }
    };
    void loadBudget();
  }, [demande.Departement]);

  const budgetRemaining = budget ? (budget.AnnualBudget || 0) - (budget.Spent || 0) : 0;
  const budgetRequested = demande.BudgetDemande || 0;
  const canAfford = budgetRemaining >= budgetRequested;

  return (
    <div className={styles.modalOverlay} onClick={onClose}>
      <div className={styles.modalContent} style={{ maxWidth: '800px', width: '90%' }} onClick={e => e.stopPropagation()}>
        <div className={styles.modalHeader}>
          <h3>
            {demande.Projet === 'Module' ? 'Proposition de Module : ' : 
             demande.Projet === 'Poste' ? 'Ouverture de Poste : ' : 
             'Détails de la demande : '}
            {demande.FormationTitre || demande.Title}
          </h3>
          <button onClick={onClose} className={styles.closeBtn}><X size={20} /></button>
        </div>
        
        <div className={styles.modalBody} style={{ padding: '32px' }}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '32px' }}>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
               <h4 style={{ color: '#1B2559', fontSize: '16px', fontWeight: 800, borderBottom: '1px solid #E0E5F2', paddingBottom: '12px' }}>Informations Relatives</h4>
               
               <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
                  <div style={{ padding: '10px', background: '#F4F7FE', borderRadius: '12px', color: '#4318FF' }}><User size={18} /></div>
                  <div>
                    <div style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 600 }}>
                      {demande.Projet === 'Module' || demande.Projet === 'Poste' ? 'Proposé par (Manager)' : 'Requérant (Employé)'}
                    </div>
                    <div style={{ fontSize: '15px', color: '#1B2559', fontWeight: 700 }}>{demande.EmployeNom || 'Non spécifié'}</div>
                  </div>
               </div>

               <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
                  <div style={{ padding: '10px', background: '#F4F7FE', borderRadius: '12px', color: '#4318FF' }}><Briefcase size={18} /></div>
                  <div>
                    <div style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 600 }}>Manager Approbateur</div>
                    <div style={{ fontSize: '15px', color: '#1B2559', fontWeight: 700 }}>{demande.ManagerNom || 'Non spécifié'}</div>
                  </div>
               </div>

               <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
                  <div style={{ padding: '10px', background: '#Ffeeef', borderRadius: '12px', color: '#EE5D50' }}><Calendar size={18} /></div>
                  <div>
                    <div style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 600 }}>Mois Souhaité</div>
                    <div style={{ fontSize: '15px', color: '#1B2559', fontWeight: 700 }}>{demande.DateSoumission ? new Date(demande.DateSoumission).toLocaleDateString('fr-FR', {month: 'long', year: 'numeric'}) : 'Non spécifié'}</div>
                  </div>
               </div>

               <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
                  <div style={{ padding: '10px', background: '#E6FAF5', borderRadius: '12px', color: '#05CD99' }}><CreditCard size={18} /></div>
                  <div>
                    <div style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 600 }}>Budget Estimé</div>
                    <div style={{ fontSize: '15px', color: '#1B2559', fontWeight: 700 }}>{demande.BudgetDemande ? `${demande.BudgetDemande} DT` : 'Non spécifié'}</div>
                  </div>
               </div>

                {/* Budget Disponible Department */}
                {budget && !budgetLoading && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', padding: '16px', background: '#F4F7FE', borderRadius: '16px', border: '1px solid #E0E5F2' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <div style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 600 }}>Budget {demande.Departement}</div>
                      <div style={{ fontSize: '12px', fontWeight: 700, color: canAfford ? '#05CD99' : '#EE5D50' }}>
                        {Math.round(((budget.Spent || 0) / (budget.AnnualBudget || 1)) * 100)}% Consommé
                      </div>
                    </div>
                    
                    {/* Progress Bar */}
                    <div style={{ width: '100%', height: '8px', background: '#E0E5F2', borderRadius: '4px', overflow: 'hidden' }}>
                      <div style={{ 
                        width: `${Math.min(100, ((budget.Spent || 0) / (budget.AnnualBudget || 1)) * 100)}%`, 
                        height: '100%', 
                        background: ((budget.Spent || 0) / (budget.AnnualBudget || 1)) > 0.9 ? '#EE5D50' : '#4318FF',
                        transition: 'width 1s ease-in-out'
                      }} />
                    </div>

                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', color: '#707EAE' }}>
                      <span>Utilisé: {budget.Spent || 0} DT</span>
                      <span>Total: {budget.AnnualBudget || 0} DT</span>
                    </div>

                    <div style={{ 
                      marginTop: '8px',
                      padding: '10px', 
                      background: canAfford ? '#E6FAF5' : '#FEE9E7', 
                      borderRadius: '12px', 
                      display: 'flex',
                      alignItems: 'center',
                      gap: '10px'
                    }}>
                      {canAfford ? <CheckCircle size={16} color="#05CD99" /> : <AlertTriangle size={16} color="#EE5D50" />}
                      <div style={{ fontSize: '13px', fontWeight: 700, color: canAfford ? '#05CD99' : '#EE5D50' }}>
                        {canAfford ? `Solde suffisant (${budgetRemaining} DT restants)` : `Budget insuffisant (${budgetRemaining} DT restants)`}
                      </div>
                    </div>

                    <button 
                      onClick={() => {
                         onClose();
                         if (onNavigateToBudget) onNavigateToBudget();
                      }}
                      style={{
                        background: 'white',
                        border: '1px solid #4318FF',
                        color: '#4318FF',
                        padding: '8px',
                        borderRadius: '10px',
                        fontSize: '12px',
                        fontWeight: 700,
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        gap: '8px',
                        marginTop: '4px',
                        boxShadow: '0 2px 4px rgba(67, 24, 255, 0.05)'
                      }}>
                      <LayoutDashboard size={14} /> Voir Analyse Complète
                    </button>
                  </div>
                )}
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
               <h4 style={{ color: '#1B2559', fontSize: '16px', fontWeight: 800, borderBottom: '1px solid #E0E5F2', paddingBottom: '12px' }}>Détails de la Formation</h4>
               
               <div style={{ padding: '16px', background: '#F4F7FE', borderRadius: '16px' }}>
                 <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px', color: '#1B2559', fontWeight: 700 }}>
                   <FileText size={16} /> 
                   {demande.Projet === 'Module' || demande.Projet === 'Poste' ? 'Description détaillée' : 'Justification'}
                 </div>
                 <p style={{ color: '#707EAE', fontSize: '13px', lineHeight: 1.5, margin: 0 }}>
                   {demande.Justification || 'Aucune information fournie.'}
                 </p>
               </div>

               {demande.CommentaireManager && (
                 <div style={{ padding: '16px', background: '#FFF8EC', borderRadius: '16px' }}>
                   <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px', color: '#8A5A00', fontWeight: 700 }}><Activity size={16} /> Avis du Manager</div>
                   <p style={{ color: '#8A5A00', fontSize: '13px', lineHeight: 1.5, margin: 0, opacity: 0.8 }}>
                     {demande.CommentaireManager}
                   </p>
                 </div>
               )}

               <div style={{ display: 'flex', gap: '16px' }}>
                 <div style={{ flex: 1, padding: '16px', border: '1px solid #E0E5F2', borderRadius: '16px' }}>
                   <div style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '6px' }}><Clock size={14}/> Date SOUMISSION</div>
                   <div style={{ fontSize: '14px', color: '#1B2559', fontWeight: 700, marginTop: '4px' }}>
                     {demande.DateSoumission ? new Date(demande.DateSoumission).toLocaleDateString('fr-FR') : 'N/A'}
                   </div>
                 </div>
                 
                 <div style={{ flex: 1, padding: '16px', background: '#1B2559', borderRadius: '16px', color: 'white' }}>
                   <div style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '6px' }}><Activity size={14}/> STATUT ACTUEL</div>
                   <div style={{ fontSize: '14px', fontWeight: 700, marginTop: '4px' }}>
                     {demande.Status}
                   </div>
                 </div>
               </div>

            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
