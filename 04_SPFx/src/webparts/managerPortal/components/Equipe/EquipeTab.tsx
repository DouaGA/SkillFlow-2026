import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { 
  Users, 
  Search, 
  Target, 
  Zap, 
  TrendingUp, 
  ChevronDown, 
  ChevronUp, 
  X,
  Plus,
  Trash2,
  Settings,
  Briefcase,
  Loader2,
  AlertCircle
} from 'lucide-react';
import styles from './EquipeTab.module.scss';
import { EmployeService, EquipeService, ApprobationService, TalentMatrixService, NotificationService } from '../../../../shared/services/index';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import TalentDashboardTab from '../Talent/TalentDashboardTab';
import { IEquipe } from '../../../../shared/services/EquipeService';
import { IEmploye, ITalentMatrix } from '../../../../shared/services/index';

export default function EquipeTab(): JSX.Element {
  const [employes, setEmployes] = useState<IEmploye[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [departement, setDepartement] = useState<string>('');
  const [expandTalent, setExpandTalent] = useState(true);
  const [expandExpertise, setExpandExpertise] = useState(true);
  
  const [selectedEmploye, setSelectedEmploye] = useState<IEmploye | null>(null);
  const [showProposeModal, setShowProposeModal] = useState(false);
  const [proposeData, setProposeData] = useState({ titre: '', justification: '', priorite: 'Moyenne' });
  
  // States pour Équipes Projet
  const [projets, setProjets] = useState<IEquipe[]>([]);
  const [showTeamModal, setShowTeamModal] = useState(false);
  const [editingTeam, setEditingTeam] = useState<IEquipe | null>(null);
  const [teamForm, setTeamForm] = useState({ Title: '', Members: [] as string[], BudgetEquipe: 0 });
  const [tousLesEmployes, setTousLesEmployes] = useState<IEmploye[]>([]);

  const { initialized, userProfile: manager } = useContext(SharePointContext);

  useEffect(() => {
    let isMounted = true;
    const loadData = async () => {
      if (!initialized || !manager?.Id) return;
      
      try {
        setLoading(true);
        setDepartement(manager.Departement || '');
        
        const [teamMembers, teamProjects, allEmpList] = await Promise.all([
          EmployeService.getDirectReports(manager.Id, manager.Departement, manager.Email, manager.Title),
          EquipeService.getEquipesByManager(manager.Id),
          EmployeService.getAllEmployes()
        ]);
        
        if (isMounted) {
          setEmployes(teamMembers);
          setProjets(teamProjects);
          setTousLesEmployes(allEmpList);
        }
      } catch (err) {
        console.error('❌ Error loading equipe tab:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    void loadData();
    return () => { isMounted = false; };
  }, [initialized, manager]);

  const handlePropose = async () => {
    if (!selectedEmploye || !manager) return;
    try {
      setLoading(true);
      await ApprobationService.proposerFormation({
        Title: `Proposition: ${proposeData.titre}`,
        FormationTitre: proposeData.titre,
        EmployeId: selectedEmploye.Id || 0,
        EmployeNom: selectedEmploye.Title || '',
        EmployeEmail: selectedEmploye.Email || '',
        ManagerId: manager.Id,
        ManagerNom: manager.Title,
        Justification: proposeData.justification,
        Priorite: (proposeData.priorite === 'Moyenne' ? 'Normale' : proposeData.priorite) as any,
        BudgetDemande: 0,
        Domaine: selectedEmploye.Departement || manager.Departement || 'Général'
      });
      alert('✅ Proposition envoyée avec succès !');
      setShowProposeModal(false);
      setProposeData({ titre: '', justification: '', priorite: 'Moyenne' });
    } catch (e) {
      console.error('Error proposing formation:', e);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateOrUpdateTeam = async () => {
    if (!teamForm.Title || !manager?.Id) {
      alert('⚠️ Veuillez saisir un nom pour l\'équipe.');
      return;
    }
    
    try {
      setLoading(true);
      const membersStr = teamForm.Members.join(', ');
      
      if (editingTeam?.Id) {
        await EquipeService.updateEquipe(editingTeam.Id, { 
          ...editingTeam, 
          Title: teamForm.Title, 
          Members: membersStr,
          BudgetEquipe: teamForm.BudgetEquipe 
        });
      } else {
        await EquipeService.createEquipe({
          Title: teamForm.Title,
          ManagerId: manager.Id,
          Members: membersStr,
          BudgetEquipe: teamForm.BudgetEquipe,
          Actif: true
        });
      }
      
      // Envoi de notifications pour les nouveaux membres
      if (teamForm.Members.length > 0) {
        for (const email of teamForm.Members) {
          try {
            const wasMember = editingTeam?.Members?.split(',').map(m => m.trim()).includes(email) || false;
            if (!wasMember) {
              await NotificationService.queueNotification({
                Recipient: email,
                NotificationType: 'Email',
                Subject: `Affectation à l'équipe projet : ${teamForm.Title}`,
                Body: `Bonjour, votre manager ${manager.Title} vous a ajouté à l'équipe projet "${teamForm.Title}". Le budget alloué à l'équipe est de ${teamForm.BudgetEquipe} DT.`,
                RelatedEntity: 'Equipe',
                RelatedEntityID: editingTeam?.Id ? String(editingTeam.Id) : 'New'
              });
            }
          } catch (notifErr) {
            console.error('Notification error:', notifErr);
          }
        }
      }
      
      const teams = await EquipeService.getEquipesByManager(manager.Id);
      setProjets(teams);
      setShowTeamModal(false);
      setEditingTeam(null);
      setTeamForm({ Title: '', Members: [], BudgetEquipe: 0 });
      alert(editingTeam ? '✅ Équipe mise à jour avec succès !' : '✅ Équipe créée avec succès !');
    } catch (error) {
      console.error('Error saving team:', error);
      alert('❌ Erreur lors de l\'enregistrement de l\'équipe. Veuillez réessayer.');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteTeam = async (id: number) => {
    if (!window.confirm('Voulez-vous vraiment supprimer cette équipe projet ?')) return;
    try {
      setLoading(true);
      await EquipeService.deleteEquipe(id);
      setProjets(prev => prev.filter(p => p.Id !== id));
      alert('✅ Équipe supprimée avec succès !');
    } catch (error) {
      console.error('Error deleting team:', error);
      alert('❌ Erreur lors de la suppression de l\'équipe.');
    } finally {
      setLoading(false);
    }
  };

  const filteredEmployes = employes.filter(emp => 
    emp.Title.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (emp.Poste && emp.Poste.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  return (
    <div className={styles.wrapper}>
      <div className={styles.header}>
        <div>
          <h2>Ma Gestion d'Équipe</h2>
          <p className={styles.subTitle}>
            {departement ? `Département ${departement}` : 'Tableau de bord manager'} • {employes.length} collaborateurs
          </p>
        </div>
      </div>

      <TeamTrainingPlan />

      {/* GRID LAYOUT */}
      <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1.2fr) minmax(0, 0.8fr)', gap: '24px', alignItems: 'start' }}>
        
        {/* COLONNE GAUCHE: EFFECTIF & PROJETS */}
        <div>
          <div className={styles.statsGrid}>
            <div className={styles.statCard}>
              <div className={styles.iconBox}><Users size={24} /></div>
              <div>
                <span className={styles.label}>Effectif Direct</span>
                <span className={styles.value}>{employes.length}</span>
              </div>
            </div>
            <div className={styles.statCard}>
              <div className={styles.iconBox} style={{color: '#4318FF', background: '#F4F7FE'}}><Briefcase size={24} /></div>
              <div>
                <span className={styles.label}>Équipes Projet</span>
                <span className={styles.value}>{projets.length}</span>
              </div>
            </div>
          </div>

          <div style={{ position: 'relative', margin: '20px 0' }}>
            <Search size={18} style={{ position: 'absolute', left: '16px', top: '50%', transform: 'translateY(-50%)', color: '#A3AED0' }} />
            <input 
              type="text" 
              placeholder="Rechercher un collaborateur..." 
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{ padding: '12px 16px 12px 48px', borderRadius: '16px', border: '1px solid #E9EDF7', background: 'white', fontSize: '14px', width: '100%', fontWeight: 600, outline: 'none' }}
            />
          </div>

          {!initialized || (loading && employes.length === 0) ? (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '60px 0' }}>
              <Loader2 className={styles.spin} size={32} color="#4318FF" />
              <p style={{ marginTop: '12px', color: '#A3AED0', fontWeight: 600 }}>Chargement...</p>
            </div>
          ) : filteredEmployes.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '40px', background: 'white', borderRadius: '24px', border: '1px dashed #E2E8F0' }}>
              <p style={{ color: '#A3AED0' }}>Aucun collaborateur trouvé.</p>
            </div>
          ) : (
            <div className={styles.membersGrid}>
              {filteredEmployes.map(emp => (
                <div key={emp.Id} className={styles.memberCard}>
                  <div className={styles.memberTop}>
                    <div className={styles.avatar}>
                      {emp.Title.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)}
                    </div>
                    <div className={styles.memberInfo}>
                      <h3>{emp.Title}</h3>
                      <p>{emp.Poste || 'Collaborateur'}</p>
                    </div>
                  </div>
                  <button 
                    className={styles.btnAction}
                    onClick={() => {
                      setSelectedEmploye(emp);
                      setShowProposeModal(true);
                    }}
                  >
                    <Target size={14} /> Propose Formation
                  </button>
                </div>
              ))}
            </div>
          )}

          {/* PROJECT TEAMS SECTION */}
          <div style={{ marginTop: '40px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <Briefcase size={24} color="#4318FF" />
                <h3 style={{ margin: 0, color: '#1B2559', fontWeight: 800 }}>Mes Équipes Projet</h3>
              </div>
              <button 
                onClick={() => { setEditingTeam(null); setTeamForm({ Title: '', Members: [], BudgetEquipe: 0 }); setShowTeamModal(true); }}
                style={{ background: '#4318FF', color: 'white', border: 'none', padding: '8px 16px', borderRadius: '12px', fontWeight: 700, cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px' }}
              >
                <Plus size={16} /> Nouveau
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '20px' }}>
              {projets.map(p => {
                const membersCount = p.Members ? p.Members.split(',').map(m => m.trim()).filter(m => m !== '').length : 0;
                return (
                  <div key={p.Id} style={{ background: 'white', padding: '20px', borderRadius: '24px', border: '1px solid #F1F5F9', display: 'flex', flexDirection: 'column', gap: '12px', boxShadow: '0 4px 12px rgba(0,0,0,0.01)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                        <div style={{ width: '40px', height: '40px', background: '#F4F7FE', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#4318FF' }}>
                          <Users size={20} />
                        </div>
                        <div>
                          <div style={{ fontWeight: 800, color: '#1B2559', fontSize: '15px' }}>{p.Title}</div>
                          <div style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 600 }}>{membersCount} membre{membersCount > 1 ? 's' : ''}</div>
                        </div>
                      </div>
                      <div style={{ display: 'flex', gap: '4px' }}>
                        <button 
                          onClick={() => { 
                            setEditingTeam(p); 
                            setTeamForm({ 
                              Title: p.Title, 
                              Members: p.Members ? p.Members.split(',').map(m => m.trim()).filter(m => m !== '') : [], 
                              BudgetEquipe: p.BudgetEquipe || 0 
                            }); 
                            setShowTeamModal(true); 
                          }} 
                          style={{ background: 'none', border: 'none', color: '#A3AED0', cursor: 'pointer', padding: '6px' }}
                        >
                          <Settings size={16} />
                        </button>
                        <button onClick={() => p.Id && handleDeleteTeam(p.Id)} style={{ background: 'none', border: 'none', color: '#EE5D50', cursor: 'pointer', padding: '6px' }}><Trash2 size={16} /></button>
                      </div>
                    </div>
                    
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid #F4F7FE', paddingTop: '10px', fontSize: '13px', color: '#707EAE', fontWeight: 600 }}>
                      <span>Budget Équipe:</span>
                      <span style={{ color: '#4318FF', fontWeight: 800 }}>{(p.BudgetEquipe || 0).toLocaleString()} DT</span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* COLONNE DROITE: TALENTS & EXPERTISE */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          
          {/* MATRICE TALENT */}
          <div style={{ background: 'white', borderRadius: '24px', boxShadow: '0 10px 30px rgba(0,0,0,0.02)', overflow: 'hidden' }}>
            <button onClick={() => setExpandTalent(!expandTalent)} style={{ width: '100%', padding: '24px', background: 'transparent', border: 'none', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: expandTalent ? '1px solid #F4F7FE' : 'none' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <Zap size={20} color="#FF9C27" style={{ background: '#FFF9EC', padding: '8px', borderRadius: '10px' }} />
                <h3 style={{ margin: 0, color: '#1B2559', fontWeight: 800 }}>Analyse des Gaps</h3>
              </div>
              {expandTalent ? <ChevronUp size={20} color="#A3AED0" /> : <ChevronDown size={20} color="#A3AED0" />}
            </button>
            {expandTalent && <div style={{ padding: '16px' }}><TeamTalentMatrix employes={employes} departement={departement} /></div>}
          </div>

          {/* DASHBOARD TALENT */}
          <div style={{ background: 'white', borderRadius: '24px', boxShadow: '0 10px 30px rgba(0,0,0,0.02)', overflow: 'hidden' }}>
            <button onClick={() => setExpandExpertise(!expandExpertise)} style={{ width: '100%', padding: '24px', background: 'transparent', border: 'none', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: expandExpertise ? '1px solid #F4F7FE' : 'none' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <TrendingUp size={20} color="#4318FF" style={{ background: '#F0EDFF', padding: '8px', borderRadius: '10px' }} />
                <h3 style={{ margin: 0, color: '#1B2559', fontWeight: 800 }}>Expertise Détaillée</h3>
              </div>
              {expandExpertise ? <ChevronUp size={20} color="#A3AED0" /> : <ChevronDown size={20} color="#A3AED0" />}
            </button>
            {expandExpertise && <div style={{ padding: '20px' }}>
              <p style={{ fontSize: '12px', color: '#A3AED0', marginBottom: '16px', background: '#F8FAFE', padding: '10px', borderRadius: '10px' }}>
                <AlertCircle size={14} style={{ marginRight: '6px', verticalAlign: 'middle' }} />
                Cette section vous permet de piloter la montée en compétences via les <strong>Initiatives</strong> et la <strong>Matrice 9-Box</strong>.
              </p>
              <TalentDashboardTab context={null} />
            </div>}
          </div>
        </div>
      </div>

      {/* MODALS */}
      {showProposeModal && (
        <div className={styles.modalOverlay}>
          <div className={styles.modal}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h2>Proposer une formation</h2>
              <button style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: '#A3AED0' }} onClick={() => setShowProposeModal(false)}><X size={24} /></button>
            </div>
            <p style={{ color: '#707EAE', fontSize: '14px' }}>Pour : <strong>{selectedEmploye?.Title}</strong></p>
            <div className={styles.inputGroup}>
              <label>Titre</label>
              <input type="text" value={proposeData.titre} onChange={(e) => setProposeData({ ...proposeData, titre: e.target.value })} />
            </div>
            <div className={styles.inputGroup}>
              <label>Justification</label>
              <textarea value={proposeData.justification} onChange={(e) => setProposeData({ ...proposeData, justification: e.target.value })} rows={3} />
            </div>
            <div className={styles.modalActions}>
              <button className={styles.btnCancel} onClick={() => setShowProposeModal(false)}>Annuler</button>
              <button className={styles.btnSubmit} onClick={handlePropose}>Envoyer</button>
            </div>
          </div>
        </div>
      )}

      {showTeamModal && (
        <div className={styles.modalOverlay}>
          <div className={styles.modal}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h2>{editingTeam ? 'Modifier l\'équipe' : 'Créer un projet'}</h2>
              <button style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: '#A3AED0' }} onClick={() => setShowTeamModal(false)}><X size={24} /></button>
            </div>
            <div className={styles.inputGroup}>
              <label>Nom du projet / équipe</label>
              <input type="text" value={teamForm.Title} onChange={(e) => setTeamForm({ ...teamForm, Title: e.target.value })} />
            </div>
            
            <div className={styles.inputGroup}>
              <label>Budget de l'équipe (DT)</label>
              <input type="number" value={teamForm.BudgetEquipe} onChange={(e) => setTeamForm({ ...teamForm, BudgetEquipe: Number(e.target.value) })} />
            </div>

            <div className={styles.inputGroup}>
              <label style={{ display: 'block', marginBottom: '8px' }}>Membres de l'équipe</label>
              <div style={{ maxHeight: '180px', overflowY: 'auto', border: '1px solid #E9EDF7', borderRadius: '12px', padding: '12px', background: '#F8FAFE' }}>
                {tousLesEmployes.filter(emp => emp.Email !== manager?.Email).length === 0 ? (
                  <p style={{ margin: 0, fontSize: '12px', color: '#A3AED0' }}>Aucun collaborateur disponible</p>
                ) : (
                  tousLesEmployes
                    .filter(emp => emp.Email !== manager?.Email)
                    .map(emp => {
                      const isChecked = teamForm.Members.includes(emp.Email);
                      return (
                        <label key={emp.Id} style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '6px 0', fontSize: '14px', cursor: 'pointer', fontWeight: 600, color: '#1B2559' }}>
                          <input 
                            type="checkbox" 
                            checked={isChecked}
                            onChange={() => {
                              let newMembers = [...teamForm.Members];
                              if (isChecked) {
                                newMembers = newMembers.filter(m => m !== emp.Email);
                              } else {
                                newMembers.push(emp.Email);
                              }
                              setTeamForm({ ...teamForm, Members: newMembers });
                            }}
                          />
                          <span>{emp.Title} ({emp.Poste || 'Collaborateur'})</span>
                        </label>
                      );
                    })
                )}
              </div>
            </div>

            <div className={styles.modalActions}>
              <button className={styles.btnCancel} onClick={() => setShowTeamModal(false)}>Annuler</button>
              <button className={styles.btnSubmit} onClick={handleCreateOrUpdateTeam}>{editingTeam ? 'Mettre à jour' : 'Créer'}</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function TeamTrainingPlan(): JSX.Element {
  const [plans, setPlans] = React.useState<any[]>([]);
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    const loadPlans = async () => {
      try {
        const data = await ApprobationService.getValidatedTeamFormations();
        setPlans(data);
      } catch (err) {
        console.error('Error loading training plans:', err);
      } finally {
        setLoading(false);
      }
    };
    void loadPlans();
  }, []);

  if (loading || plans.length === 0) return <></>;

  return (
    <div style={{ background: 'white', padding: '24px', borderRadius: '24px', marginBottom: '30px', boxShadow: '0 10px 30px rgba(0,0,0,0.02)' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
        <Target size={20} color="#4318FF" />
        <h3 style={{ margin: 0, color: '#1B2559', fontWeight: 800 }}>Plan de Formation d'Équipe</h3>
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '16px' }}>
        {plans.map(p => (
          <div key={p.Id} style={{ padding: '16px', border: '1px solid #F4F7FE', borderRadius: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <div style={{ fontWeight: 700, color: '#1B2559' }}>{p.FormationTitre}</div>
              <div style={{ fontSize: '12px', color: '#A3AED0' }}>{p.EmployeNom}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function TeamTalentMatrix({ employes, departement }: { employes: IEmploye[], departement: string }): JSX.Element {
  const [matrixItems, setMatrixItems] = React.useState<ITalentMatrix[]>([]);
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    const loadMatrix = async () => {
      try {
        const data = await TalentMatrixService.getAllMatrixItems();
        setMatrixItems(data);
      } catch (err) {
        console.error('Error loading talent matrix:', err);
      } finally {
        setLoading(false);
      }
    };
    void loadMatrix();
  }, []);

  if (loading || matrixItems.length === 0) return <></>;

  const gapMatrix = matrixItems.filter(item => (item.EmployesPresents || []).length < (item.NiveauRequisPoste || 1));

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
      {gapMatrix.map(item => (
        <div key={item.Id} style={{ padding: '14px', borderRadius: '14px', background: '#F8FAFE', border: '1px solid #E9EDF7', borderLeft: '4px solid #FF5247' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 700, fontSize: '13px', color: '#1B2559' }}>
            <span>{item.Competence}</span>
            <span style={{ color: '#FF5247' }}>Gap: {(item.NiveauRequisPoste || 1) - (item.EmployesPresents || []).length}</span>
          </div>
          <p style={{ margin: '4px 0 0 0', fontSize: '11px', color: '#A3AED0' }}>Recommandé: {item.RecommandationsFormation}</p>
        </div>
      ))}
    </div>
  );
}
