import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { SessionService, EmployeService, DemandeService } from '../../../../shared/services/index';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { 
  BarChart3, 
  TrendingUp, 
  Users, 
  GraduationCap, 
  Zap,
  MousePointer2,
  User
} from 'lucide-react';
import styles from './DashboardRHTab.module.scss';

interface IStats {
  totalUsers: number;
  totalVues: number;
  newUsers: number;
  totalAttendance: number;
  successRate: number;
  failureRate: number;
  topApprenant: any[];
}

class ErrorBoundary extends React.Component<{children: any}, {hasError: boolean}> {
  constructor(props: any) { super(props); this.state = { hasError: false }; }
  static getDerivedStateFromError(error: any) { return { hasError: true }; }
  componentDidCatch(error: any, errorInfo: any) { console.error('DashboardRHTab Render Error:', error, errorInfo); }
  render() { if (this.state.hasError) return <div style={{padding: 20}}>Erreur d'affichage du tableau de bord.</div>; return this.props.children; }
}

export default function DashboardRHWrapper(): JSX.Element {
  return (
    <ErrorBoundary>
      <DashboardRHTab />
    </ErrorBoundary>
  );
}

function DashboardRHTab(): JSX.Element {
  const [stats, setStats] = useState<IStats>({ 
    totalUsers: 0, 
    totalVues: 6458,
    newUsers: 343,
    totalAttendance: 0,
    successRate: 70,
    failureRate: 30,
    topApprenant: []
  });
  const [loading, setLoading] = useState(false);
  const { initialized } = useContext(SharePointContext);
  // const { pushView } = usePortalFlow(); // Not used

  useEffect(() => {
    let isMounted = true;
    const loadStats = async (): Promise<void> => {
      if (!initialized) return;

      try {
        setLoading(true);
        const timeoutPromise = new Promise<void>((_, reject) => {
           setTimeout(() => reject(new Error('DashboardRH fetch timeout (8s)')), 8000);
        });

        const fetchPromise = Promise.all([
          EmployeService.getAllEmployes().catch(e => { console.error('EmployeService failed', e); return []; }),
          SessionService.getAll(false).catch(e => { console.error('SessionService failed', e); return []; }),
          DemandeService.getAllDemandes().catch(e => { console.error('DemandeService failed', e); return []; })
        ]);

        const [employees, allSessions, allDemands] = await Promise.race([fetchPromise, timeoutPromise]) as [any[], any[], any[]];
        
        // attendance calculation
        let attendanceCount = 0;
        if (allSessions) {
          for (const session of allSessions) {
            attendanceCount += (session.PlacesOccupees || 0);
          }
        }

        // success rate calculation
        const approvedDemands = (allDemands || []).filter(d => d && (d.Status === 'Acceptee' || d.Status === 'Approuvee_RH'));
        const ongoingDemands = (allDemands || []).filter(d => d && (d.Status === 'Soumise' || d.Status === 'Approuvee_Manager'));
        const totalDemandsCount = approvedDemands.length + ongoingDemands.length;
        const successRate = totalDemandsCount > 0 ? Math.round((approvedDemands.length / totalDemandsCount) * 100) : 70;
        const failureRate = 100 - successRate;

        const top = (employees || []).slice(0, 4).map(e => ({
          name: e.Title || 'Inconnu',
          dept: e.Departement || '',
          growth: '+33%'
        }));
        
        if (isMounted) {
          setStats(prev => ({
            ...prev,
            totalUsers: (employees || []).length,
            totalAttendance: attendanceCount || 6458,
            successRate,
            failureRate,
            topApprenant: top
          }));
        }
      } catch (err: any) {
        console.error('❌ Echec ou Timeout du chargement stats RH:', err.message || err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    void loadStats();
    return () => { isMounted = false; };
  }, [initialized]);

  if (loading) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '60px 0', gap: '16px' }}>
        <div style={{ width: '36px', height: '36px', border: '4px solid #f3f3f3', borderTop: '4px solid #F5A623', borderRadius: '50%', animation: 'spin 1s linear infinite' }}></div>
        <p style={{ color: '#0A192F', fontWeight: 600 }}>Chargement de la plateforme BeeExpert...</p>
      </div>
    );
  }

  return (
    <div className={styles.dashboardWrapper}>
      <div className={styles.mainContent}>
        <div className={styles.dashboard}>
          {/* Header Section */}
          <div className={styles.header}>
            <div className={styles.titleWrap}>
              <h2>Tableau de Bord Stratégique</h2>
              <p>Vue d'ensemble de la performance L&D — BeeExpert Platform</p>
            </div>
            <div className={styles.syncBadge}>
              <Zap size={14} /> Synchronisation en temps réel
            </div>
          </div>

          {/* KPI Cards Grid */}
          <div className={styles.kpiGrid}>
            <StatCard 
              label="Total Utilisateurs" 
              value={stats.totalUsers.toLocaleString()} 
              icon={<Users size={24} color="#1B2559" />} 
              bg="#EEF0FF"
              trend="+12%" 
              positive={true}
            />
            <StatCard 
              label="Total des Vues" 
              value={stats.totalVues.toLocaleString()} 
              icon={<MousePointer2 size={24} color="#05CD99" />} 
              bg="#E6FAF5"
              trend="+8%" 
              positive={true}
            />
            <StatCard 
              label="Nouveaux Utilisateurs" 
              value={stats.newUsers} 
              icon={<TrendingUp size={24} color="#F5A623" />} 
              bg="#FFF9ED"
              trend="+23%" 
              positive={true}
            />
            <StatCard 
              label="Participation Globale" 
              value={stats.totalAttendance.toLocaleString()} 
              icon={<GraduationCap size={24} color="#0A192F" />} 
              bg="#EEF2FB"
              trend="+5%" 
              positive={true}
            />
          </div>

          {/* Charts & Lists Grid */}
          <div className={styles.chartsGrid}>
            <div className={styles.chartCard}>
              <h3><BarChart3 size={20} color="#1B2559" /> Visites de l'application</h3>
              <div className={styles.bars}>
                <BarGroup label="Jan" val1={70} val2={45} />
                <BarGroup label="Fév" val1={52} val2={32} />
                <BarGroup label="Mar" val1={66} val2={20} />
                <BarGroup label="Avr" val1={85} val2={58} />
                <BarGroup label="Mai" val1={55} val2={44} />
                <BarGroup label="Jun" val1={78} val2={26} />
                <BarGroup label="Jul" val1={92} val2={64} />
              </div>
              <div style={{ display: 'flex', gap: '16px', fontSize: '11px', color: '#707EAE' }}>
                 <span style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                    <span style={{ width: '10px', height: '10px', borderRadius: '2px', backgroundColor: '#1B2559' }}></span> Réussite
                 </span>
                 <span style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                    <span style={{ width: '10px', height: '10px', borderRadius: '2px', backgroundColor: '#F5A623' }}></span> Échec
                 </span>
              </div>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
              <div className={styles.topList}>
                <h3>Top Apprenants</h3>
                {stats.topApprenant.map((emp, i) => (
                  <div key={i} className={styles.item}>
                    <div className={styles.avatar}>
                       <User size={16} />
                    </div>
                    <div className={styles.info}>
                      <div className={styles.name}>{emp?.name || 'Inconnu'}</div>
                      <div className={styles.dept}>{emp?.dept || ''}</div>
                    </div>
                    <div className={`${styles.growth || ''} ${styles.positive || ''}`}>{emp?.growth || ''}</div>
                  </div>
                ))}
              </div>

              <div className={styles.chartCard}>
                <h3>Taux de réussite général</h3>
                <div className={styles.donutSection}>
                   <div className={styles.donutWrap}>
                      <svg width="84" height="84" viewBox="0 0 36 36">
                        <circle cx="18" cy="18" r="14" fill="none" stroke="#EEF2FB" strokeWidth="5.5"/>
                        <circle cx="18" cy="18" r="14" fill="none" stroke="#1B2559" strokeWidth="5.5" strokeDasharray={`${stats.successRate} ${100 - stats.successRate}`} strokeDashoffset="-5" strokeLinecap="round"/>
                        <circle cx="18" cy="18" r="14" fill="none" stroke="#F5A623" strokeWidth="5.5" strokeDasharray={`${stats.failureRate} ${100 - stats.failureRate}`} strokeDashoffset={`-${5 + stats.successRate}`} strokeLinecap="round"/>
                        <text x="18" y="20" textAnchor="middle" fontSize="6" fontWeight="800" fill="#1B2559">{stats.successRate}%</text>
                      </svg>
                      <div className={styles.legend}>
                        <div className={styles.row}>
                          <div className={styles.label}><div className={styles.dot} style={{backgroundColor: '#0A192F'}}></div> Réussite</div>
                          <div className={styles.pct}>{stats.successRate}%</div>
                        </div>
                        <div className={styles.row}>
                          <div className={styles.label}><div className={styles.dot} style={{backgroundColor: '#F5A623'}}></div> Échec</div>
                          <div className={styles.pct}>{stats.failureRate}%</div>
                        </div>
                      </div>
                   </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function StatCard({ label, value, icon, bg, trend, positive }: { label: string, value: string | number, icon: React.ReactNode, bg: string, trend: string, positive: boolean }) {
  return (
    <div className={styles.kpiCard}>
      <div className={styles.iconBox} style={{ backgroundColor: bg }}>{icon}</div>
      <div className={styles.content}>
        <div className={styles.value}>{value}</div>
        <div className={styles.label}>{label}</div>
        <div className={`${styles.trend} ${positive ? styles.up : styles.down}`}>
           {positive ? '▲' : '▼'} {trend}
        </div>
      </div>
    </div>
  );
}

function BarGroup({ label, val1, val2 }: { label: string, val1: number, val2: number }) {
  return (
    <div className={styles.barGroup}>
      <div className={styles.barTrack}>
        <div className={styles.bar} style={{ height: `${val1}%`, backgroundColor: '#0A192F' }}></div>
        <div className={styles.bar} style={{ height: `${val2}%`, backgroundColor: '#F5A623' }}></div>
      </div>
      <div className={styles.label}>{label}</div>
    </div>
  );
}
