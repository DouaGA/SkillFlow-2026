// ─── RH-ONLY Power BI Embed Component ────────────────────────────────────────
// This component now exclusively serves the RH Portal.
// Manager / Admin / Formateur portals have their own analytics tabs.
// ─────────────────────────────────────────────────────────────────────────────
import * as React from 'react';
import { BarChart3, Info, TrendingUp, Users, CheckCircle, Award, LucideIcon } from 'lucide-react';
import styles from './PowerBIEmbed.module.scss';
import { POWER_BI_CONFIG } from '../../config/PowerBIConfig';
import { SharePointContext } from '../../context/SharePointContext';
import { EmployeService, PnPService } from '../../services';

export interface IPowerBIEmbedProps {
  configSection: 'RH_ANALYTICS' | 'MANAGER_ANALYTICS' | 'ADMIN_ANALYTICS' | 'FORMATEUR_ANALYTICS';
  theme?: 'RH' | 'Manager' | 'Admin';
  title: string;
  defaultTab?: string;
  icons?: Record<string, LucideIcon>;
}

export default function PowerBIEmbed(props: IPowerBIEmbedProps): JSX.Element {
  const { configSection, title } = props;

  const reportConfig = (POWER_BI_CONFIG.reports as any)[configSection];
  const tabs = reportConfig?.tabs || {};
  const tabKeys = Object.keys(tabs);

  const isRH = configSection === 'RH_ANALYTICS';
  const { initialized } = React.useContext(SharePointContext);
  const [stats, setStats] = React.useState({
    activeEmployees: 0,
    terminees: 0,
    successRate: 0,
    diplomas: 0
  });
  const [statsLoading, setStatsLoading] = React.useState(isRH);

  React.useEffect(() => {
    if (!isRH || !initialized) return;

    let isMounted = true;
    const fetchStats = async () => {
      try {
        setStatsLoading(true);
        const [allEmployees, allInscriptions, allSessions] = await Promise.all([
          EmployeService.getAllEmployes().catch(() => []),
          PnPService.queryList('SessionParticipants', {}).catch(() => []),
          PnPService.queryList('Sessions', {}).catch(() => [])
        ]);

        let termineesCount = 0;
        let totalTauxReussite = 0;
        let certificationsCount = 0;

        (allEmployees || []).forEach((emp: any) => {
          const empInscriptions = (allInscriptions || []).filter((ins: any) => {
            const insEmpId = Number(ins.EmployeIdId || ins.EmployeId || 0);
            const insEmail = (ins.EmployeEmail || '').toLowerCase().trim();
            return insEmpId === emp.Id || (emp.Email && insEmail === emp.Email.toLowerCase().trim());
          });

          const enrichedInscriptions = empInscriptions.map((ins: any) => {
            const sessId = Number(ins.SessionIdId || ins.SessionId || 0);
            const session = (allSessions || []).find((s: any) => s.Id === sessId);
            return { ...ins, session };
          });

          const empTerminees = enrichedInscriptions.filter(ins => {
            const sStatut = (ins.session?.Statut || ins.session?.Status || '').toLowerCase();
            const isCompleted = sStatut === 'terminée' || sStatut === 'completed';
            const isPresent = ins.Present === true || ins.Status === 'Attended' || ins.Status === 'Present';
            return isCompleted && isPresent;
          }).length;

          const completedWithScore = enrichedInscriptions.filter(ins => {
            const sStatut = (ins.session?.Statut || ins.session?.Status || '').toLowerCase();
            return sStatut === 'terminée' || sStatut === 'completed';
          });
          const passedCount = completedWithScore.filter(ins => {
            const score = ins.Evaluation || ins.EvaluationScore || 0;
            return score >= 14;
          }).length;
          const tauxReussite = completedWithScore.length > 0 ? Math.round((passedCount / completedWithScore.length) * 100) : 0;

          const empCertifications = enrichedInscriptions.filter(ins => 
            ins.CertificateEarned === true || ins.CertificatGenere === true
          ).length;

          termineesCount += empTerminees;
          certificationsCount += empCertifications;
          totalTauxReussite += tauxReussite;
        });

        const avgTauxReussite = allEmployees.length > 0 ? Math.round(totalTauxReussite / allEmployees.length) : 0;

        if (isMounted) {
          setStats({
            activeEmployees: allEmployees.length,
            terminees: termineesCount,
            successRate: avgTauxReussite,
            diplomas: certificationsCount
          });
        }
      } catch (err) {
        console.error('Error fetching analytics stats:', err);
      } finally {
        if (isMounted) {
          setStatsLoading(false);
        }
      }
    };

    void fetchStats();
    return () => { isMounted = false; };
  }, [initialized, isRH]);

  if (!reportConfig) {
    return (
      <div className={styles.emptyState}>
        <Info size={48} color="#A3AED0" />
        <h3>Section de configuration manquante</h3>
        <p>Vérifiez <code>PowerBIConfig.ts</code> pour la section <code>{configSection}</code>.</p>
      </div>
    );
  }

  return (
    <div className={styles.analyticsWrapper}>

      {/* ── Premium RH Header Banner ── */}
      <div className={styles.headerBanner}>
        <div className={styles.headerLeft}>
          <div className={styles.headerIcon}>
            <BarChart3 size={28} color="#FFFFFF" />
          </div>
          <div>
            <h2 className={styles.headerTitle}>{title}</h2>
            <p className={styles.headerSubtitle}>Données en temps réel · Mode Vue Unifiée</p>
          </div>
        </div>
        <div className={styles.headerBadge}>
          <span className={styles.liveDot} />
          <TrendingUp size={14} color="#05CD99" />
          <span>Connexion Active</span>
        </div>
      </div>

      {/* ── React KPIs section ── */}
      {isRH && (
        <div className={styles.kpiGrid}>
          <KpiCard 
            label="Apprenants Actifs" 
            value={String(stats.activeEmployees)} 
            icon={<Users size={24} color="#4318FF" />} 
            bg="#EEE9FF" 
            color="#1B2559"
            loading={statsLoading} 
          />
          <KpiCard 
            label="Formations Validées" 
            value={String(stats.terminees)} 
            icon={<CheckCircle size={24} color="#05CD99" />} 
            bg="#E6FAF5" 
            color="#1B2559"
            loading={statsLoading} 
          />
          <KpiCard 
            label="Taux de Réussite Moyen" 
            value={`${stats.successRate}%`} 
            icon={<TrendingUp size={24} color="#FFB84D" />} 
            bg="#FFF8EC" 
            color="#1B2559"
            loading={statsLoading} 
          />
          <KpiCard 
            label="Diplômes émis" 
            value={String(stats.diplomas)} 
            icon={<Award size={24} color="#EE5D50" />} 
            bg="#FEE9E7" 
            color="#1B2559"
            loading={statsLoading} 
          />
        </div>
      )}

      {/* ── All Iframes Rendered Sequentially ── */}
      <div className={styles.reportsGrid}>
        {tabKeys.map((key) => (
          <div key={key} id={`report-${key}`} className={styles.reportSection}>
            <div className={styles.reportSectionHeader}>
              <h3>{tabs[key].title}</h3>
            </div>
            <ReportIframe report={tabs[key]} />
          </div>
        ))}
      </div>
    </div>
  );
}

// ── Little Helper for Independent Loading States ──
function ReportIframe({ report }: { report: any }) {
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    setLoading(true);
    const timer = setTimeout(() => setLoading(false), 2000);
    return () => clearTimeout(timer);
  }, [report.url]);

  if (!report.url) {
    return (
      <div className={styles.emptyState}>
        <Info size={48} color="#A3AED0" />
        <p>Page non configurée.</p>
      </div>
    );
  }

  return (
    <div className={styles.iframeWrapper}>
      {loading && (
        <div className={styles.iframeLoader}>
          <div className={styles.loaderRing} />
          <p>Chargement du dashboard...</p>
        </div>
      )}
      <iframe
        className={styles.powerBiFrame}
        src={report.url}
        frameBorder="0"
        allowFullScreen={true}
        title={report.title}
        onLoad={() => setLoading(false)}
        style={{ display: loading ? 'none' : 'block' }}
      />
    </div>
  );
}

function KpiCard({ label, value, icon, bg, color, loading }: { label: string; value: string; icon: JSX.Element; bg: string; color: string; loading: boolean }) {
  return (
    <div className={styles.kpiCard}>
      <div className={styles.iconBox} style={{ backgroundColor: bg }}>{icon}</div>
      <div className={styles.kpiContent}>
        <div className={styles.kpiLabel}>{label}</div>
        {loading ? (
          <div className={styles.kpiValuePlaceholder}>--</div>
        ) : (
          <div className={styles.kpiValue} style={{ color }}>{value}</div>
        )}
      </div>
    </div>
  );
}
