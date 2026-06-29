import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { EquipeService, type IEquipe } from '../../../../shared/services/EquipeService';
import { CertificatService } from '../../../../shared/services/CertificatService';
import { PnPService } from '../../../../shared/services/PnPService';
import Competences from './Competences';
import Certifications from './Certifications';
import CertificatUploader from './CertificatUploader';
import FormationHistory from './FormationHistory';
import { 
  ShieldCheck,
  Download,
  Calendar,
  Mail,
  MapPin,
  TrendingUp,
  Award,
  FileText,
  Search,
  X,
  Cpu,
} from 'lucide-react';
import styles from './Profil.module.scss';
import { type ICompetence, type IEmployeeCompetency, type IAvancement, type IEmploye } from '../../../../shared/services/EmployeService';
import { type ICertificat } from '../../../../shared/types';

export default function Profil(): JSX.Element {
  const { userProfile, initialized } = useContext(SharePointContext);
  const [showUploader, setShowUploader] = useState<boolean>(false);
  const [uploadMode, setUploadMode] = useState<'cert' | 'cv'>('cert');
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<string>('overview');
  
  const [competencesMaster, setCompetencesMaster] = useState<ICompetence[]>([]);
  const [employeeSkills, setEmployeeSkills] = useState<IEmployeeCompetency[]>([]);
  const [certifications, setCertifications] = useState<ICertificat[]>([]);
  const [historiqueAvancements, setHistoriqueAvancements] = useState<IAvancement[]>([]);
  const [employeData, setEmployeData] = useState<IEmploye | null>(null);
  const [employeeTeam, setEmployeeTeam] = useState<IEquipe | null>(null);

  const loadProfileData = async (): Promise<void> => {
    if (!initialized || !userProfile?.Email) return;
    
    setLoading(true);
    try {
      const currentUser = await EmployeService.getEmployeByEmail(userProfile.Email);
      setEmployeData(currentUser);

      const currentId = currentUser?.Id || 0;
      const currentEmail = userProfile.Email;

      console.log(`👤 [Profil] Loading data for UserID: ${currentId}, Email: ${currentEmail}`);

      // Charger tout en parallèle pour plus de performance
      const [masterSkills, userSkills, userCerts, userHistory, allTeams] = await Promise.all([
        EmployeService.getAllCompetences(),
        currentId ? EmployeService.getEmployeeCompetencies(currentId) : Promise.resolve([]),
        CertificatService.getCertificatsByEmploye(currentId, currentEmail),
        currentId ? EmployeService.getAvancements(currentId) : Promise.resolve([]),
        EquipeService.getAllEquipes()
      ]);

      setCompetencesMaster(masterSkills);
      setEmployeeSkills(userSkills);
      setCertifications(userCerts);
      setHistoriqueAvancements(userHistory);
      
      // Trouver l'équipe où l'employé est membre
      const myTeam = allTeams.find(team => {
        if (!team.Members) return false;
        const membersList = team.Members.split(',').map(m => m.trim().toLowerCase());
        return membersList.includes(currentEmail.toLowerCase());
      });
      setEmployeeTeam(myTeam || null);
      
      if (!currentId) {
        console.warn('⚠️ [Profil] Employee record not found in "Employes" list, some features may be limited.');
      }
    } catch (err) {
      console.error('❌ Erreur chargement données profil:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadProfileData();
  }, [initialized, userProfile?.Email]);

  const handleUploadSuccess = (file: File): void => {
    setShowUploader(false);
    // Rafraîchir toutes les données du profil (CV, Certifs, etc)
    void loadProfileData();
  };

  const handleExportRapport = (): void => {
    const content = [
      ['Rapport Individuel SkillFlow - ' + (userProfile?.Title || 'Collaborateur')],
      ['Date d\'extraction', new Date().toLocaleDateString()],
      [''],
      ['Compétence', 'Niveau Actuel', 'Cible'],
      ...employeeSkills.map(s => [s.Title, s.CurrentLevel, s.TargetLevel]),
      [''],
      ['Historique des formations'],
      ['Evenement', 'Date', 'Statut'],
      ...historiqueAvancements.map(h => [h.Title, h.AdvancementDate, h.TrainingCompleted ? 'Complété' : 'En cours'])
    ].map(row => row.join(',')).join('\n');

    const blob = new Blob([content], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `Rapport_SkillFlow_${userProfile?.Title?.replace(/\s/g, '_') || 'Profil'}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // Dynamic learning metrics
  const completedTrainings = historiqueAvancements.filter(h => h.TrainingCompleted);
  const tempsPasseHours = completedTrainings.length * 35;
  const tempsPasseStr = tempsPasseHours > 0 ? `${tempsPasseHours}h` : '0h';

  const learningRate = employeeSkills.length > 0
    ? Math.min(100, Math.round(
        (employeeSkills.reduce((sum, s) => sum + Math.min(1, s.CurrentLevel / (s.TargetLevel || 1)), 0) / employeeSkills.length) * 100
      ))
    : 75; // baseline

  // Calculate learning curve coordinates for 7 days
  const dailyHours = [0, 0, 0, 0, 0, 0, 0];
  historiqueAvancements.forEach(item => {
    if (item.TrainingCompleted && item.AdvancementDate) {
      const date = new Date(item.AdvancementDate);
      const dayIndex = (date.getDay() + 6) % 7; // Lun=0 to Dim=6
      dailyHours[dayIndex] += 7; // 7h per training completed on that day
    }
  });

  const cumulativeHours = [0, 0, 0, 0, 0, 0, 0];
  let acc = 12; // baseline baseline
  for (let i = 0; i < 7; i++) {
    acc += dailyHours[i];
    cumulativeHours[i] = acc + (i * 2) + Math.sin(i) * 3;
  }

  const maxH = Math.max(...cumulativeHours);
  const getSvgY = (h: number) => {
    const minSvgY = 60;
    const maxSvgY = 220;
    if (maxH === 0) return maxSvgY;
    return maxSvgY - ((h / maxH) * (maxSvgY - minSvgY));
  };

  const yCoords = cumulativeHours.map(h => Math.round(getSvgY(h)));
  const goldPath = `M 0,${yCoords[0]} L 133,${yCoords[1]} L 267,${yCoords[2]} L 400,${yCoords[3]} L 533,${yCoords[4]} L 667,${yCoords[5]} L 800,${yCoords[6]}`;
  const goldAreaPath = `${goldPath} L 800,240 L 0,240 Z`;
  const navyY = 150;
  const navyPath = `M 0,${navyY} L 800,${navyY}`;

  if (loading) {
    return (
      <div className={styles.loadingContainer}>
        <div className={styles.loader}></div>
        <p>Synchronisation de votre profil SkillFlow...</p>
      </div>
    );
  }

  return (
    <div className={styles.profilContainer}>
      <div className={styles.profileGrid}>
        
        {/* ─── SIDEBAR GAUCHE ─── */}
        <aside className={styles.sidebarColumn}>
          <div className={styles.avatarContainer}>
            {userProfile?.Email ? (
              <img 
                src={`/_layouts/15/userphoto.aspx?size=L&accountname=${userProfile.Email}`} 
                className={styles.profileAvatar} 
                alt="Profile"
                onError={(e) => {
                  // Fallback to initials if photo fails to load (404 or network error)
                  const container = (e.target as HTMLImageElement).parentElement;
                  if (container) {
                    const initialsDiv = document.createElement('div');
                    initialsDiv.className = styles.initialsAvatar;
                    initialsDiv.textContent = userProfile?.Title?.substring(0, 2).toUpperCase() || 'SF';
                    (e.target as HTMLImageElement).style.display = 'none';
                    container.appendChild(initialsDiv);
                  }
                  console.warn('⚠️ Profile photo unavailable, using initials fallback');
                }}
              />
            ) : (
              <div className={styles.initialsAvatar}>{userProfile?.Title?.substring(0, 2).toUpperCase() || 'SF'}</div>
            )}
            <h2 className={styles.userName}>{userProfile?.Title || 'Collaborateur'}</h2>
            <p className={styles.userRole}>{employeData?.Poste || 'Consultant Senior'}</p>
            
            <div className={styles.profileMetaGrid} style={{ width: '100%', marginBottom: '24px', textAlign: 'left' }}>
               <div className={styles.metaItem}><Mail size={14} className={styles.metaIcon} /> {userProfile?.Email}</div>
               <div className={styles.metaItem}><Calendar size={14} className={styles.metaIcon} /> Arrivé le {employeData?.StartDate || '2024'}</div>
               <div className={styles.metaItem}><MapPin size={14} className={styles.metaIcon} /> {employeData?.Departement || 'Siège Social'}</div>
            </div>

            <button className={styles.reportBtn} onClick={handleExportRapport} style={{ marginBottom: '12px' }}>
              <Download size={18} /> Télécharger mon rapport
            </button>
            <button 
              className={styles.reportBtn} 
              onClick={() => { setUploadMode('cert'); setShowUploader(true); }} 
              style={{ background: '#F5A623', color: 'white' }}
            >
              <ShieldCheck size={18} /> Ajouter ma certification
            </button>
          </div>

          <div className={styles.insightCard}>
             <div className={styles.insightIcon}><Award size={24} /></div>
             <div className={styles.insightContent}>
                <div className={styles.insightTitle}>Certifications</div>
                <div className={styles.insightValue}>{certifications.length} Actives</div>
             </div>
          </div>
        </aside>

        {/* ─── CONTENU PRINCIPAL ─── */}
        <main className={styles.mainColumn}>
          
          <div className={styles.dashboardHeaderGrid}>
            {/* Graphique de Progression */}
            <div className={styles.chartCard} style={{ marginBottom: 0 }}>
              <div className={styles.chartHeader}>
                <h3>
                  <TrendingUp size={20} color="#F5A623" /> 
                  Progression de l'apprentissage
                </h3>
                <div className={styles.chartSubtitle}>Statistiques hebdomadaires</div>
              </div>
              
              <div style={{ height: '240px', width: '100%', position: 'relative', marginTop: '10px' }}>
                <svg width="100%" height="240" viewBox="0 0 800 240" preserveAspectRatio="none">
                  <defs>
                    <linearGradient id="grad1" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#F5A623" stopOpacity="0.6" />
                      <stop offset="100%" stopColor="#F5A623" stopOpacity="0.1" />
                    </linearGradient>
                    <linearGradient id="grad2" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#312E81" stopOpacity="0.4" />
                      <stop offset="100%" stopColor="#312E81" stopOpacity="0" />
                    </linearGradient>
                  </defs>
                  {/* Grid Lines */}
                  {[0, 60, 120, 180, 240].map(y => (
                    <line key={y} x1="0" y1={y} x2="800" y2={y} stroke="#E2E8F0" strokeWidth="1" strokeDasharray="4" />
                  ))}

                  {/* Area 2 (Navy) */}
                  <path d={navyPath} fill="none" stroke="#312E81" strokeWidth="3" opacity="0.5" />

                  {/* Area 1 (Gold) */}
                  <path d={goldAreaPath} fill="url(#grad1)" />
                  <path d={goldPath} fill="none" stroke="#F5A623" strokeWidth="4" />
                  
                  {/* Markers */}
                  {cumulativeHours.map((h, i) => {
                    const cx = Math.round(i * (800 / 6));
                    const cy = Math.round(yCoords[i]);
                    return (
                      <circle 
                        key={i} 
                        cx={cx} 
                        cy={cy} 
                        r="6" 
                        fill="#F5A623" 
                        stroke="white" 
                        strokeWidth="2" 
                      />
                    );
                  })}
                  <circle cx="800" cy={navyY} r="5" fill="#312E81" stroke="white" strokeWidth="2" />
                </svg>
                {/* Labels X */}
                <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '12px', fontSize: '11px', color: '#A3AED0', fontWeight: 700 }}>
                  <span>Lun</span><span>Mar</span><span>Mer</span><span>Jeu</span><span>Ven</span><span>Sam</span><span>Dim</span>
                </div>
              </div>
            </div>

            {/* Metric Cards Stack */}
            <div className={styles.metricCardsStack}>
              <div className={styles.metricCard}>
                <div className={styles.metricIcon} style={{ background: '#FFF7ED', color: '#EA580C' }}>
                  <TrendingUp size={28} />
                </div>
                <div>
                  <div style={{ fontSize: '12px', fontWeight: 700, color: '#A3AED0', textTransform: 'uppercase', marginBottom: '4px' }}>Taux d'apprentissage</div>
                  <div style={{ fontSize: '24px', fontWeight: 900, color: '#1B2559' }}>{learningRate} %</div>
                </div>
              </div>

              <div className={styles.metricCard}>
                <div className={styles.metricIcon} style={{ background: '#F0F9FF', color: '#0EA5E9' }}>
                  <Calendar size={28} />
                </div>
                <div>
                  <div style={{ fontSize: '12px', fontWeight: 700, color: '#A3AED0', textTransform: 'uppercase', marginBottom: '4px' }}>Temps passé</div>
                  <div style={{ fontSize: '24px', fontWeight: 900, color: '#1B2559' }}>{tempsPasseStr}</div>
                </div>
              </div>

              <div className={styles.metricCard}>
                <div className={styles.metricIcon} style={{ background: '#F5F3FF', color: '#8B5CF6' }}>
                  <Award size={28} />
                </div>
                <div>
                  <div style={{ fontSize: '12px', fontWeight: 700, color: '#A3AED0', textTransform: 'uppercase', marginBottom: '4px' }}>Compétences</div>
                  <div style={{ fontSize: '24px', fontWeight: 900, color: '#1B2559' }}>{employeeSkills.length} Validées</div>
                </div>
              </div>
            </div>
          </div>

          {/* ─── BLOCS D'INFORMATIONS DU CV ─── */}
          {(employeData?.Experiences || employeData?.Formations || employeData?.Langues) && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', marginTop: '24px', marginBottom: '24px' }}>
              {employeData.Experiences && (
                <div className={styles.chartCard} style={{ marginBottom: 0, padding: '24px' }}>
                  <div className={styles.chartHeader} style={{ borderBottom: '1px solid #E2E8F0', paddingBottom: '12px', marginBottom: '16px' }}>
                    <h3 style={{ fontSize: '16px', fontWeight: 700, color: '#1B2559', display: 'flex', alignItems: 'center', gap: '8px' }}>
                      💼 Expériences Professionnelles
                    </h3>
                  </div>
                  <div style={{ whiteSpace: 'pre-line', color: '#475569', fontSize: '14px', lineHeight: '1.6' }}>
                    {employeData.Experiences}
                  </div>
                </div>
              )}
              
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
                {employeData.Formations && (
                  <div className={styles.chartCard} style={{ marginBottom: 0, padding: '24px' }}>
                    <div className={styles.chartHeader} style={{ borderBottom: '1px solid #E2E8F0', paddingBottom: '12px', marginBottom: '16px' }}>
                      <h3 style={{ fontSize: '16px', fontWeight: 700, color: '#1B2559', display: 'flex', alignItems: 'center', gap: '8px' }}>
                        🎓 Formations
                      </h3>
                    </div>
                    <div style={{ whiteSpace: 'pre-line', color: '#475569', fontSize: '14px', lineHeight: '1.6' }}>
                      {employeData.Formations}
                    </div>
                  </div>
                )}

                {employeData.Langues && (
                  <div className={styles.chartCard} style={{ marginBottom: 0, padding: '24px' }}>
                    <div className={styles.chartHeader} style={{ borderBottom: '1px solid #E2E8F0', paddingBottom: '12px', marginBottom: '16px' }}>
                      <h3 style={{ fontSize: '16px', fontWeight: 700, color: '#1B2559', display: 'flex', alignItems: 'center', gap: '8px' }}>
                        🌍 Langues & Projets
                      </h3>
                    </div>
                    <div style={{ color: '#475569', fontSize: '14px', lineHeight: '1.6' }}>
                      <strong>Langues :</strong> <br/>
                      <span style={{ whiteSpace: 'pre-line' }}>{employeData.Langues}</span>
                      
                      {employeData.Projets && (
                        <>
                          <br/><br/><strong>Projets clés :</strong> <br/>
                          <span style={{ whiteSpace: 'pre-line' }}>{employeData.Projets}</span>
                        </>
                      )}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          <div className={styles.profileTabs}>
            <button className={`${styles.profileTab} ${activeTab === 'overview' ? styles.active : ''}`} onClick={() => setActiveTab('overview')}>Dernières activités</button>
            <button className={`${styles.profileTab} ${activeTab === 'competences' ? styles.active : ''}`} onClick={() => setActiveTab('competences')}>Compétences</button>
            <button className={`${styles.profileTab} ${activeTab === 'certificats' ? styles.active : ''}`} onClick={() => setActiveTab('certificats')}>CV & Certificats</button>
            {employeeTeam && <button className={`${styles.profileTab} ${activeTab === 'team' ? styles.active : ''}`} onClick={() => setActiveTab('team')}>Mon Équipe</button>}
          </div>

          <div className={styles.tabContent}>
            {activeTab === 'overview' && <FormationHistory historique={historiqueAvancements} />}
            {activeTab === 'team' && employeeTeam && (
              <div className={styles.sectionWrapper} style={{ background: 'white', padding: '24px', borderRadius: '20px', border: '1px solid #E2E8F0', marginTop: '20px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '24px' }}>
                  <TrendingUp size={24} color="#4318FF" style={{ background: '#F0EDFF', padding: '8px', borderRadius: '10px' }} />
                  <h3 style={{ margin: 0, color: '#1B2559', fontWeight: 800 }}>Mon Équipe Projet : {employeeTeam.Title}</h3>
                </div>
                
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '20px', marginBottom: '30px' }}>
                  <div style={{ background: '#F8FAFE', padding: '16px', borderRadius: '16px', border: '1px solid #E9EDF7' }}>
                    <div style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 700, textTransform: 'uppercase', marginBottom: '4px' }}>Budget de l'Équipe</div>
                    <div style={{ fontSize: '20px', fontWeight: 900, color: '#4318FF' }}>{(employeeTeam.BudgetEquipe || 0).toLocaleString()} DT</div>
                  </div>
                  <div style={{ background: '#F8FAFE', padding: '16px', borderRadius: '16px', border: '1px solid #E9EDF7' }}>
                    <div style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 700, textTransform: 'uppercase', marginBottom: '4px' }}>Budget Consommé</div>
                    <div style={{ fontSize: '20px', fontWeight: 900, color: '#01B574' }}>{(employeeTeam.BudgetConsomme || 0).toLocaleString()} DT</div>
                  </div>
                  <div style={{ background: '#F8FAFE', padding: '16px', borderRadius: '16px', border: '1px solid #E9EDF7' }}>
                    <div style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 700, textTransform: 'uppercase', marginBottom: '4px' }}>Membres actifs</div>
                    <div style={{ fontSize: '20px', fontWeight: 900, color: '#1B2559' }}>
                      {employeeTeam.Members ? employeeTeam.Members.split(',').length : 0} collaborateurs
                    </div>
                  </div>
                </div>

                <h4 style={{ color: '#1B2559', fontWeight: 800, marginBottom: '12px', fontSize: '15px' }}>Membres de l'équipe</h4>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  {employeeTeam.Members?.split(',').map((email, idx) => {
                    const cleanEmail = email.trim();
                    return (cleanEmail && (
                      <div key={idx} style={{ display: 'flex', alignItems: 'center', gap: '12px', padding: '12px', borderRadius: '12px', background: '#F8FAFE', border: '1px solid #E9EDF7' }}>
                        <div style={{ width: '32px', height: '32px', borderRadius: '50%', background: '#4318FF', color: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 'bold', fontSize: '12px' }}>
                          {cleanEmail.substring(0, 2).toUpperCase()}
                        </div>
                        <div style={{ fontSize: '14px', fontWeight: 700, color: '#1B2559' }}>{cleanEmail}</div>
                      </div>
                    ));
                  })}
                </div>
              </div>
            )}
            {activeTab === 'competences' && (
              <Competences 
                competencesMaster={competencesMaster} 
                employeeSkills={employeeSkills} 
                onDelete={async (id) => {
                   if (confirm('Voulez-vous vraiment supprimer cette compétence de votre profil ?')) {
                     await PnPService.deleteListItem('EmployeeCompetencies', id);
                     setEmployeeSkills(employeeSkills.filter(s => s.Id !== id));
                   }
                }}
              />
            )}
            {activeTab === 'certificats' && (
              <div className={styles.sectionWrapper}>
                {/* ─── CV & DOCUMENTS (EN PREMIER) ─── */}
                <div className={styles.sectionHeader} style={{ marginBottom: '20px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <FileText size={20} color="#312E81" />
                    <h3 className={styles.panelTitle}>Mes Documents (CV & Certifications)</h3>
                  </div>
                  <button 
                    className={styles.addBtnCircle} 
                    onClick={() => { setUploadMode('auto' as any); setShowUploader(true); }} 
                    style={{ background: '#10b981' }} // Vert vif comme demandé
                    title="Ajouter un document (Analyse IA automatique)"
                  >
                    +
                  </button>
                </div>
                {employeData?.CVUrl ? (
                  <div className={styles.cvCard} style={{ marginBottom: '40px' }}>
                    <div className={styles.cvInfo}>
                        <div className={styles.cvIcon}><FileText size={24} /></div>
                        <div>
                          <div className={styles.cvLabel}>Fichier principal stocké</div>
                          <div className={styles.cvName}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                                  <span>{decodeURIComponent(employeData.CVUrl.split('/').pop() || 'Mon_CV.pdf')}</span>
                                  <button 
                                    className={styles.viewDocBtn} 
                                    style={{ padding: '4px 12px', fontSize: '12px' }}
                                    onClick={() => setPreviewUrl(employeData.CVUrl || null)}
                                  >
                                    <Search size={14} /> Voir
                                  </button>
                                  <button 
                                    className={styles['addBtn']} 
                                    onClick={() => { setUploadMode('cv'); setShowUploader(true); }}
                                  >
                                    <Cpu size={14} /> Extraire compétences (IA)
                                  </button>
                                </div>
                            </div>
                        </div>
                    </div>
                    <a href={employeData.CVUrl} target="_blank" rel="noopener noreferrer" className={styles.downloadLink}>
                        <Download size={16} /> Télécharger l'original
                    </a>
                  </div>
                ) : (
                  <div style={{ padding: '20px', textAlign: 'center', border: '2px dashed #E2E8F0', borderRadius: '12px', color: '#64748B', marginBottom: '40px' }}>
                    Aucun CV téléchargé. Cliquez sur le bouton + pour en ajouter un.
                  </div>
                )}

                {/* Les certifications s'affichent directement en dessous du CV sans nouvel en-tête */}
                <Certifications certifications={certifications} onDeleteCertificat={async (id) => {
                   await PnPService.updateListItem('Certifications', id, { Statut: 'Supprimé' });
                   setCertifications(certifications.filter(c => c.Id !== id));
                }} />
              </div>
            )}
          </div>
        </main>
      </div>

      {showUploader && (
        <CertificatUploader 
          onClose={() => setShowUploader(false)}
          onUploadSuccess={handleUploadSuccess}
          mode={uploadMode}
          employeListId={employeData?.Id || 0}
        />
      )}

      {previewUrl && (
        <div className={styles.previewOverlay} onClick={() => setPreviewUrl(null)}>
          <div className={styles.previewContent} onClick={(e) => e.stopPropagation()}>
            <div className={styles.previewImageHeader}>
               <h3>{previewUrl?.toLowerCase().includes('cv') ? 'Aperçu du CV' : 'Aperçu du Certificat'}</h3>
               <button className={styles.closeBtn} onClick={() => setPreviewUrl(null)}>
                 <X size={24} />
               </button>
            </div>
            <div className={styles.previewBody}>
              {previewUrl.toLowerCase().endsWith('.pdf') ? (
                <embed 
                  src={`${previewUrl}#toolbar=0&navpanes=0`} 
                  type="application/pdf"
                  className={styles.pdfPreview}
                />
              ) : (
                <img src={previewUrl} alt="CV" className={styles.certImagePreview} />
              )}
            </div>
            <div className={styles.previewFooter}>
               <a href={previewUrl} target="_blank" rel="noopener noreferrer" className={styles.downloadFullBtn}>
                 Ouvrir dans un nouvel onglet
               </a>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
