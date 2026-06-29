import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { DemandeService, IDemande } from '../../../../shared/services/DemandeService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import styles from './ValidationDemandes.module.scss';
import { 
  Clock, 
  Search, 
  CheckCircle, 
  XCircle, 
  Eye, 
  User, 
  Calendar, 
  BookOpen,
  Filter
} from 'lucide-react';

export default function ValidationDemandes(): JSX.Element {
  const [demandes, setDemandes] = useState<IDemande[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [managerId, setManagerId] = useState<number | null>(null);
  const { initialized, userProfile } = useContext(SharePointContext);

  const loadPendingDemandes = async () => {
    if (!initialized) return;
    try {
      setLoading(true);
      // Récupérer le profil employé pour avoir l'ID manager
      if (userProfile?.Email) {
        const emp = await EmployeService.getEmployeByEmail(userProfile.Email);
        if (emp?.Id) setManagerId(emp.Id);
      }
      // On récupère toutes les demandes avec le statut 'Soumise' (En attente manager)
      const data = await DemandeService.getDemandesPendingManager();
      setDemandes(data || []);
    } catch (err) {
      console.error('Erreur chargement demandes validation:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPendingDemandes();
  }, [initialized, userProfile]);

  const handleApprove = async (id: number) => {
    if (!managerId) {
      alert("Erreur: Profil manager non trouvé. Impossible de valider.");
      return;
    }
    try {
      setLoading(true);
      await DemandeService.approveDemandeManager(id, managerId, "Approuvé via vue Validation");
      setDemandes(prev => prev.filter(d => d.Id !== id));
      alert("✅ Demande approuvée avec succès !");
    } catch (err) {
      console.error('Erreur approbation:', err);
      alert("Erreur lors de l'approbation.");
    } finally {
      setLoading(false);
    }
  };

  const handleReject = async (id: number) => {
    if (!managerId) return;
    const raison = window.prompt("Raison du refus :");
    if (raison === null) return;

    try {
      setLoading(true);
      await DemandeService.rejectDemandeManager(id, managerId, raison || "Refusé via vue Validation");
      setDemandes(prev => prev.filter(d => d.Id !== id));
      alert("✅ Demande rejetée.");
    } catch (err) {
      console.error('Erreur refus:', err);
      alert("Erreur lors du refus.");
    } finally {
      setLoading(false);
    }
  };

  const filtered = demandes.filter(d => 
    (d.FormationTitre || '').toLowerCase().includes(searchTerm.toLowerCase()) ||
    (d.EmployeNom || '').toLowerCase().includes(searchTerm.toLowerCase()) ||
    (d.Title || '').toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) {
    return (
      <div className={styles.center}>
        <div className={styles.spinner}></div>
        <p>Récupération des demandes en attente...</p>
      </div>
    );
  }

  return (
    <div className={styles.validationView}>
      <header className={styles.viewHeader}>
        <div className={styles.titleSection}>
          <Clock size={24} className={styles.iconBlue} />
          <h2>Demandes en attente manager</h2>
          <span className={styles.badgeCount}>{demandes.length}</span>
        </div>
        
        <div className={styles.searchBox}>
          <Search size={18} />
          <input 
            type="text" 
            placeholder="Rechercher par employé ou formation..." 
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
      </header>

      <div className={styles.tableContainer}>
        <table className={styles.table}>
          <thead>
            <tr>
              <th>Employé</th>
              <th>Formation</th>
              <th>Date Souhaitée</th>
              <th>Statut</th>
              <th>Priorité</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {filtered.length === 0 ? (
              <tr>
                <td colSpan={6} className={styles.empty}>
                  <Filter size={40} style={{ opacity: 0.2, marginBottom: '10px' }} />
                  <p>Aucune demande "En attente manager" trouvée.</p>
                </td>
              </tr>
            ) : (
              filtered.map(d => (
                <tr key={d.Id}>
                  <td className={styles.userCell}>
                    <div className={styles.avatar}><User size={14} /></div>
                    <span>{d.EmployeNom || 'Inconnu'}</span>
                  </td>
                  <td>
                    <div className={styles.formationCell}>
                      <BookOpen size={14} />
                      {d.FormationTitre}
                    </div>
                  </td>
                  <td>
                    <div className={styles.dateCell}>
                      <Calendar size={14} />
                      {d.DateSouhaitee ? new Date(d.DateSouhaitee).toLocaleDateString() : 'Non précisée'}
                    </div>
                  </td>
                  <td>
                    <span className={styles.statusBadge}>En attente manager</span>
                  </td>
                  <td>
                    <span className={`${styles.priority} ${d.Priorite === 'Haute' ? styles.high : styles.normal}`}>
                      {d.Priorite || 'Normale'}
                    </span>
                  </td>
                  <td>
                    <div className={styles.actions}>
                      <button className={styles.btnView} title="Voir détails"><Eye size={16} /></button>
                      <button 
                        className={styles.btnApprove} 
                        title="Approuver"
                        onClick={() => handleApprove(d.Id || 0)}
                        disabled={loading}
                      >
                        <CheckCircle size={16} />
                      </button>
                      <button 
                        className={styles.btnReject} 
                        title="Refuser"
                        onClick={() => handleReject(d.Id || 0)}
                        disabled={loading}
                      >
                        <XCircle size={16} />
                      </button>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
