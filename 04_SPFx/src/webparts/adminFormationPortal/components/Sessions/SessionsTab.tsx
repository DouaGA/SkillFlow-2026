// @ts-nocheck
/**
 * SessionsTab - Version BeeExpert Premium pour le Portail Admin
 */
import * as React from 'react';
import { useState, useMemo, useEffect, useContext } from 'react';
import { useSharePointData } from '../../../../shared/hooks/useSharePointData';
import { SessionService } from '../../../../shared/services/SessionService';
import { FormationService } from '../../../../shared/services/FormationService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { PnPService } from '../../../../shared/services/PnPService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import SessionList from './SessionList';
import SessionForm from './SessionForm';
import { 
  Plus, 
  Search, 
  RefreshCw, 
  Calendar, 
  Download,
  AlertCircle
} from 'lucide-react';
import { type ISession, type IFormation, type IEmploye } from '../../../../shared/types';
import styles from './SessionsTab.module.scss';

export default function SessionsTab(): JSX.Element {
  const { initialized } = useContext(SharePointContext);
  const { refreshData } = useSharePointData(null);
  
  const [sessions, setSessions] = useState<ISession[]>([]);
  const [formations, setFormations] = useState<IFormation[]>([]);
  const [formateurs, setFormateurs] = useState<IEmploye[]>([]);
  
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('All');
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [selectedSession, setSelectedSession] = useState<ISession | null>(null);

  const statuses = ['All', 'Programmée', 'Planifiée', 'Terminée', 'Annulée'];

  const loadData = async () => {
    if (!initialized) return;
    try {
      setLoading(true);

      // TEMPORARY SCHEMA LOGGER FOR DEBUGGING
      try {
        const sp = PnPService.getSP();
        if (sp) {
          const fields = await sp.web.lists.getByTitle('Sessions').fields.select('InternalName', 'TypeAsString')();
          console.error('📋 [DEBUG] SESSIONS LIST SCHEMA:', JSON.stringify(fields, null, 2));
        }
      } catch (schemaErr) {
        console.error('❌ [DEBUG] Failed to log schema:', schemaErr);
      }
      const [allSessions, allFormations, allEmployes] = await Promise.all([
        SessionService.getAllSessions(false), // Get ALL even cancelled/refused for admin
        FormationService.getAll(),
        EmployeService.getAll()
      ]);
      
      setSessions(allSessions);
      setFormations(allFormations);
      setFormateurs(allEmployes); 
    } catch (err) {
      console.error("❌ Error loading admin sessions data:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData();
  }, [initialized]);

  const filteredSessions = useMemo(() => {
    return sessions.filter(s => {
      const title = s.FormationTitre || s.Title || '';
      const matchesSearch = title.toLowerCase().includes(searchTerm.toLowerCase()) || 
                           (s.Salle || '').toLowerCase().includes(searchTerm.toLowerCase());
      
      let matchesStatus = statusFilter === 'All';
      if (statusFilter === 'Programmée') {
        matchesStatus = s.Statut === 'Programmée' || s.Statut === 'Proposée';
      } else if (statusFilter === 'Planifiée') {
        matchesStatus = s.Statut === 'Planifiée' || s.Statut === 'Confirmée';
      } else if (statusFilter === 'Terminée') {
        matchesStatus = s.Statut === 'Terminée' || s.Statut === 'Completed' || s.Statut === 'Complétée';
      } else if (statusFilter === 'Annulée') {
        matchesStatus = s.Statut === 'Annulée' || s.Statut === 'Refusée';
      }

      return matchesSearch && matchesStatus;
    });
  }, [sessions, searchTerm, statusFilter]);

  const handleEdit = (session: ISession): void => {
    setSelectedSession(session);
    setIsFormOpen(true);
  };

  const handleCreate = (): void => {
    setSelectedSession(null);
    setIsFormOpen(true);
  };

  const handleSave = async (data: ISession): Promise<void> => {
    try {
      if (selectedSession?.Id) {
        await SessionService.updateSession(selectedSession.Id, data);
      } else {
        await SessionService.createSession(data);
      }
      setIsFormOpen(false);
      void loadData();
      refreshData();
    } catch (err) {
      console.error("❌ Error saving session:", err);
      // RE-THROW so SessionForm can display the error to the user
      throw err;
    }
  };

  const handleDelete = async (id: number): Promise<void> => {
    if (window.confirm('Êtes-vous sûr de vouloir supprimer cette session ? Tous les participants seront désinscrits.')) {
      try {
        await SessionService.deleteSession(id);
        void loadData();
      } catch (err) {
        console.error("❌ Error deleting session:", err);
      }
    }
  };

  return (
    <div className={styles.tabContainer}>
      {/* Header Section Premium */}
      <div className={styles.header}>
        <div>
          <h2 className={styles.pageTitle} style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
             <Calendar size={28} color="#4318FF" /> 
             Planning des sessions
          </h2>
          <p style={{ margin: '4px 0 0 0', color: '#707EAE', fontSize: '14px', fontWeight: 500 }}>
             {sessions.length} sessions actives dans le calendrier SkillFlow
          </p>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <button 
            onClick={() => void loadData()} 
            className={styles.chip}
            style={{ padding: '12px' }}
            title="Rafraîchir"
          >
            <RefreshCw size={20} className={loading ? 'animate-spin' : ''} />
          </button>
          
          <button 
            onClick={handleCreate} 
            className={styles.createBtn}
          >
            <Plus size={20} />
            Programmer une session
          </button>
        </div>
      </div>

      {/* Modern Search & Filter Bar */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '24px', marginBottom: '32px', alignItems: 'center' }}>
        <div className={styles.searchWrapper}>
          <Search size={18} className={styles.searchIcon} />
          <input 
            type="text" 
            className={styles.searchInput}
            placeholder="Rechercher par module, salle ou formateur..." 
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
        
        <div className={styles.filterChips}>
          <span style={{ fontSize: '13px', fontWeight: 700, color: '#A3AED0', marginRight: '8px', textTransform: 'uppercase' }}>Filtres:</span>
          {statuses.map(s => (
            <button
              key={s}
              className={`${styles.chip} ${statusFilter === s ? styles.active : ''}`}
              onClick={() => setStatusFilter(s)}
            >
              {s === 'All' ? 'Toutes' : s}
            </button>
          ))}
          
          <button 
            className={styles.chip}
            style={{ marginLeft: 'auto', borderStyle: 'dashed' }}
          >
            <Download size={16} />
            Exporter CSV
          </button>
        </div>
      </div>

      {loading && sessions.length === 0 ? (
        <div style={{ padding: '100px', textAlign: 'center', color: '#A3AED0' }}>
           <RefreshCw size={40} className="animate-spin" style={{ marginBottom: '16px', color: '#4318FF', opacity: 0.5 }} />
           <p style={{ fontWeight: 600 }}>Synchronisation du calendrier en cours...</p>
        </div>
      ) : (
        <SessionList 
          sessions={filteredSessions} 
          onEdit={handleEdit} 
          onDelete={handleDelete}
        />
      )}

      {isFormOpen && (
        <SessionForm 
          session={selectedSession}
          formations={formations}
          formateurs={formateurs}
          onSave={handleSave}
          onCancel={() => setIsFormOpen(false)}
        />
      )}
    </div>
  );
}

