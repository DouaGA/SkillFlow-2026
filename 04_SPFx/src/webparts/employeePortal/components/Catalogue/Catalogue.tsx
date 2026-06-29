import * as React from 'react';
import { useState, useMemo } from 'react';
import { ICatalogueProps } from './ICatalogueProps';
import SearchBar from './SearchBar';
import Filters from './Filters';
import FormationCard from './FormationCard';
import FormationDetails from './FormationDetails';
import { useSharePointData } from '@/shared/hooks';
import styles from './Catalogue.module.scss';
import { IFormation } from '../../../../shared/types';

export default function Catalogue({ onDemanderClick, userEmail }: ICatalogueProps): JSX.Element {
  const { formations, sessions, loadingFormations, errorFormations } = useSharePointData(null);
  
  const [searchTerm, setSearchTerm] = useState<string>('');
  const [selectedDomaine, setSelectedDomaine] = useState<string>('Tous');
  const [selectedNiveau, setSelectedNiveau] = useState<string>('Tous');
  const [selectedFormation, setSelectedFormation] = useState<IFormation | null>(null);
  const [showDetails, setShowDetails] = useState<boolean>(false);

  // Extraire les domaines et niveaux uniques pour les filtres
  const domaines = useMemo(() => {
    const d = Array.from(new Set(formations.map(f => f.Domaine).filter(Boolean)));
    return ['Tous', ...d];
  }, [formations]);

  const niveaux = useMemo(() => {
    const n = Array.from(new Set(formations.map(f => f.Niveau).filter(Boolean)));
    return ['Tous', ...n];
  }, [formations]);

  // Filtrage des formations avec PascalCase
  const filteredFormations = useMemo(() => {
    return formations.filter((f: IFormation) => {
      const matchesSearch = searchTerm === '' || 
        (f.Title || '').toLowerCase().includes(searchTerm.toLowerCase()) ||
        (f.Description || '').toLowerCase().includes(searchTerm.toLowerCase()) ||
        (f.Code || '').toLowerCase().includes(searchTerm.toLowerCase());
      
      const matchesDomaine = selectedDomaine === 'Tous' || f.Domaine === selectedDomaine;
      const matchesNiveau = selectedNiveau === 'Tous' || f.Niveau === selectedNiveau;
      
      return matchesSearch && matchesDomaine && matchesNiveau;
    });
  }, [formations, searchTerm, selectedDomaine, selectedNiveau]);

  const handleCardClick = (formation: IFormation): void => {
    setSelectedFormation(formation);
    setShowDetails(true);
  };

  if (loadingFormations && formations.length === 0) {
    return (
      <div className={styles.container}>
        <div style={{ textAlign: 'center', padding: '40px' }}>
          <div className="spinner">Chargement du catalogue...</div>
        </div>
      </div>
    );
  }

  if (errorFormations) {
    return (
      <div className={styles.container}>
        <div className="alert-danger" style={{ margin: '20px', padding: '15px', backgroundColor: '#fee2e2', color: '#b91c1c', borderRadius: '4px' }}>
          Erreur de chargement: {errorFormations.message}
        </div>
      </div>
    );
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h2 className={styles.title}>Catalogue des formations</h2>
        <span className={styles.resultsCount}>
          {filteredFormations.length} formation{filteredFormations.length > 1 ? 's' : ''} trouvée{filteredFormations.length > 1 ? 's' : ''}
        </span>
      </div>

      <SearchBar onSearch={setSearchTerm} />

      <div className={styles.filtersRow}>
        <Filters
          label="Domaine"
          options={domaines}
          selectedValue={selectedDomaine}
          onFilterChange={setSelectedDomaine}
        />
        <Filters
          label="Niveau"
          options={niveaux}
          selectedValue={selectedNiveau}
          onFilterChange={setSelectedNiveau}
        />
      </div>

      {filteredFormations.length === 0 ? (
        <div className={styles.emptyState}>
          <p>Aucune formation ne correspond à vos critères.</p>
          <button
            className={styles.resetButton}
            onClick={() => {
              setSearchTerm('');
              setSelectedDomaine('Tous');
              setSelectedNiveau('Tous');
            }}
          >
            Réinitialiser les filtres
          </button>
        </div>
      ) : (
        <div className={styles.grid}>
          {filteredFormations.map((f: IFormation) => {
            // Trouver une session active pour cette formation pour afficher le formateur
            const session = (sessions || []).find((s: any) => 
              s.FormationId === f.Id && 
              (s.Statut === 'Planifiée' || s.Statut === 'Programmée' || s.Statut === 'En cours')
            );
            
            return (
              <FormationCard
                key={f.Id}
                formation={f}
                formateurNom={session?.FormateurNom || 'Non assigné'}
                onClick={() => handleCardClick(f)}
              />
            );
          })}
        </div>
      )}

      {showDetails && selectedFormation && (
        <FormationDetails
          formation={selectedFormation}
          onClose={() => setShowDetails(false)}
          onDemander={onDemanderClick}
        />
      )}
    </div>
  );
}
