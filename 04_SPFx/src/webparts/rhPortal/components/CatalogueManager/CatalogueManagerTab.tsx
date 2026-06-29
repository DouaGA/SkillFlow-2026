import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { FormationService, IFormation, SessionService, ApprobationService } from '../../../../shared/services';
import { AnalyticsService, IROIMetrics } from '../../../../shared/services/AnalyticsService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { MSGraphService } from '../../../../shared/services/MSGraphService';
import { PnPService } from '../../../../shared/services/PnPService';
import { 
  BarChart3, 
  TrendingUp, 
  BookOpen, 
  Calculator,
  Play,
  ArrowRight,
  Users,
  DollarSign,
  ArrowLeft
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import styles from './CatalogueManagerTab.module.scss';

export const CatalogueManagerTab: React.FC = () => {
  const [formations, setFormations] = useState<IFormation[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedFormation, setSelectedFormation] = useState<IFormation | null>(null);
  const [prediction, setPrediction] = useState<IROIMetrics | null>(null);
  const [view, setView] = useState<'catalogue' | 'proposals'>('catalogue');
  const [isProcessing, setIsProcessing] = useState(false);
  const { popView } = usePortalFlow();
  
  const { initialized } = useContext(SharePointContext);

  // States pour le modal de rejet
  const [rejectingId, setRejectingId] = useState<number | null>(null);
  const [rejectionComment, setRejectionComment] = useState('');
  const [showRejectModal, setShowRejectModal] = useState(false);

  const loadData = async (): Promise<void> => {
    try {
      setLoading(true);
      const data = await FormationService.getAll(false);
      setFormations(data || []);
    } catch (err) {
      console.error('Error loading formations:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (initialized) {
      void loadData();
    }
  }, [initialized]);

  const handlePredictROI = async (formation: IFormation): Promise<void> => {
    setSelectedFormation(formation);
    
    // Déterminer le département (Par défaut ou celui de la formation)
    const dept = formation.Domaine || 'Technique';
    const metrics = await AnalyticsService.calculateProjectedROI(formation, dept);
    
    setPrediction(metrics);
  };

  const handleLaunchSession = async (formation: IFormation): Promise<void> => {
    if (window.confirm(`Confirmez-vous le lancement d'une nouvelle session pour "${formation.Title}" ?`)) {
      try {
        setIsProcessing(true);
        console.log('🚀 [Catalogue] Launching session for:', formation.Title);
        
        await SessionService.createSession({
          Title: `Session: ${formation.Title}`,
          FormationId: formation.Id || 0,
          FormationTitre: formation.Title,
          FormateurId: 0,
          FormateurNom: 'A assigner',
          DateDebut: new Date(Date.now() + 14 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
          DateFin: new Date(Date.now() + 17 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
          HeureDebut: '09:00',
          HeureFin: '17:00',
          Salle: 'Salle Formation 1',
          PlacesMax: formation.PlacesDisponibles || 12,
          PlacesOccupees: 0,
          Statut: 'Planifiee'
        } as any);
        
        // Finaliser l'activation si c'était une proposition
        if ((formation.Statut as any) === 'valid' || (formation.Statut as any) === 'collect') {
          await FormationService.approvePropositionAdmin(formation.Id!);
        }
        
        alert('✅ Succès : Session créée et planifiée. Un formateur doit maintenant être assigné.');
        void loadData(); 
      } catch (err: any) {
        console.error('❌ Error launching session:', err);
        alert(`Erreur lors du lancement : ${err.message || 'Problème de connexion'}`);
      } finally {
        setIsProcessing(false);
      }
    }
  };

  const handleApproveRH = async (id: number): Promise<void> => {
    try {
      if (window.confirm('Voulez-vous valider cette proposition de formation et l\'ajouter au catalogue officiel ?')) {
        await FormationService.approvePropositionRH(id);
        alert('Proposition validée ! Elle est désormais disponible dans le catalogue officiel.');
        void loadData();
      }
    } catch (err) {
      console.error('Error approving proposition:', err);
    }
  };

  const handleReject = (id: number): void => {
    setRejectingId(id);
    setRejectionComment('');
    setShowRejectModal(true);
  };

  const submitRejection = async (): Promise<void> => {
    if (!rejectingId || !rejectionComment.trim()) {
      alert('Veuillez saisir un motif de rejet (obligatoire).');
      return;
    }
    
    try {
      setIsProcessing(true);
      
      // 1. Essayer de récupérer l'e-mail du manager depuis la liste Approbations
      let managerEmail = '';
      let managerNom = 'Manager';
      const approbation = await ApprobationService.getApprobationByFormationId(rejectingId);
      if (approbation) {
        managerEmail = approbation.ManagerEmail || '';
        managerNom = approbation.ManagerNom || 'Manager';
      }
      
      // Fallback: Si non trouvé, on tente de le récupérer via l'auteur (créateur) de la formation dans SharePoint
      if (!managerEmail) {
        try {
          const formationItem = await PnPService.getListItem<any>('CatalogueFormations', rejectingId, ['Id', 'Title', 'Author/EMail', 'Author/Title'], ['Author']);
          if (formationItem && formationItem.Author) {
            managerEmail = formationItem.Author.EMail || '';
            managerNom = formationItem.Author.Title || 'Manager';
          }
        } catch (err) {
          console.warn('Could not retrieve author of formation item:', err);
        }
      }
      
      const formation = formations.find(f => f.Id === rejectingId);
      const formationTitle = formation ? formation.Title : 'Formation proposée';

      // 2. Mettre à jour la proposition à "refuse" avec le MotifRejet
      await FormationService.rejectProposition(rejectingId, rejectionComment);
      
      // 3. Envoyer le mail au manager via Microsoft Graph API
      if (managerEmail) {
        const emailSubject = `SkillFlow - Rejet de la proposition : ${formationTitle}`;
        const emailBody = `
          <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #e0e0e0; border-radius: 8px;">
            <h2 style="color: #EE5D50; border-bottom: 2px solid #EE5D50; padding-bottom: 10px; margin-top: 0;">Proposition de formation refusée</h2>
            <p>Bonjour <strong>${managerNom}</strong>,</p>
            <p>Nous vous informons que votre proposition d'ajouter le module de formation <strong>"${formationTitle}"</strong> au catalogue officiel SkillFlow a été rejetée par le service des Ressources Humaines.</p>
            <div style="background-color: #f9f9f9; border-left: 4px solid #EE5D50; padding: 15px; margin: 20px 0; border-radius: 4px;">
              <strong style="color: #1b2559;">Motif du rejet (justification obligatoire) :</strong>
              <p style="margin-top: 8px; color: #707eae; font-style: italic; margin-bottom: 0;">"${rejectionComment}"</p>
            </div>
            <p style="color: #a3aed0; font-size: 11px; margin-top: 30px;">Ceci est un e-mail automatique envoyé par la plateforme SkillFlow.</p>
          </div>
        `;
        
        await MSGraphService.sendMail(managerEmail, emailSubject, emailBody);
      } else {
        console.warn('Manager email not found, skipping Outlook notification');
      }

      alert('✅ La proposition a été rejetée et un e-mail de notification a été envoyé au manager.');
      setShowRejectModal(false);
      setRejectingId(null);
      setRejectionComment('');
      void loadData();
    } catch (err: any) {
      console.error('Error rejecting proposition:', err);
      alert(`Erreur lors du rejet : ${err.message || 'Problème de connexion'}`);
    } finally {
      setIsProcessing(false);
    }
  };

  if (loading) return <div style={{ padding: 20 }}>Chargement du catalogue manager...</div>;

  const currentFormations = formations.filter(f => {
    const s = (f.Statut as any) || '';
    if (view === 'catalogue') {
      // Official catalogue: Actif=true AND not a pending/rejected proposal
      return f.Actif === true 
        && s !== 'collect' 
        && s !== 'valid'
        && s !== 'refuse'
        && s !== 'supprime'
        && s !== 'Proposee';
    } else {
      // Proposals: all items with a proposal-related status
      return s === 'collect' || s === 'valid' || s === 'Proposee' || s === 'Validee_RH';
    }
  });

  return (
    <div className={styles.catalogueManager}>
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

      <div className={styles.header}>
        <div className={styles.titleArea}>
          <h2>{view === 'catalogue' ? 'Catalogue Officiel' : 'Propositions Managers'}</h2>
          <p>Analysez l'impact stratégique avant de lancer vos sessions de formation.</p>
        </div>
        <div className={styles.filterTabs}>
          <button 
            onClick={() => setView('catalogue')}
            className={`${styles.filterBtn} ${view === 'catalogue' ? styles.activeFilter : ''}`}
            style={{ 
              backgroundColor: view === 'catalogue' ? '#E6640D' : 'rgba(0,0,0,0.05)',
              color: view === 'catalogue' ? 'white' : '#64748b'
            }}
          >
            Catalogue Actuel
          </button>
          <button 
            onClick={() => setView('proposals')}
            className={`${styles.filterBtn} ${view === 'proposals' ? styles.activeFilter : ''}`}
            style={{ 
              backgroundColor: view === 'proposals' ? '#05CD99' : 'rgba(0,0,0,0.05)',
              color: view === 'proposals' ? 'white' : '#64748b'
            }}
          >
            Propositions <span style={{ backgroundColor: '#EE5D50', color: 'white', borderRadius: '50%', padding: '0 6px', marginLeft: '5px', fontSize: '10px' }}>
              {formations.filter(f => { const s = (f.Statut as any) || ''; return s === 'collect' || s === 'Proposee' || s === 'Validee_RH'; }).length}
            </span>
          </button>
        </div>
      </div>

      <div className={styles.contentGrid}>
        <div className={styles.formationsList}>
          {currentFormations.map(f => (
            <div 
              key={f.Id} 
              className={`${styles.formationCard} ${selectedFormation?.Id === f.Id ? styles.active : ''}`}
              onClick={() => handlePredictROI(f)}
            >
              <div className={styles.cardHeader}>
                <div className={styles.badge}>{f.Domaine}</div>
                {(f.Statut as any) === 'Validee_RH' && <span style={{ fontSize: '10px', color: '#05CD99', fontWeight: 700, marginLeft: 10 }}>VALIDÉ RH ✓</span>}
                <h3>{f.Title}</h3>
              </div>
              <div className={styles.cardBody}>
                <div className={styles.priceRow}>
                  <DollarSign size={16} /> <span>{f.Prix?.toLocaleString()} DT</span>
                </div>
                <div className={styles.metaRow}>
                  <TrendingUp size={16} /> <span>{f.Niveau}</span>
                </div>
              </div>
              <div className={styles.cardActions}>
                {view === 'catalogue' ? (
                  <>
                    <button className={styles.predictBtn} onClick={(e) => { e.stopPropagation(); handlePredictROI(f); }}>
                      <BarChart3 size={16} /> ROI
                    </button>
                    <button className={styles.launchBtn} onClick={(e) => { e.stopPropagation(); handleLaunchSession(f); }}>
                      <Play size={16} /> Lancer
                    </button>
                  </>
                ) : (
                  <>
                    {((f.Statut as any) === 'Proposee' || (f.Statut as any) === 'collect') && (
                      <button 
                        onClick={(e) => { e.stopPropagation(); handleApproveRH(f.Id!); }}
                        style={{ flex: 1, padding: '8px', borderRadius: '8px', backgroundColor: '#05CD99', color: 'white', border: 'none', cursor: 'pointer', fontSize: '11px' }}
                      >
                        Valider RH
                      </button>
                    )}
                    <button 
                      onClick={(e) => { e.stopPropagation(); handleReject(f.Id!); }}
                      style={{ flex: 1, padding: '8px', borderRadius: '8px', backgroundColor: '#EE5D50', color: 'white', border: 'none', cursor: 'pointer', fontSize: '11px' }}
                    >
                      Rejeter
                    </button>
                  </>
                )}
              </div>
            </div>
          ))}
          {currentFormations.length === 0 && (
            <div style={{ padding: '40px', textAlign: 'center', color: '#64748b', background: 'white', borderRadius: 16 }}>
              <BookOpen size={48} style={{ opacity: 0.2, marginBottom: 15 }} />
              <p>Aucune formation trouvée dans cette catégorie.</p>
            </div>
          )}
        </div>

        <div className={styles.predictionPanel}>
          {prediction && selectedFormation ? (
            <div style={{ padding: '5px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '15px', marginBottom: '20px' }}>
                <Calculator size={24} color="#E6640D" />
                <h3 style={{ margin: 0, fontSize: 18 }}>ROI: {selectedFormation.Title}</h3>
              </div>
              
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', marginBottom: '25px' }}>
                <div style={{ padding: '15px', borderRadius: '15px', backgroundColor: 'rgba(5, 205, 153, 0.05)', border: '1px solid rgba(5, 205, 153, 0.1)' }}>
                  <div style={{ fontSize: '11px', color: '#a3aed0' }}>Valeur Ajoutée (Est.)</div>
                  <div style={{ fontSize: '18px', fontWeight: 700, color: '#05CD99' }}>+{prediction.roiDt} DT</div>
                </div>
                <div style={{ padding: '15px', borderRadius: '15px', backgroundColor: 'rgba(230, 100, 13, 0.05)', border: '1px solid rgba(230, 100, 13, 0.1)' }}>
                  <div style={{ fontSize: '11px', color: '#a3aed0' }}>Score Impact</div>
                  <div style={{ fontSize: '18px', fontWeight: 700, color: '#E6640D' }}>{prediction.impactScore}/10</div>
                </div>
              </div>

              <div style={{ marginBottom: '25px' }}>
                <h4 style={{ fontSize: '14px', marginBottom: '12px', color: '#1b2559' }}>Impact sur l'Équipe</h4>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', fontSize: '13px', color: '#707eae' }}>
                    <Users size={16} />
                    <span>Optimisation de la performance collective</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', fontSize: '13px', color: '#707eae' }}>
                    <TrendingUp size={16} />
                    <span>Réduction du Skill Gap technique</span>
                  </div>
                </div>
              </div>

              <button 
                className={styles.confirmLaunchBtn} 
                onClick={() => handleLaunchSession(selectedFormation)}
                disabled={isProcessing}
              >
                {isProcessing ? 'Traitement...' : 'Confirmer le lancement'} <ArrowRight size={18} />
              </button>
            </div>
          ) : (
            <div className={styles.placeholder}>
              <BookOpen size={48} />
              <p>Sélectionnez une formation pour analyser son ROI potentiel.</p>
            </div>
          )}
        </div>
      </div>

      {showRejectModal && (
        <div className={styles.modalOverlay}>
          <div className={styles.modalContent}>
            <h3>Justifier le refus (RH)</h3>
            <p>Veuillez saisir le motif du rejet de cette proposition. Ce motif sera enregistré et envoyé par e-mail Outlook au manager.</p>
            <textarea
              className={styles.rejectionTextarea}
              placeholder="Saisissez ici le motif obligatoire du refus (ex: budget insuffisant, doublon de formation...)"
              value={rejectionComment}
              onChange={(e) => setRejectionComment(e.target.value)}
              disabled={isProcessing}
            />
            <div className={styles.modalActions}>
              <button 
                className={styles.cancelBtn} 
                onClick={() => { setShowRejectModal(false); setRejectingId(null); setRejectionComment(''); }}
                disabled={isProcessing}
              >
                Annuler
              </button>
              <button 
                className={styles.submitBtn} 
                onClick={submitRejection}
                disabled={isProcessing || !rejectionComment.trim()}
              >
                {isProcessing ? 'Envoi...' : 'Confirmer le rejet'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default CatalogueManagerTab;