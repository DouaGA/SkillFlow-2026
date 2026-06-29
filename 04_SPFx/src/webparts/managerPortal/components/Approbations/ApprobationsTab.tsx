import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { DemandeService, IDemande } from '../../../../shared/services/DemandeService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import styles from './ApprobationsTab.module.scss';
import { 
  CheckCircle, 
  XCircle, 
  Clock, 
  User, 
  BookOpen, 
  TrendingUp,
  CreditCard,
  Calendar,
  Loader2
} from 'lucide-react';

interface IApprobationsTabProps {
  context: any;
}

export default function ApprobationsTab({ context }: IApprobationsTabProps): JSX.Element {
  const [demandes, setDemandes] = useState<IDemande[]>([]);
  const [loading, setLoading] = useState(true);
  const [managerId, setManagerId] = useState<number | null>(null);
  const { initialized } = useContext(SharePointContext);

  useEffect(() => {
    let isMounted = true;
    const loadManagerAndDemandes = async () => {
      if (!initialized) return;

      try {
        setLoading(true);
        const userEmail = context.pageContext.user.email || context.pageContext.user.loginName;
        
        const manager = await EmployeService.getEmployeByEmail(userEmail);
        if (isMounted) {
          if (manager && manager.Id) {
            setManagerId(manager.Id);
            const pending = await DemandeService.getDemandesPendingManager(manager.Id);
            setDemandes(pending || []);
          } else {
            console.warn('Manager non trouvé dans la liste Employes');
            setDemandes([]);
          }
        }
      } catch (err) {
        console.error('❌ Error loading manager/demandes:', err);
        if (isMounted) setDemandes([]);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    void loadManagerAndDemandes();
    return () => { isMounted = false; };
  }, [initialized, context]);

  const handleApprouver = async (id: number): Promise<void> => {
    if (!managerId) return;
    try {
      setLoading(true);
      await DemandeService.approveDemandeManager(id, managerId, "Approuvé par le manager");
      setDemandes(prev => prev.filter(d => d.Id !== id));
    } catch (err) {
      console.error('❌ Error approving request:', err);
      alert('Erreur lors de l\'approbation');
    } finally {
      setLoading(false);
    }
  };

  const handleRefuser = async (id: number): Promise<void> => {
    if (!managerId) return;
    const raison = window.prompt("Raison du refus :");
    if (raison === null) return;

    try {
      setLoading(true);
      await DemandeService.rejectDemandeManager(id, managerId, raison || "Refusé par le manager");
      setDemandes(prev => prev.filter(d => d.Id !== id));
    } catch (err) {
      console.error('❌ Error refusing request:', err);
      alert('Erreur lors du refus');
    } finally {
      setLoading(false);
    }
  };

  const getPriorityStyle = (priorite?: string) => {
    const p = (priorite || '').toLowerCase();
    if (p.includes('haute') || p.includes('high')) return { backgroundColor: '#FFEEED', color: '#EE5D50' };
    if (p.includes('moyen') || p.includes('medium')) return { backgroundColor: '#FFF9EC', color: '#FFB547' };
    return { backgroundColor: '#E6FFF5', color: '#01B574' };
  };

  if (!initialized || (loading && demandes.length === 0)) {
    return (
      <div className={styles.loading}>
        <Loader2 className={styles.spin} size={40} style={{ color: '#4318FF', marginBottom: '16px' }} />
        <p style={{ fontWeight: 800 }}>Récupération des demandes en attente...</p>
      </div>
    );
  }

  return (
    <div className={styles.wrapper}>
      <div className={styles.header}>
        <h2>
          <Clock size={28} color="#4318FF" /> 
          Demandes à valider
        </h2>
        <span className={styles.counter}>
          {demandes.length} en attente
        </span>
      </div>
      
      {demandes.length === 0 ? (
        <div className={styles.emptyState}>
          <div style={{ background: '#E6FFF5', padding: '24px', borderRadius: '50%', marginBottom: '10px' }}>
            <CheckCircle size={56} color="#01B574" style={{ opacity: 0.8 }} />
          </div>
          <h3>Tout est à jour !</h3>
          <p>Aucune demande de formation n'attend votre validation actuellement.</p>
        </div>
      ) : (
        <div className={styles.requestsGrid}>
          {demandes.map(demande => (
            <div key={demande.Id} className={styles.requestCard}>
              <div className={styles.cardHeader}>
                <div className={styles.formationInfo}>
                  <div className={styles.category}>
                    <BookOpen size={14} /> Formation demandée
                  </div>
                  <h3>{demande.FormationTitre}</h3>
                </div>
                <span className={styles.priorityBadge} style={getPriorityStyle(demande.Priorite)}>
                  {demande.Priorite || 'Normale'}
                </span>
              </div>

              <div className={styles.infoStrip}>
                <div className={styles.infoItem}>
                  <div className={styles.iconBox}><User size={18} /></div>
                  <div>
                    <span className={styles.textLabel}>Collaborateur</span>
                    <span className={styles.textValue}>{demande.EmployeNom}</span>
                  </div>
                </div>
                <div className={styles.infoItem}>
                  <div className={styles.iconBox}><Calendar size={18} /></div>
                  <div>
                    <span className={styles.textLabel}>Date demande</span>
                    <span className={styles.textValue}>
                      {demande.DateSoumission ? new Date(demande.DateSoumission).toLocaleDateString('fr-FR') : 'N/A'}
                    </span>
                  </div>
                </div>
                {demande.BudgetDemande !== undefined && (
                  <div className={styles.infoItem}>
                    <div className={styles.iconBox}><CreditCard size={18} /></div>
                    <div>
                      <span className={styles.textLabel}>Budget estimé</span>
                      <span className={styles.textValue} style={{ color: '#4318FF' }}>
                        {demande.BudgetDemande} DT
                      </span>
                    </div>
                  </div>
                )}
              </div>

              <div className={styles.justification}>
                <span className={styles.label}>Justification du collaborateur :</span>
                <p>&ldquo;{demande.Justification || 'Aucune justification fournie'}&rdquo;</p>
              </div>

              <div className={styles.actions}>
                <button
                  className={styles.btnRefuse}
                  onClick={() => handleRefuser(demande.Id || 0)}
                  disabled={loading}
                >
                  <XCircle size={18} /> Refuser
                </button>
                <button
                  className={styles.btnApprove}
                  onClick={() => handleApprouver(demande.Id || 0)}
                  disabled={loading}
                >
                  <TrendingUp size={18} /> Approuver la demande
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}


