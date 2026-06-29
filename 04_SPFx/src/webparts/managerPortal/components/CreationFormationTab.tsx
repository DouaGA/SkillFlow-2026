import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { 
  FormationService, 
  EmployeService, 
  ApprobationService,
  PosteService,
  DemandeService
} from '../../../shared/services/index';
import { SharePointContext } from '../../../shared/context/SharePointContext';
import styles from './CreationFormationTab.module.scss';
import { 
  Check,
  Loader2,
  Briefcase,
  GraduationCap,
  Info,
  ArrowLeft
} from 'lucide-react';
import { usePortalFlow } from '../../../shared/context/PortalFlowContext';
import { IFormation } from '../../../shared/services/FormationService';
import { IPoste } from '../../../shared/services/PosteService';
import { PnPService } from '../../../shared/services/PnPService';

type CreationMode = 'FORMATION' | 'POSTE';

export default function CreationFormationTab({ context }: { context: any }): JSX.Element {
  const [mode, setMode] = useState<CreationMode>('FORMATION');
  const [loading, setLoading] = useState(false);
  const [initializedData, setInitializedData] = useState(false);
  const { popView, viewData } = usePortalFlow();
  
  // States pour Formations
  const [formFormation, setFormFormation] = useState({
    titre: '',
    description: '',
    duree: 3,
    prix: 1000,
    niveau: 'Intermédiaire',
    domaine: 'Technique'
  });
  const [formations, setFormations] = useState<IFormation[]>([]);

  // States pour Postes
  const [formPoste, setFormPoste] = useState({
    titre: '',
    description: '',
    niveau: 'Confirmé',
    skills: '',
    salaire: 'À négocier'
  });
  const [postes, setPostes] = useState<IPoste[]>([]);
  const [_pendingProposals, setPendingProposals] = useState<any[]>([]);

  const { initialized } = useContext(SharePointContext);

  useEffect(() => {
    if (initialized) {
      void loadAllData();
    }
  }, [initialized]);

  // Pré-remplissage si on vient de l'historique (Mode Modification)
  useEffect(() => {
    if (viewData?.editMode && viewData.item) {
      const item = viewData.item;
      const sourceList = item.SourceList || '';

      if (item.Projet === 'Poste') {
        setMode('POSTE');
        setFormPoste({
          titre: item.FormationTitre || item.Title || '',
          description: item.CommentaireManager || item.Description || '',
          niveau: item.Niveau || 'Intermédiaire',
          skills: item.SkillsRequis || '',
          salaire: item.Salaire || 'À négocier'
        });
      } else {
        setMode('FORMATION');
        // Pour CatalogueFormations, les champs sont directement sur l'item
        const isCatalogue = sourceList === 'CatalogueFormations';
        setFormFormation({
          titre: item.FormationTitre || item.Title || '',
          description: item.CommentaireManager || (isCatalogue ? item.Description : '') || '',
          duree: item.DureeJours || item.Duree || 3,
          prix: item.BudgetDemande || item.Prix || 1000,
          niveau: item.Niveau || 'Intermédiaire',
          domaine: item.Domaine || 'Technique'
        });
      }
    }
  }, [viewData]);


  const loadAllData = async () => {
    try {
      setInitializedData(false);
      
      // Load formations with independent error handling
      let fData: IFormation[] = [];
      try { fData = await FormationService.getAll(false); }
      catch (e) { console.error('Error loading formations:', e); }

      // Load postes with independent error handling
      let pData: IPoste[] = [];
      try { pData = await PosteService.getAllPostes(); } 
      catch (e) { console.error('Error loading postes:', e); }

      // Load pending proposals for this manager
      let activeProps: any[] = [];
      try {
        const userEmail = context.pageContext.user.email || context.pageContext.user.loginName;
        const user = await EmployeService.getEmployeByEmail(userEmail);
        if (user && user.Id) {
          activeProps = await ApprobationService.getActiveProposalsByManager(user.Id);
        }
      } catch (e) {
        console.error('Error loading pending proposals:', e);
      }

      setFormations(fData || []);
      setPostes(pData || []);
      setPendingProposals(activeProps || []);
    } catch (e) {
      console.error('General error in loadAllData:', e);
    } finally {
      setInitializedData(true);
    }
  };

  const handleCreateFormation = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setLoading(true);

      if (viewData?.editMode && viewData.item) {
        const item = viewData.item;
        const sourceList = item.SourceList || '';

        if (sourceList === 'CatalogueFormations') {
          // Mise à jour directe dans CatalogueFormations
          await FormationService.update(item.Id, {
            Title: formFormation.titre,
            Description: formFormation.description,
            DureeJours: formFormation.duree,
            Prix: formFormation.prix,
            Niveau: formFormation.niveau,
            Domaine: formFormation.domaine
          });
        } else if (sourceList === 'DemandesFormation') {
          await DemandeService.updateDemande(item.Id, {
            Title: formFormation.titre,
            FormationTitre: formFormation.titre,
            Justification: formFormation.description,
            BudgetDemande: formFormation.prix,
          });
        } else {
          // Source = liste Approbations — on met à jour l'approbation + la formation liée
          // (ApprobationService n'a pas de méthode update, on passe par PnPService directement)
          await PnPService.updateListItem('Approbations', item.Id, {
            Title: `[MODULE PROPOSÉ] ${formFormation.titre}`,
            FormationTitre: formFormation.titre,
            CommentaireManager: formFormation.description,
            BudgetDemande: formFormation.prix,
            Domaine: formFormation.domaine
          });
          // Mise à jour de la formation dans CatalogueFormations si liée
          if (item.FormationId && item.FormationId > 0) {
            await FormationService.update(item.FormationId, {
              Title: formFormation.titre,
              Description: formFormation.description,
              DureeJours: formFormation.duree,
              Prix: formFormation.prix,
              Niveau: formFormation.niveau,
              Domaine: formFormation.domaine
            });
          }
        }

        alert('🎉 Proposition mise à jour avec succès !');
        popView();
      } else {
        // CREATION MODE
        const userEmail = context.pageContext.user.email || context.pageContext.user.loginName;
        const user = await EmployeService.getEmployeByEmail(userEmail);
        const success = await ApprobationService.proposerNouveauModule({
          Title: formFormation.titre,
          Description: formFormation.description,
          DureeJours: formFormation.duree,
          Prix: formFormation.prix,
          Niveau: formFormation.niveau,
          Domaine: formFormation.domaine,
          Code: `MOD-${Math.floor(Math.random() * 9000) + 1000}`,
          PlacesDisponibles: 20
        }, user?.Id || 0, user?.Title || 'Manager');

        if (success) {
          alert('🎉 Proposition de module envoyée avec succès !');
          setFormFormation({ titre: '', description: '', duree: 3, prix: 1000, niveau: 'Intermédiaire', domaine: 'Technique' });
          await loadAllData();
        }
      }
    } catch (err) {
      console.error(err);
      alert('❌ Erreur lors de la mise à jour.');
    } finally {
      setLoading(false);
    }
  };


  const handleCreatePoste = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setLoading(true);
      const userEmail = context.pageContext.user.email || context.pageContext.user.loginName;
      const user = await EmployeService.getEmployeByEmail(userEmail);
      
      if (viewData?.editMode && viewData.item) {
        const item = viewData.item;
        
        await ApprobationService.updateApprobation(item.Id, {
          Title: `[POSTE PROPOSÉ] ${formPoste.titre}`,
          FormationTitre: formPoste.titre,
          CommentaireManager: formPoste.description,
          Priorite: formPoste.niveau as any
        });
        
        if (item.FormationId) {
          await PosteService.updatePoste(item.FormationId, {
            Title: formPoste.titre,
            Description: formPoste.description,
            Niveau: formPoste.niveau,
            SkillsRequis: formPoste.skills,
            Salaire: formPoste.salaire
          } as any);
        }
        
        alert('🚀 Proposition de poste mise à jour avec succès !');
        popView();
      } else {
        const success = await ApprobationService.proposerNouveauPoste({
          Title: formPoste.titre,
          Description: formPoste.description,
          Niveau: formPoste.niveau,
          SkillsRequis: formPoste.skills,
          Salaire: formPoste.salaire,
          DepartmentId: user?.DepartementId || 0
        }, user?.Id || 0, user?.Title || 'Manager');

        if (success) {
          alert('🚀 Proposition de nouveau poste envoyée à la RH !');
          setFormPoste({ titre: '', description: '', niveau: 'Confirmé', skills: '', salaire: 'À négocier' });
          await loadAllData();
        }
      }
    } catch (err) {
      console.error(err);
      alert('❌ Erreur lors de la proposition.');
    } finally {
      setLoading(false);
    }
  };


  if (!initialized || !initializedData) {
    return (
      <div className={styles.loaderWrapper}>
        <Loader2 className={styles.spin} size={48} />
        <p>Initialisation du portail de création...</p>
      </div>
    );
  }

  return (
    <div className={styles.wrapper}>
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

      <header className={styles.header}>
        <div className={styles.titleGroup}>
          <div className={styles.iconBox}>
            {mode === 'FORMATION' ? <GraduationCap size={28} /> : <Briefcase size={28} />}
          </div>
          <div>
            <h2>{mode === 'FORMATION' ? 'Conception de Formation' : 'Ouverture de Poste'}</h2>
            <p>Proposez de nouvelles ressources pour dynamiser le département</p>
          </div>
        </div>

        <div className={styles.modeSwitcher}>
          <button 
            className={`${styles.switchBtn} ${mode === 'FORMATION' ? styles.active : ''}`}
            onClick={() => setMode('FORMATION')}
          >
            <GraduationCap size={16} /> Module
          </button>
          <button 
            className={`${styles.switchBtn} ${mode === 'POSTE' ? styles.active : ''}`}
            onClick={() => setMode('POSTE')}
          >
            <Briefcase size={16} /> Poste
          </button>
        </div>
      </header>

      <div className={styles.mainGrid}>
        {/* Formulaire */}
        <div className={styles.formSection}>
          <div className={styles.card}>
            <div className={styles.cardHeader}>
              <Info size={18} />
              <span>Détails de la proposition</span>
            </div>
            
            {mode === 'FORMATION' ? (
              <form onSubmit={handleCreateFormation} className={styles.form}>
                <div className={styles.inputGroup}>
                  <label>Titre du module</label>
                  <input 
                    value={formFormation.titre} 
                    onChange={e => setFormFormation({...formFormation, titre: e.target.value})}
                    placeholder="ex: Masterclass React Architecture"
                    required
                  />
                </div>
                <div className={styles.textAreaGroup}>
                  <label>Objectifs & Description</label>
                  <textarea 
                    value={formFormation.description}
                    onChange={e => setFormFormation({...formFormation, description: e.target.value})}
                    placeholder="Qu'est-ce que ce module va apporter à l'équipe ?"
                  />
                </div>
                <div className={styles.row}>
                  <div className={styles.inputGroup}>
                    <label>Durée (jours)</label>
                    <input type="number" value={formFormation.duree} onChange={e => setFormFormation({...formFormation, duree: parseInt(e.target.value)})} />
                  </div>
                  <div className={styles.inputGroup}>
                    <label>Coût estimé (DT)</label>
                    <input type="number" value={formFormation.prix} onChange={e => setFormFormation({...formFormation, prix: parseInt(e.target.value)})} />
                  </div>
                </div>
                <div className={styles.row}>
                  <div className={styles.inputGroup}>
                    <label>Domaine</label>
                    <select value={formFormation.domaine} onChange={e => setFormFormation({...formFormation, domaine: e.target.value})}>
                      <option>Technique</option>
                      <option>Management</option>
                      <option>Soft Skills</option>
                    </select>
                  </div>
                  <div className={styles.inputGroup}>
                    <label>Niveau</label>
                    <select value={formFormation.niveau} onChange={e => setFormFormation({...formFormation, niveau: e.target.value})}>
                      <option>Débutant</option>
                      <option>Intermédiaire</option>
                      <option>Avancé</option>
                    </select>
                  </div>
                </div>
                <button type="submit" disabled={loading} className={styles.submitBtn}>
                  {loading ? <Loader2 className={styles.spin} size={20} /> : <Check size={20} />}
                  Soumettre l'étude RH
                </button>
              </form>
            ) : (
              <form onSubmit={handleCreatePoste} className={styles.form}>
                <div className={styles.inputGroup}>
                  <label>Intitulé du Poste</label>
                  <input 
                    value={formPoste.titre} 
                    onChange={e => setFormPoste({...formPoste, titre: e.target.value})}
                    placeholder="ex: Développeur Fullstack Senior"
                    required
                  />
                </div>
                <div className={styles.textAreaGroup}>
                  <label>Missions & Responsabilités</label>
                  <textarea 
                    value={formPoste.description}
                    onChange={e => setFormPoste({...formPoste, description: e.target.value})}
                    placeholder="Quelles seront les missions principales ?"
                  />
                </div>
                <div className={styles.inputGroup}>
                  <label>Compétences Clés (Skills)</label>
                  <input 
                    value={formPoste.skills} 
                    onChange={e => setFormPoste({...formPoste, skills: e.target.value})}
                    placeholder="ex: React, Node.js, AWS, Agile"
                  />
                </div>
                <div className={styles.row}>
                  <div className={styles.inputGroup}>
                    <label>Niveau / Séniorité</label>
                    <select value={formPoste.niveau} onChange={e => setFormPoste({...formPoste, niveau: e.target.value})}>
                      <option>Junior</option>
                      <option>Confirmé</option>
                      <option>Senior</option>
                      <option>Lead</option>
                    </select>
                  </div>
                  <div className={styles.inputGroup}>
                    <label>Fourchette Salariale</label>
                    <input 
                      value={formPoste.salaire} 
                      onChange={e => setFormPoste({...formPoste, salaire: e.target.value})}
                      placeholder="ex: 3500 - 4500 DT"
                    />
                  </div>
                </div>
                <button type="submit" disabled={loading} className={styles.submitBtn}>
                  {loading ? <Loader2 className={styles.spin} size={20} /> : <Briefcase size={20} />}
                  Proposer l'ouverture poste
                </button>
              </form>
            )}
          </div>
        </div>

        {/* Liste des existants (Catalogue) */}
        <div className={styles.listSection}>
          <div className={styles.card}>
            <div className={styles.listHeader}>
              <span>Catalogue Collaboratif</span>
              <span className={styles.count}>
                {mode === 'FORMATION' 
                  ? formations.filter(f => f.Actif === true).length 
                  : postes.filter(p => p.Actif === true).length}
              </span>
            </div>
            
            <div className={styles.scrollArea}>
              {mode === 'FORMATION' ? (
                formations
                  .filter(f => f.Actif === true)
                  .map(f => (
                    <div key={f.Id} className={styles.listItem}>
                      <div className={styles.itemInfo}>
                        <span className={styles.itemTitle}>{f.Title}</span>
                        <span className={styles.itemSub}>{f.Domaine} • {f.Niveau}</span>
                      </div>
                      <div className={styles.itemMeta}>
                        <span className={styles.price}>{f.Prix} DT</span>
                        <span className={styles.activeBadge}>Actif</span>
                      </div>
                    </div>
                  ))
              ) : (
                postes
                  .filter(p => p.Actif === true)
                  .map(p => (
                    <div key={p.Id} className={styles.listItem}>
                      <div className={styles.itemInfo}>
                        <span className={styles.itemTitle}>{p.Title}</span>
                        <span className={styles.itemSub}>{p.Niveau} • {p.Salaire}</span>
                      </div>
                      <div className={styles.itemMeta}>
                        <span className={styles.activeBadge}>Actif</span>
                      </div>
                    </div>
                  ))
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}


