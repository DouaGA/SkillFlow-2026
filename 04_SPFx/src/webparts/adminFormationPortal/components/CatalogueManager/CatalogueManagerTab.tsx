// @ts-nocheck
/**
 * CatalogueManagerTab - Gestionnaire du catalogue de formations (BeeExpert Premium)
 */
import * as React from 'react';
import { useState, useMemo } from 'react';
import { useSharePointData } from '../../../../shared/hooks/useSharePointData';
import FormationList from './FormationList';
import FormationForm from './FormationForm';
import { Plus, Search, RefreshCw, BookOpen, CheckCircle } from 'lucide-react';
import { type IFormation } from '../../../../shared/types';
import { FormationService } from '../../../../shared/services/FormationService';
import styles from './CatalogueManagerTab.module.scss';

export default function CatalogueManagerTab(): JSX.Element {
  const { formations, loading, error, addFormation, updateFormation, deleteFormation, refreshData } = useSharePointData(null);
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [selectedFormation, setSelectedFormation] = useState<IFormation | undefined>(undefined);
  const [searchTerm, setSearchTerm] = useState('');
  const [niveauFilter, setNiveauFilter] = useState('All');

  const niveaux = ['All', 'Débutant', 'Intermédiaire', 'Avancé', 'Expert'];

  const filteredFormations = useMemo(() => {
    return formations.filter(f => {
      const matchesSearch = f.Title?.toLowerCase().includes(searchTerm.toLowerCase()) || 
                           f.Code?.toLowerCase().includes(searchTerm.toLowerCase());
      const matchesNiveau = niveauFilter === 'All' || f.Niveau === niveauFilter;
      return matchesSearch && matchesNiveau;
    });
  }, [formations, searchTerm, niveauFilter]);

  const handleCreate = (): void => {
    setSelectedFormation(undefined);
    setIsFormOpen(true);
  };

  const handleEdit = (formation: IFormation): void => {
    setSelectedFormation(formation);
    setIsFormOpen(true);
  };

  const handleSave = async (data: IFormation): Promise<void> => {
    try {
      if (selectedFormation?.Id) {
        await updateFormation(selectedFormation.Id, data);
      } else {
        await addFormation(data);
      }
      setIsFormOpen(false);
    } catch (err) {
      console.error("Error saving formation:", err);
    }
  };

  const handleDelete = async (id: number): Promise<void> => {
    if (window.confirm('Êtes-vous sûr de vouloir supprimer cette formation du catalogue ?')) {
      try {
        await deleteFormation(id);
      } catch (err) {
        console.error("Error deleting formation:", err);
      }
    }
  };

  const handleApprove = async (id: number): Promise<void> => {
    try {
      if (window.confirm('Voulez-vous approuver et publier cette formation ?')) {
        await FormationService.approvePropositionAdmin(id);
        alert('Formation approuvée et publiée au catalogue !');
        refreshData();
      }
    } catch (err) {
      console.error("Error approving formation:", err);
    }
  };

  return (
    <div className={styles.tabContainer}>
      {/* Tab Header Premium */}
      <div className={styles.header}>
        <div>
          <h2 className={styles.pageTitle} style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <BookOpen size={28} color="#F5A623" /> 
            Catalogue des formations
          </h2>
          <p style={{ margin: '4px 0 0 0', color: '#707EAE', fontSize: '14px', fontWeight: 500 }}>
            {formations.length} modules rattachés au référentiel SkillFlow
          </p>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <button 
            onClick={() => refreshData()} 
            className={styles.chip}
            style={{ padding: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}
            title="Rafraîchir"
          >
            <RefreshCw size={20} className={loading ? 'animate-spin' : ''} />
          </button>
          
          <button 
            onClick={handleCreate} 
            className={styles.createBtn}
          >
            <Plus size={20} />
            Nouvelle formation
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
            placeholder="Rechercher par titre, code ou domaine..." 
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
        
        <div className={styles.filterChips}>
          <span style={{ fontSize: '13px', fontWeight: 700, color: '#A3AED0', marginRight: '8px', textTransform: 'uppercase' }}>Niveaux:</span>
          {niveaux.map(n => (
            <button
              key={n}
              className={`${styles.chip} ${niveauFilter === n ? styles.active : ''}`}
              onClick={() => setNiveauFilter(n)}
            >
              {n === 'All' ? 'Tous' : n}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div style={{ backgroundColor: '#fef2f2', border: '1px solid #fee2e2', color: '#dc2626', padding: '16px', borderRadius: '16px', marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '12px' }}>
          <AlertCircle size={20} />
          <span style={{ fontWeight: 600 }}>{error}</span>
        </div>
      )}

      {loading && formations.length === 0 ? (
        <div style={{ padding: '100px', textAlign: 'center', color: '#A3AED0' }}>
          <RefreshCw size={40} className="animate-spin" style={{ marginBottom: '16px', opacity: 0.5 }} />
          <p style={{ fontWeight: 600, fontSize: '16px' }}>Synchronisation du catalogue en cours...</p>
        </div>
      ) : (
        <FormationList 
          formations={filteredFormations} 
          onEdit={handleEdit} 
          onDelete={handleDelete}
          onApprove={handleApprove}
        />
      )}

      {isFormOpen && (
        <FormationForm 
          formation={selectedFormation}
          onSave={handleSave}
          onCancel={() => setIsFormOpen(false)}
        />
      )}
    </div>
  );
}

