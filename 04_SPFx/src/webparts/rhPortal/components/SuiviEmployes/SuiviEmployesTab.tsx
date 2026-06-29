import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { EmployeService } from '../../../../shared/services/index';
import { DemandeService } from '../../../../shared/services/DemandeService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { PnPService } from '../../../../shared/services/PnPService';
import { 
  GraduationCap, 
  CheckCircle, 
  XCircle, 
  Clock,
  Eye,
  Search,
  LayoutGrid,
  Users,
  ArrowLeft,
  TrendingUp
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import styles from './SuiviEmployesTab.module.scss';
import EmployeDetails from './EmployeDetails';
import Talent9BoxGrid from '../../../../shared/components/Talent/Talent9BoxGrid';

class ErrorBoundary extends React.Component<{children: any}, {hasError: boolean}> {
  constructor(props: any) { super(props); this.state = { hasError: false }; }
  static getDerivedStateFromError(error: any) { return { hasError: true }; }
  componentDidCatch(error: any, errorInfo: any) { console.error('SuiviEmployesTab Render Error:', error, errorInfo); }
  render() { if (this.state.hasError) return <div style={{padding: 20}}>Erreur d\'affichage du suivi des employés.</div>; return this.props.children; }
}

export default function SuiviEmployesTabWrapper({ context }: { context: any }): JSX.Element {
  return (
    <ErrorBoundary>
      <SuiviEmployesTab context={context} />
    </ErrorBoundary>
  );
}

function SuiviEmployesTab({ context }: { context: any }): JSX.Element {
  const [employes, setEmployes] = useState<any[]>([]);
  const [loading, setLoading] = useState(true); 
  const [fetchAttempted, setFetchAttempted] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedEmploye, setSelectedEmploye] = useState<any | null>(null);
  const [viewMode, setViewMode] = useState<'list' | 'talent'>('list');
  const { popView } = usePortalFlow();
  
  const { initialized } = useContext(SharePointContext);

  useEffect(() => {
    let isMounted = true;
    const loadData = async (): Promise<void> => {
      try {
        setLoading(true);
        setFetchAttempted(true);
        const [allEmployees, allDemands, allInscriptions, allSessions] = await Promise.all([
          EmployeService.getAllEmployes().catch(() => []),
          DemandeService.getAllDemandes().catch(() => []),
          PnPService.queryList('SessionParticipants', {}).catch(() => []),
          PnPService.queryList('Sessions', {}).catch(() => [])
        ]);
        
        const enriched = (allEmployees || []).map((emp: any) => {
          const empDemands = (allDemands || []).filter((d: any) => d.EmployeId === emp.Id);
          
          // Filtrer les inscriptions (participants aux sessions) pour cet employé
          const empInscriptions = (allInscriptions || []).filter((ins: any) => {
            const insEmpId = Number(ins.EmployeIdId || ins.EmployeId || 0);
            const insEmail = (ins.EmployeEmail || '').toLowerCase().trim();
            return insEmpId === emp.Id || (emp.Email && insEmail === emp.Email.toLowerCase().trim());
          });

          // Associer chaque inscription à sa session correspondante
          const enrichedInscriptions = empInscriptions.map((ins: any) => {
            const sessId = Number(ins.SessionIdId || ins.SessionId || 0);
            const session = (allSessions || []).find((s: any) => s.Id === sessId);
            return {
              ...ins,
              session
            };
          });

          // Calculer "En cours" (sessions non complétées ni annulées)
          const enCoursCount = enrichedInscriptions.filter(ins => {
            const sStatut = (ins.session?.Statut || ins.session?.Status || '').toLowerCase();
            return sStatut !== 'terminée' && sStatut !== 'completed' && sStatut !== 'annulée' && sStatut !== 'cancelled';
          }).length;

          // Calculer "Terminées" (sessions complétées et employé présent)
          const termineesCount = enrichedInscriptions.filter(ins => {
            const sStatut = (ins.session?.Statut || ins.session?.Status || '').toLowerCase();
            const isCompleted = sStatut === 'terminée' || sStatut === 'completed';
            const isPresent = ins.Present === true || ins.Status === 'Attended' || ins.Status === 'Present';
            return isCompleted && isPresent;
          }).length;

          // Calculer "Absences" (sessions complétées et employé absent/no show)
          const absencesCount = enrichedInscriptions.filter(ins => {
            const sStatut = (ins.session?.Statut || ins.session?.Status || '').toLowerCase();
            const isCompleted = sStatut === 'terminée' || sStatut === 'completed';
            const isPresent = ins.Present === true || ins.Status === 'Attended' || ins.Status === 'Present';
            return isCompleted && !isPresent;
          }).length;

          // Calculer le taux de réussite (score >= 14/20 sur les formations terminées)
          const completedWithScore = enrichedInscriptions.filter(ins => {
            const sStatut = (ins.session?.Statut || ins.session?.Status || '').toLowerCase();
            return sStatut === 'terminée' || sStatut === 'completed';
          });
          const passedCount = completedWithScore.filter(ins => {
            const score = ins.Evaluation || ins.EvaluationScore || 0;
            return score >= 14;
          }).length;
          const tauxReussite = completedWithScore.length > 0 ? Math.round((passedCount / completedWithScore.length) * 100) : 0;

          // Certificats obtenus
          const certificationsCount = enrichedInscriptions.filter(ins => 
            ins.CertificateEarned === true || ins.CertificatGenere === true
          ).length;

          // Note d'engagement moyenne /10 (scores sur 20 divisés par 2)
          const completedWithScoreVal = completedWithScore.filter(ins => (ins.Evaluation || ins.EvaluationScore || 0) > 0);
          const avgScore20 = completedWithScoreVal.length > 0
            ? completedWithScoreVal.reduce((sum, ins) => sum + (ins.Evaluation || ins.EvaluationScore || 0), 0) / completedWithScoreVal.length
            : 0;
          const noteMoyenne10 = avgScore20 / 2;

          return {
            ...emp,
            enCours: enCoursCount,
            terminees: termineesCount,
            absences: absencesCount,
            tauxReussite: tauxReussite,
            formationsSuivies: termineesCount,
            certifications: certificationsCount,
            noteMoyenne: noteMoyenne10 > 0 ? noteMoyenne10 : undefined,
            dernierAcces: empDemands.length > 0 ? 'Récent' : 'Aucun'
          };
        });

        if (isMounted) setEmployes(enriched);
      } catch (err) {
        console.error('❌ Echec SuiviEmployes:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    if (initialized && !fetchAttempted) {
      void loadData();
    }
    return () => { isMounted = false; };
  }, [initialized]);

  const filtered = (employes || []).filter(emp => {
    const term = searchTerm.toLowerCase();
    return (emp?.Title?.toLowerCase().includes(term) || emp?.Departement?.toLowerCase().includes(term));
  });

  if (loading) {
    return (
      <div className={styles.loadingState}>
        <div className={styles.spinner}></div>
        <p>Chargement des apprenants...</p>
      </div>
    );
  }

  return (
    <div className={styles.talents}>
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

      <div className={styles.headerSection}>
        <h2 className={styles.pageTitle}>Suivi Global des Apprenants</h2>
        <div className={styles.viewSelector}>
          <button className={viewMode === 'list' ? (styles as any).active : ''} onClick={() => setViewMode('list')}>
            <Users size={16} /> Liste
          </button>
          <button className={viewMode === 'talent' ? (styles as any).active : ''} onClick={() => setViewMode('talent')}>
            <LayoutGrid size={16} /> Cartographie
          </button>
        </div>
      </div>

      <div className={styles.kpiGrid}>
        <KpiCard label="Employés actifs" value={String(employes.length)} icon={<GraduationCap size={24} color="#4318FF" />} bg="#EEE9FF" />
        <KpiCard label="Terminées" value={String(employes.reduce((s, e) => s + (e.terminees || 0), 0))} icon={<CheckCircle size={24} color="#05CD99" />} bg="#E6FAF5" />
        <KpiCard label="En cours" value={String(employes.reduce((s, e) => s + (e.enCours || 0), 0))} icon={<Clock size={24} color="#4318FF" />} bg="#E6F0FF" />
        <KpiCard label="Total Absences" value={String(employes.reduce((s, e) => s + (e.absences || 0), 0))} icon={<XCircle size={24} color="#EE5D50" />} bg="#FEE9E7" />
        <KpiCard label="Taux moyen" value={employes.length > 0 ? `${Math.round(employes.reduce((s, e) => s + (e.tauxReussite || 0), 0) / employes.length)}%` : '0%'} icon={<TrendingUp size={24} color="#F5A623" />} bg="#FFF8EC" />
      </div>

      {viewMode === 'list' ? (
        <div className={styles.tableCard}>
          <div className={styles.tableHeader}>
            <h3>Suivi détaillé par employé</h3>
            <div className={styles.searchContainer}>
              <Search size={18} />
              <input type="text" placeholder="Rechercher..." value={searchTerm} onChange={(e) => setSearchTerm(e.target.value)} />
            </div>
          </div>
          <div className={styles.tableResponsive}>
            <table className={styles.modernTable}>
              <thead>
                <tr>
                  <th>EMPLOYÉ</th>
                  <th>DÉPARTEMENT</th>
                  <th style={{textAlign: 'center'}}>EN COURS</th>
                  <th style={{textAlign: 'center'}}>TERMINÉES</th>
                  <th style={{textAlign: 'center'}}>ABSENCES</th>
                  <th>TAUX RÉUSSITE</th>
                  <th>DERNIER ACCÈS</th>
                  <th>ACTION</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map(emp => (
                  <tr key={emp.Id}>
                    <td className={styles.userCell}>
                       <div className={styles.avatar}><span>{emp.Title?.charAt(0)}</span></div>
                       <span>{emp.Title}</span>
                    </td>
                    <td className={styles.deptCell}>{emp.Departement || 'N/A'}</td>
                    <td style={{textAlign: 'center'}}>{emp.enCours}</td>
                    <td style={{textAlign: 'center'}}>{emp.terminees}</td>
                    <td style={{textAlign: 'center', color: emp.absences > 0 ? '#EE5D50' : '#05CD99', fontWeight: 800}}>{emp.absences}</td>
                    <td><span className={styles.successBadge}>{emp.tauxReussite}%</span></td>
                    <td className={styles.mutedCell}>{emp.dernierAcces}</td>
                    <td>
                      <button className={styles.actionIcon} onClick={() => setSelectedEmploye(emp)}>
                        <Eye size={18} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <Talent9BoxGrid managerId={0} />
      )}

      {selectedEmploye && <EmployeDetails employe={selectedEmploye} onClose={() => setSelectedEmploye(null)} />}
    </div>
  );
}

function KpiCard({ label, value, icon, bg }: any) {
  return (
    <div className={styles.kpiCard}>
      <div className={styles.iconBox} style={{ backgroundColor: bg }}>{icon}</div>
      <div className={styles.kpiContent}>
        <div className={styles.kpiLabel}>{label}</div>
        <div className={styles.kpiValue}>{value}</div>
      </div>
    </div>
  );
}
