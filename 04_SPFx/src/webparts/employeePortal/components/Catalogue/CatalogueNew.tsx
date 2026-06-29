import * as React from 'react';
import { useState, useEffect, useMemo, useContext } from 'react';
import { FormationService, type IFormation } from '../../../../shared/services/FormationService';
import { DemandeService } from '../../../../shared/services/DemandeService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import FormationCard from './FormationCard';
import FormationDetails from './FormationDetails';
import EmptyState from '../../../../shared/components/EmptyState/EmptyState';
import {
  Search,
  RotateCcw,
  SearchX,
  Sparkles,
  ChevronRight,
  ArrowLeft
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import styles from './Catalogue.module.scss';

export default function CatalogueNew(): JSX.Element {
  const { initialized, userProfile } = useContext(SharePointContext);
  const [searchTerm, setSearchTerm] = useState<string>('');
  const [selectedDomaine, setSelectedDomaine] = useState<string>('Tous');
  const [selectedNiveau, setSelectedNiveau] = useState<string>('Tous');
  const [formations, setFormations] = useState<IFormation[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedFormation, setSelectedFormation] = useState<IFormation | null>(null);
  const { popView } = usePortalFlow();

  // Domaines uniques dynamiques depuis les formations
  const domaines = useMemo(() => {
    const d = new Set(formations.map(f => f.Domaine).filter(Boolean));
    return ['Tous', ...Array.from(d)];
  }, [formations]);



  useEffect(() => {
    const loadFormations = async () => {
      if (!initialized) return;
      try {
        setLoading(true);
        console.log('📚 Initialisation du catalogue SkillFlow...');
        const data = await FormationService.getAcceptedFormations();
        setFormations(data || []);
      } catch (err) {
        console.error('❌ Erreur catalogue:', err);
      } finally {
        setLoading(false);
      }
    };
    void loadFormations();
  }, [initialized]);

  const filteredFormations = useMemo(() => {
    return formations.filter(f => {
      const matchesSearch = searchTerm === '' ||
        f.Title.toLowerCase().includes(searchTerm.toLowerCase()) ||
        f.Code.toLowerCase().includes(searchTerm.toLowerCase());
      const matchesDomaine = selectedDomaine === 'Tous' || f.Domaine === selectedDomaine;
      const matchesNiveau = selectedNiveau === 'Tous' || f.Niveau === selectedNiveau;
      return matchesSearch && matchesDomaine && matchesNiveau;
    });
  }, [formations, searchTerm, selectedDomaine, selectedNiveau]);

  const recommendedFormations = useMemo(() => {
    // Top 4 formations as recommended
    return formations.slice(0, 4);
  }, [formations]);

  const resultsLabel = useMemo(() => {
    const count = filteredFormations.length;
    const plural = count !== 1;
    return `${count} résultat${plural ? 's' : ''} trouvé${plural ? 's' : ''}`;
  }, [filteredFormations]);

  const handleReset = () => {
    setSearchTerm('');
    setSelectedDomaine('Tous');
    setSelectedNiveau('Tous');
  };

  const handleFormationRequest = async (formationId: number) => {
    if (!userProfile?.Id) {
      alert('Profil utilisateur non disponible');
      return;
    }

    try {
      const formation = formations.find(f => f.Id === formationId);
      if (!formation) {
        alert('Formation non trouvée');
        return;
      }

      // 🔍 Tentative de récupération dans la liste "Employes" (pour avoir le manager, département, etc.)
      const currentUser = await EmployeService.getEmployeByEmail(userProfile.Email).catch(() => null);

      if (!currentUser?.Id) {
        console.warn(`[SkillFlow] Profil Employé introuvable pour ${userProfile.Email}. Utilisation du compte SharePoint par défaut.`);
      }

      await DemandeService.submitDemande({
        Title: `Demande - ${formation.Title}`,
        FormationId: formation.Id,
        FormationTitre: formation.Title,
        DateSouhaitee: new Date().toISOString().split('T')[0],
        DateSoumission: new Date().toISOString(),   // ← pour la règle des 24h
        Justification: `Demande de formation via Catalogue: ${formation.Title}`,
        EmployeId: (currentUser?.Id && currentUser.Id > 0) ? currentUser.Id : undefined,
        // EmployeNom n'existe PAS dans la liste SharePoint → supprimé
        EmployeEmail: userProfile.Email,
        ManagerId: (currentUser?.ManagerId && currentUser.ManagerId > 0) ? currentUser.ManagerId : undefined,
        ManagerNom: currentUser?.ManagerNom || 'Non assigné',
        ManagerEmail: (currentUser as any)?.ManagerEmail || '',
        Departement: currentUser?.Departement || 'Général',
        Priorite: 'Normale'
      });

      alert(`✓ Demande de formation "${formation.Title}" soumise avec succès!`);
      setSelectedFormation(null);
    } catch (err) {
      console.error('❌ Erreur soumission formation:', err);
      const errorMsg = err instanceof Error ? err.message : 'Erreur inconnue';
      alert(`Erreur lors de la soumission : ${errorMsg}. \nVérifiez que vous avez un profil complet dans SkillFlow.`);
    }
  };

  if (loading) {
    return (
      <div className={styles.loadingContainer}>
        <div className={styles.spinner}></div>
        <p>Synchronisation du catalogue SkillFlow...</p>
      </div>
    );
  }

  return (
    <div className={styles.catalogue} style={{ animation: 'fadeIn 0.5s ease-out' }}>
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
      {/* Header Hero with Search */}
      <div className={styles.headerHero}>
        <div className={styles.titleSection}>
          <h1><Sparkles size={32} color="#F5A623" /> Découvrir</h1>
          <p>Trouvez la formation idéale pour votre montée en compétences.</p>
        </div>
        <div className={styles.searchBarWrapper}>
          <Search size={22} className={styles.searchIcon} />
          <input
            type="text"
            aria-label="Rechercher des formations"
            placeholder="Titre, code, compétence..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className={styles.searchInput}
          />
        </div>
      </div>

      {/* Recommended Section (Only if no active search/filter) */}
      {searchTerm === '' && selectedDomaine === 'Tous' && selectedNiveau === 'Tous' && recommendedFormations.length > 0 && (
        <section className={styles.section} aria-label="Sélection recommandée">
          <div className={styles.sectionTitle}>
            <span>Formations recommandées pour vous</span>
            <div className={styles.viewAll}>Voir tout <ChevronRight size={16} /></div>
          </div>
          <div className={styles.recommendedGrid}>
            {recommendedFormations.map(f => (
              <FormationCard
                key={`rec-${f.Id}`}
                formation={f}
                onClick={() => setSelectedFormation(f)}
              />
            ))}
          </div>
        </section>
      )}

      {/* Filters Bar with Chips */}
      <div className={styles.sectionTitle}>
        <span>Les formations</span>
      </div>
      <div className={styles.filtersBar}>
        <div className={styles.filterGroups}>
          {domaines.map(d => (
            <button
              key={d}
              className={`${styles.filterBtn} ${selectedDomaine === d ? styles.activeFilter : ''}`}
              onClick={() => setSelectedDomaine(d)}
            >
              {d}
            </button>
          ))}

          <button className={styles.filterBtn} style={{ marginLeft: '12px', borderStyle: 'dashed' }} onClick={handleReset}>
            <RotateCcw size={14} style={{ marginRight: '6px' }} /> Réinitialiser
          </button>
        </div>

        <div className={styles.resultsCount}>
          {resultsLabel}
        </div>
      </div>

      {/* Grid Content */}
      {filteredFormations.length === 0 ? (
        <EmptyState
          icon={<SearchX size={48} />}
          title="Aucun résultat"
          description="Ajustez vos filtres pour trouver la formation idéale."
          action={{
            label: 'Réinitialiser les filtres',
            onClick: handleReset
          }}
        />
      ) : (
        <div className={styles.formationsGrid}>
          {filteredFormations.map(formation => (
            <FormationCard
              key={formation.Id}
              formation={formation}
              onClick={() => setSelectedFormation(formation)}
            />
          ))}
        </div>
      )}

      {/* Details View (Modal or Side Panel) */}
      {selectedFormation && (
        <FormationDetails
          formation={selectedFormation}
          onClose={() => setSelectedFormation(null)}
          onDemander={(formationId: number) => {
            handleFormationRequest(formationId);
          }}
        />
      )}
    </div>
  );
}

