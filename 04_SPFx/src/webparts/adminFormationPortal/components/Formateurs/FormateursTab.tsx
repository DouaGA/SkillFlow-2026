// @ts-nocheck
/**
 * FormateursTab - Version Premium pour le Portail Admin
 */
import * as React from 'react';
import { useState, useEffect, useMemo, useContext } from 'react';
import { EmployeService, IEmploye } from '../../../../shared/services/EmployeService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import FormateurList from './FormateurList';
import FormateurForm from './FormateurForm';
import { 
  Plus, 
  Search, 
  RefreshCw, 
  Users, 
  Zap, 
  Filter,
  TrendingUp,
  Award,
  BookOpen,
  UserPlus,
  ArrowLeft
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import styles from './FormateursTab.module.scss';

export default function FormateursTab(): JSX.Element {
  const { initialized } = useContext(SharePointContext);
  const [formateurs, setFormateurs] = useState<IEmploye[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingFormateur, setEditingFormateur] = useState<IEmploye | undefined>(undefined);
  const [searchTerm, setSearchTerm] = useState('');
  const { popView } = usePortalFlow();

  const loadFormateurs = async (): Promise<void> => {
    if (!initialized) return;
    setLoading(true);
    try {
      // Pour cette démo, on récupère les employés qui ont un flag Formateur ou via le service dédié
      // On récupère les employés qui ont un flag Formateur, le rôle Formateur ou via le département
      const data = await EmployeService.getAll();
      setFormateurs(data.filter(e => 
        (e.Role === 'Formateur') || 
        (e.Poste?.toLowerCase().includes('formateur')) || 
        (e.Departement === 'Formation')
      ));
    } catch (err) {
      console.error("❌ Error loading formateurs:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadFormateurs();
  }, [initialized]);

  const filteredFormateurs = useMemo(() => {
    return formateurs.filter(f => 
      f.Title.toLowerCase().includes(searchTerm.toLowerCase()) || 
      (f.Email || '').toLowerCase().includes(searchTerm.toLowerCase())
    );
  }, [formateurs, searchTerm]);

  const stats = {
    total: formateurs.length,
    experts: formateurs.filter(f => (f.Competences?.length || 0) > 3).length,
    activeMissions: 12 // Mock value
  };

  return (
    <div className={styles.tabContainer}>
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
      {/* Header Section Premium */}
      <div className={styles.header}>
        <div>
          <h2 className={styles.pageTitle} style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
             <Users size={28} color="#4318FF" /> 
             Équipe des formateurs
          </h2>
          <p style={{ margin: '4px 0 0 0', color: '#707EAE', fontSize: '14px', fontWeight: 500 }}>
             Gérez les experts et consultants intervenant sur vos parcours pédagogiques
          </p>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <button 
            onClick={() => void loadFormateurs()} 
            className={styles.addBtn}
            style={{ backgroundColor: 'white', color: '#707EAE', border: '1px solid #E0E5F2' }}
          >
            <RefreshCw size={20} className={loading ? 'animate-spin' : ''} />
          </button>
          
          <button 
            onClick={() => { setEditingFormateur(undefined); setShowForm(true); }}
            className={styles.addBtn}
          >
            <UserPlus size={20} />
            Ajouter un expert
          </button>
        </div>
      </div>

      {/* Mini Stats BeeExpert */}
      <div className={styles.statsGrid}>
        <div className={styles.statMini}>
          <div className={styles.accentBar} style={{ backgroundColor: '#4318FF' }} />
          <div className={styles.iconBox} style={{ backgroundColor: 'rgba(67, 24, 255, 0.1)', color: '#4318FF' }}>
            <Users size={22} />
          </div>
          <div>
            <div className={styles.label}>Formateurs</div>
            <div className={styles.value}>{stats.total}</div>
          </div>
        </div>

        <div className={styles.statMini}>
          <div className={styles.accentBar} style={{ backgroundColor: '#05CD99' }} />
          <div className={styles.iconBox} style={{ backgroundColor: 'rgba(5, 205, 153, 0.1)', color: '#05CD99' }}>
            <Award size={22} />
          </div>
          <div>
            <div className={styles.label}>Niveau Expert</div>
            <div className={styles.value}>{stats.experts}</div>
          </div>
        </div>

        <div className={styles.statMini}>
          <div className={styles.accentBar} style={{ backgroundColor: '#F5A623' }} />
          <div className={styles.iconBox} style={{ backgroundColor: 'rgba(245, 166, 35, 0.1)', color: '#F5A623' }}>
            <BookOpen size={22} />
          </div>
          <div>
            <div className={styles.label}>Missions en cours</div>
            <div className={styles.value}>{stats.activeMissions}</div>
          </div>
        </div>
      </div>

      {/* Modern Search Wrapper */}
      <div style={{ display: 'flex', gap: '24px', marginBottom: '32px', alignItems: 'center' }}>
        <div className={styles.searchWrapper}>
          <Search size={18} className={styles.searchIcon} />
          <input 
            type="text" 
            className={styles.searchInput}
            placeholder="Rechercher par nom, spécialité ou email..." 
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
      </div>

      {loading && formateurs.length === 0 ? (
        <div style={{ padding: '80px', textAlign: 'center', color: '#A3AED0' }}>
           <RefreshCw size={40} className="animate-spin" style={{ marginBottom: '16px', color: '#4318FF', opacity: 0.5 }} />
           <p style={{ fontWeight: 600 }}>Collecte des profils experts...</p>
        </div>
      ) : (
        <FormateurList 
          formateurs={filteredFormateurs} 
          onEdit={(f) => { setEditingFormateur(f); setShowForm(true); }}
          onDelete={async (id) => {
            if (id && confirm('Voulez-vous vraiment retirer cet expert du registre ?')) {
              try {
                await EmployeService.deactivateEmploye(id);
                void loadFormateurs();
              } catch (err) {
                console.error("❌ Error deleting formateur:", err);
                alert("Erreur lors de la suppression.");
              }
            }
          }}
        />
      )}

      {showForm && (
        <FormateurForm 
          formateur={editingFormateur}
          onCancel={() => setShowForm(false)}
          onSave={async (data) => {
            try {
              if (editingFormateur?.Id) {
                await EmployeService.updateEmploye(editingFormateur.Id, data);
              } else {
                await EmployeService.createEmploye(data);
              }
              setShowForm(false);
              void loadFormateurs();
            } catch (err) {
              console.error("❌ Error saving formateur:", err);
              alert("Erreur lors de l'enregistrement.");
            }
          }}
        />
      )}
    </div>
  );
}
