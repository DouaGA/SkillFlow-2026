import * as React from 'react';
import { Users, Target, Rocket, Lightbulb, Plus, ChevronRight, Award, ArrowLeft } from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import { CompetenceService, ISkillMatrix } from '../../../../shared/services/CompetenceService';
import { InitiativeService, IInitiative } from '../../../../shared/services/InitiativeService';
import { EmployeService, IEmploye } from '../../../../shared/services/EmployeService';
import InitiativeModal from './InitiativeModal';
import Talent9BoxGrid from './Talent9BoxGrid';
import styles from './TalentDashboardTab.module.scss';

export default function TalentDashboardTab({ context }: { context: any }): JSX.Element {
  const [matrix, setMatrix] = React.useState<ISkillMatrix[]>([]);
  const [initiatives, setInitiatives] = React.useState<IInitiative[]>([]);
  const [employees, setEmployees] = React.useState<IEmploye[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [showModal, setShowModal] = React.useState(false);
  const [managerId, setManagerId] = React.useState<number>(0);
  const { popView } = usePortalFlow();

  const loadData = async () => {
    try {
      setLoading(true);
      
      // Resolve real manager ID from context
      const userEmail = context?.pageContext?.user?.email || context?.pageContext?.user?.loginName;
      let resolvedManagerId = 0;
      let resolvedDepartement = '';
      let resolvedEmail = '';
      let resolvedTitle = '';
      if (userEmail) {
        const currentUser = await EmployeService.getEmployeByEmail(userEmail);
        resolvedManagerId = currentUser?.Id || 0;
        resolvedDepartement = currentUser?.Departement || '';
        resolvedEmail = currentUser?.Email || '';
        resolvedTitle = currentUser?.Title || '';
        setManagerId(resolvedManagerId);
      }

      console.log(`🎯 [TalentDashboard] Resolved manager ID: ${resolvedManagerId}`);

      // 1. Get employees of the manager (with dept fallback)
      const myTeam = resolvedManagerId > 0
        ? await EmployeService.getDirectReports(resolvedManagerId, resolvedDepartement, resolvedEmail, resolvedTitle)
        : [];
      
      setEmployees(myTeam);
      
      const teamIds = myTeam.map(e => e.Id!);
      
      // 2. Get skill matrix
      const matrixData = await CompetenceService.getTeamSkillMatrix(teamIds);
      setMatrix(matrixData);
      
      // 3. Get initiatives
      const initData = resolvedManagerId > 0 ? await InitiativeService.getAllByManager(resolvedManagerId) : [];
      setInitiatives(initData);
      
    } catch (err) {
      console.error('Error loading talent data:', err);
    } finally {
      setLoading(false);
    }
  };

  React.useEffect(() => {
    void loadData();
  }, []);

  const getLevelColor = (level: number) => {
    if (level >= 4) return '#05CD99'; // Green (Expert)
    if (level >= 3) return '#4318FF'; // Blue (Advance)
    if (level >= 2) return '#FFB547'; // Orange (Intermediate)
    if (level > 0) return '#EE5D50'; // Red (Beginner)
    return '#F4F7FE'; // Invisible
  };

  if (loading) return <div className={styles.loading}>Analyse des talents en cours...</div>;

  return (
    <div className={styles.container}>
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
      {/* 1. Header Stats */}
      <div className={styles.statsGrid}>
        <div className={styles.statCard}>
          <div className={styles.iconBox} style={{ color: '#4318FF', background: '#F4F7FE' }}><Users size={20} /></div>
          <div>
             <div className={styles.statLabel}>Équipe</div>
             <div className={styles.statValue}>{employees.length} Collaborateurs</div>
          </div>
        </div>
        <div className={styles.statCard}>
          <div className={styles.iconBox} style={{ color: '#05CD99', background: '#E6FAF5' }}><Target size={20} /></div>
          <div>
             <div className={styles.statLabel}>Compétences Clés</div>
             <div className={styles.statValue}>{matrix.length} Maîtrisées</div>
          </div>
        </div>
        <div className={styles.statCard}>
          <div className={styles.iconBox} style={{ color: '#FFB547', background: '#FFF9EC' }}><Rocket size={20} /></div>
          <div>
             <div className={styles.statLabel}>Initiatives Actives</div>
             <div className={styles.statValue}>{initiatives.filter(i => i.Statut === 'Active').length} Projets</div>
          </div>
        </div>
      </div>

      <div style={{ background: '#F0EDFF', padding: '16px', borderRadius: '16px', marginBottom: '24px', borderLeft: '4px solid #4318FF', display: 'flex', gap: '12px', alignItems: 'center' }}>
        <Lightbulb size={24} color="#4318FF" />
        <div>
          <h4 style={{ margin: 0, fontSize: '14px', fontWeight: 800, color: '#1B2559' }}>Pilotage Stratégique des Talents</h4>
          <p style={{ margin: 0, fontSize: '13px', color: '#707EAE', fontWeight: 600 }}>
            Utilisez la matrice 9-Box pour identifier vos "Stars", et le Radar pour combler les manques techniques.
          </p>
        </div>
      </div>

      <Talent9BoxGrid managerId={managerId} />

      <div className={styles.mainGrid}>
        {/* 2. Heatmap de Compétences */}
        <div className={styles.heatmapCard}>
          <div className={styles.cardHeader}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <h3>Radar des Compétences de l'Équipe</h3>
              <div title="Le Radar compare les compétences de chaque membre pour identifier qui peut aider les autres (mentoring) ou qui a besoin de formation." style={{ cursor: 'help' }}>
                <Lightbulb size={16} color="#A3AED0" />
              </div>
            </div>
            <p>Vue d'ensemble des niveaux d'expertise par collaborateur (0 = Débutant, 5 = Expert)</p>
          </div>
          <div className={styles.heatmapScroll}>
            {employees.length === 0 ? (
              <div style={{ textAlign: 'center', padding: '40px 20px', color: '#A3AED0' }}>
                <div style={{ fontSize: '40px', marginBottom: '12px' }}>👥</div>
                <p style={{ fontWeight: 700, marginBottom: '4px' }}>Aucun collaborateur trouvé</p>
                <p style={{ fontSize: '12px' }}>Assurez-vous que vos employés ont un <strong>ManagerId</strong> validé dans SharePoint, ou qu'ils sont dans votre département.</p>
              </div>
            ) : matrix.length === 0 ? (
              <div style={{ textAlign: 'center', padding: '40px 20px', color: '#A3AED0' }}>
                <div style={{ fontSize: '40px', marginBottom: '12px' }}>📊</div>
                <p style={{ fontWeight: 700, marginBottom: '4px' }}>Aucune compétence enregistrée</p>
                <p style={{ fontSize: '12px' }}>Les compétences s'alimentent automatiquement après validation de formations par la RH.</p>
              </div>
            ) : (
            <table className={styles.heatmapTable}>
              <thead>
                <tr>
                  <th className={styles.stickyCol}>Compétence</th>
                  {employees.map(e => (
                    <th key={e.Id} title={e.Email}>{e.Title.split(' ')[0]}</th>
                  ))}
                  <th className={styles.avgCol}>Moy.</th>
                </tr>
              </thead>
              <tbody>
                {matrix.map(m => (
                  <tr key={m.skillName}>
                    <td className={styles.stickyCol}>
                      <div className={styles.skillRow}>
                        <Award size={14} color="#A3AED0" />
                        <span>{m.skillName}</span>
                      </div>
                    </td>
                    {employees.map(e => {
                      const level = m.employeeLevels[e.Id!] || 0;
                      return (
                        <td key={e.Id} style={{ background: getLevelColor(level), color: level > 0 ? 'white' : '#A3AED0' }}>
                          {level || '-'}
                        </td>
                      );
                    })}
                    <td className={styles.avgCol}>{m.averageLevel.toFixed(1)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            )}
          </div>
        </div>

        {/* 3. Initiatives side panel */}
        <div className={styles.initiativesCard}>
          <div className={styles.cardHeader}>
             <h3>Initiatives Stratégiques</h3>
             <button className={styles.addButton} onClick={() => setShowModal(true)}><Plus size={16} /> Nouvelle</button>
          </div>
          <div className={styles.initList}>
            {initiatives.length === 0 ? (
              <div className={styles.emptyInit}>
                <Lightbulb size={32} />
                <p>Aucune initiative de montée en compétences lancée.</p>
              </div>
            ) : (
              initiatives.map(ini => (
                <div key={ini.Id} className={styles.initItem}>
                  <div className={styles.initInfo}>
                    <h4>{ini.Title}</h4>
                    <span className={styles.initTag}>{ini.CompetenceCible} • Obj: {ini.NiveauCible}/5</span>
                  </div>
                  <ChevronRight size={18} color="#A3AED0" />
                </div>
              ))
            )}
          </div>
          
          <div className={styles.suggestionBox}>
             <div className={styles.suggestHeader}>
               <Lightbulb size={16} color="#FFB547" />
               <span>Conseil SkillFlow AI</span>
             </div>
             {(() => {
               if (matrix.length === 0) {
                 return <p>Ajoutez des compétences à votre équipe pour recevoir des recommandations personnalisées.</p>;
               }
               // Trouver la compétence la plus faible de l'équipe
               const weakest = [...matrix].sort((a, b) => a.averageLevel - b.averageLevel)[0];
               if (weakest && weakest.averageLevel < 4) {
                 return <p>Votre équipe a un score moyen de <strong>{weakest.averageLevel.toFixed(1)}</strong> en <strong>{weakest.skillName}</strong>. Envisagez une initiative d'upskilling collective.</p>;
               }
               return <p>Excellente maîtrise des compétences clés ! Pensez à anticiper les besoins futurs avec de nouvelles initiatives.</p>;
             })()}
          </div>
        </div>
      </div>

      {showModal && (
        <InitiativeModal 
          managerId={managerId} 
          employees={employees} 
          onClose={() => setShowModal(false)} 
          onSuccess={() => {
            setShowModal(false);
            void loadData();
          }}
        />
      )}
    </div>
  );
}
