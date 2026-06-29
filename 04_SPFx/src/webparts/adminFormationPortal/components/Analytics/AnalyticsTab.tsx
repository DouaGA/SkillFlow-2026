// @ts-nocheck
import * as React from 'react';
import { useMemo } from 'react';
import {
  BarChart2,
  TrendingUp,
  DollarSign,
  Calendar,
  RefreshCw,
  CheckCircle,
  XCircle,
  Clock,
  BookOpen,
  ClipboardList,
  Download
} from 'lucide-react';
import * as XLSX from 'xlsx';
import styles from './AnalyticsTab.module.scss';


interface IAnalyticsTabProps {
  stats?: any;
}

// ─── Donut SVG Chart ──────────────────────────────────────────────────────────
function DonutGauge({ percent, color, label }: { percent: number; color: string; label: string }) {
  const r = 60;
  const circ = 2 * Math.PI * r;
  const filled = circ * (Math.min(percent, 100) / 100);

  return (
    <div className={styles.donutContainer}>
      <svg className={styles.donutSvg} width="160" height="160" viewBox="0 0 160 160">
        {/* Track */}
        <circle cx="80" cy="80" r={r} fill="none" stroke="#F0F3FF" strokeWidth="18" />
        {/* Fill */}
        <circle
          cx="80" cy="80" r={r}
          fill="none"
          stroke={color}
          strokeWidth="18"
          strokeDasharray={`${filled} ${circ - filled}`}
          strokeLinecap="round"
        />
      </svg>
      <div className={styles.donutCenter}>
        <span className={styles.donutPercent}>{percent}%</span>
        <span className={styles.donutText}>{label}</span>
      </div>
    </div>
  );
}

// ─── Funnel Panel ─────────────────────────────────────────────────────────────
function FunnelPanel({ approbations }: { approbations: any }) {
  const total = Math.max(
    (approbations?.totalEnAttente || 0) +
    (approbations?.totalApprouvees || 0) +
    (approbations?.totalRejetees || 0),
    1
  );

  const steps = [
    {
      label: 'Total soumises',
      count: (approbations?.totalEnAttente || 0) + (approbations?.totalApprouvees || 0) + (approbations?.totalRejetees || 0),
      color: '#4318FF',
      bg: '#EEE9FF'
    },
    {
      label: 'En attente de validation',
      count: approbations?.totalEnAttente || 0,
      color: '#F5A623',
      bg: '#FFF7EC'
    },
    {
      label: 'Validées (approuvées)',
      count: approbations?.totalApprouvees || 0,
      color: '#05CD99',
      bg: '#E6FAF5'
    },
    {
      label: 'Rejetées',
      count: approbations?.totalRejetees || 0,
      color: '#F84F31',
      bg: '#FEF0ED'
    }
  ];

  const maxCount = Math.max(...steps.map(s => s.count), 1);

  return (
    <div className={styles.panel}>
      <div className={styles.panelHeader}>
        <div className={styles.panelIconWrap} style={{ background: '#EEE9FF' }}>
          <TrendingUp size={20} color="#4318FF" />
        </div>
        <div>
          <p className={styles.panelTitle}>Funnel d&apos;Approbation</p>
          <p className={styles.panelSubtitle}>Workflow de validation des demandes</p>
        </div>
      </div>

      {/* KPI summary */}
      <div className={styles.kpiRow}>
        <div className={styles.kpiItem}>
          <span className={styles.kpiValue}>{steps[0].count}</span>
          <span className={styles.kpiLabel}>Total</span>
        </div>
        <div className={styles.kpiItem}>
          <span className={styles.kpiValue} style={{ color: '#F5A623' }}>{steps[1].count}</span>
          <span className={styles.kpiLabel}>Attente</span>
        </div>
        <div className={styles.kpiItem}>
          <span className={styles.kpiValue} style={{ color: '#05CD99' }}>{steps[2].count}</span>
          <span className={styles.kpiLabel}>Approuvées</span>
        </div>
        <div className={styles.kpiItem}>
          <span className={styles.kpiValue} style={{ color: '#F84F31' }}>{steps[3].count}</span>
          <span className={styles.kpiLabel}>Rejetées</span>
        </div>
      </div>

      <div className={styles.funnelList}>
        {steps.map((step, i) => (
          <div key={i} className={styles.funnelStep}>
            <div className={styles.funnelStepHeader}>
              <span className={styles.funnelLabel}>{step.label}</span>
              <span className={styles.funnelCount}>{step.count}</span>
            </div>
            <div className={styles.funnelTrack}>
              <div
                className={styles.funnelBar}
                style={{
                  width: `${Math.round((step.count / maxCount) * 100)}%`,
                  background: step.color
                }}
              />
            </div>
          </div>
        ))}
      </div>

      {/* Taux d'approbation */}
      <div style={{
        marginTop: '20px',
        padding: '14px 16px',
        background: '#F0FDF4',
        borderRadius: '14px',
        display: 'flex',
        alignItems: 'center',
        gap: '10px'
      }}>
        <CheckCircle size={18} color="#05CD99" />
        <span style={{ fontSize: '13px', fontWeight: 700, color: '#1B2559' }}>
          Taux d&apos;approbation :&nbsp;
          <strong style={{ color: '#05CD99' }}>
            {approbations?.tauxApprobation ?? 0}%
          </strong>
        </span>
        {(approbations?.tempsValidationMoyen ?? 0) > 0 && (
          <>
            <div style={{ width: '1px', height: '16px', background: '#D1FAE5' }} />
            <Clock size={16} color="#A3AED0" />
            <span style={{ fontSize: '12px', color: '#A3AED0', fontWeight: 600 }}>
              Délai moy. : {approbations.tempsValidationMoyen} jour{approbations.tempsValidationMoyen !== 1 ? 's' : ''}
            </span>
          </>
        )}
      </div>
    </div>
  );
}

// ─── Budget Gauge Panel ──────────────────────────────────────────────────────
function BudgetPanel({ budget }: { budget: any }) {
  const taux = budget?.tauxUtilisation ?? 0;
  const totalBudget = budget?.budgetTotal ?? 0;
  const utilise = budget?.budgetUtilise ?? 0;
  const disponible = budget?.budgetDisponible ?? 0;

  const formatMoney = (n: number) =>
    n.toLocaleString('fr-FR', { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 });

  // Top domains
  const domainEntries = Object.entries(budget?.coutParDomaine ?? {}) as [string, number][];
  domainEntries.sort((a, b) => (b[1] as number) - (a[1] as number));
  const topDomains = domainEntries.slice(0, 4);
  const maxDomainBudget = Math.max(...topDomains.map(d => d[1] as number), 1);

  return (
    <div className={styles.panel}>
      <div className={styles.panelHeader}>
        <div className={styles.panelIconWrap} style={{ background: '#FFF0E0' }}>
          <DollarSign size={20} color="#F5A623" />
        </div>
        <div>
          <p className={styles.panelTitle}>Budget & Coûts</p>
          <p className={styles.panelSubtitle}>Utilisation budgétaire des formations</p>
        </div>
      </div>

      <div className={styles.gaugeWrap}>
        <DonutGauge percent={taux} color="#F5A623" label="Utilisé" />

        <div className={styles.budgetDetails}>
          <div className={styles.budgetRow} style={{ background: '#FFF0E0' }}>
            <span style={{ color: '#F5A623', fontWeight: 700, fontSize: '13px' }}>💰 Budget total</span>
            <strong style={{ color: '#1B2559' }}>{totalBudget > 0 ? formatMoney(totalBudget) : '—'}</strong>
          </div>
          <div className={styles.budgetRow} style={{ background: '#FEF0ED' }}>
            <span style={{ color: '#F84F31', fontWeight: 700, fontSize: '13px' }}>📤 Utilisé</span>
            <strong style={{ color: '#1B2559' }}>{utilise > 0 ? formatMoney(utilise) : '—'}</strong>
          </div>
          <div className={styles.budgetRow} style={{ background: '#E6FAF5' }}>
            <span style={{ color: '#05CD99', fontWeight: 700, fontSize: '13px' }}>✅ Disponible</span>
            <strong style={{ color: '#1B2559' }}>{disponible > 0 ? formatMoney(disponible) : '—'}</strong>
          </div>
        </div>
      </div>

      {topDomains.length > 0 && (
        <>
          <div style={{ marginTop: '24px', marginBottom: '12px', fontSize: '12px', fontWeight: 700, color: '#707EAE', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            Coût par domaine
          </div>
          <div className={styles.domainList}>
            {topDomains.map(([domain, cost], i) => (
              <div key={i} className={styles.domainRow}>
                <div className={styles.domainRowHeader}>
                  <span className={styles.domainName}>{domain}</span>
                  <span className={styles.domainCount}>{formatMoney(cost as number)}</span>
                </div>
                <div className={styles.domainTrack}>
                  <div
                    className={styles.domainBar}
                    style={{
                      width: `${Math.round(((cost as number) / maxDomainBudget) * 100)}%`,
                      background: ['#F5A623', '#4318FF', '#05CD99', '#F84F31'][i % 4]
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

// ─── Formations par Domaine Panel ────────────────────────────────────────────
function FormationsPanel({ formationKPIs }: { formationKPIs: any }) {
  const domainMap: Record<string, number> = formationKPIs?.formationParDomaine ?? {};
  const entries = Object.entries(domainMap) as [string, number][];
  entries.sort((a, b) => (b[1] as number) - (a[1] as number));
  const top6 = entries.slice(0, 6);
  const total = formationKPIs?.totalFormations ?? 0;
  const actives = formationKPIs?.formationsActives ?? 0;
  const maxVal = Math.max(...top6.map(e => e[1] as number), 1);

  const COLORS = ['#4318FF', '#E91E63', '#F5A623', '#05CD99', '#F84F31', '#0A192F'];

  return (
    <div className={styles.panel}>
      <div className={styles.panelHeader}>
        <div className={styles.panelIconWrap} style={{ background: '#EEE9FF' }}>
          <BookOpen size={20} color="#4318FF" />
        </div>
        <div>
          <p className={styles.panelTitle}>Formations par Domaine</p>
          <p className={styles.panelSubtitle}>Répartition du catalogue actuel</p>
        </div>
      </div>

      <div className={styles.kpiRow}>
        <div className={styles.kpiItem}>
          <span className={styles.kpiValue}>{total}</span>
          <span className={styles.kpiLabel}>Total</span>
        </div>
        <div className={styles.kpiItem}>
          <span className={styles.kpiValue} style={{ color: '#05CD99' }}>{actives}</span>
          <span className={styles.kpiLabel}>Actives</span>
        </div>
        <div className={styles.kpiItem}>
          <span className={styles.kpiValue} style={{ color: '#F5A623' }}>{total - actives}</span>
          <span className={styles.kpiLabel}>Inactives</span>
        </div>
      </div>

      {top6.length === 0 ? (
        <div className={styles.emptyState}>
          <BookOpen size={32} />
          <p>Aucune donnée de formation disponible</p>
        </div>
      ) : (
        <div className={styles.domainList}>
          {top6.map(([domain, count], i) => (
            <div key={i} className={styles.domainRow}>
              <div className={styles.domainRowHeader}>
                <span className={styles.domainName}>{domain || 'Non défini'}</span>
                <span className={styles.domainCount}>{count as number} formation{(count as number) !== 1 ? 's' : ''}</span>
              </div>
              <div className={styles.domainTrack}>
                <div
                  className={styles.domainBar}
                  style={{
                    width: `${Math.round(((count as number) / maxVal) * 100)}%`,
                    background: COLORS[i % COLORS.length]
                  }}
                />
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

// ─── Sessions Status Panel ───────────────────────────────────────────────────
function SessionsPanel({ sessionKPIs }: { sessionKPIs: any }) {
  const total   = sessionKPIs?.totalSessions ?? 0;
  const actives = sessionKPIs?.sessionsActive ?? 0;
  const terminees = sessionKPIs?.sessionsTerminees ?? 0;
  const autres  = Math.max(total - actives - terminees, 0);
  const tauxCompletion = sessionKPIs?.tauxCompletionSessions ?? 0;
  const tauxPresence   = sessionKPIs?.tauxPresence ?? 0;
  const moyParticipants = sessionKPIs?.participantsMoyenParSession ?? 0;

  const statuses = [
    { label: 'Sessions actives',   count: actives,   color: '#05CD99' },
    { label: 'Sessions terminées', count: terminees, color: '#4318FF' },
    { label: 'Autres statuts',     count: autres,    color: '#A3AED0' }
  ];
  const maxStat = Math.max(...statuses.map(s => s.count), 1);

  return (
    <div className={styles.panel}>
      <div className={styles.panelHeader}>
        <div className={styles.panelIconWrap} style={{ background: '#E6FAF5' }}>
          <Calendar size={20} color="#05CD99" />
        </div>
        <div>
          <p className={styles.panelTitle}>État des Sessions</p>
          <p className={styles.panelSubtitle}>Suivi des sessions de formation</p>
        </div>
      </div>

      <div className={styles.kpiRow}>
        <div className={styles.kpiItem}>
          <span className={styles.kpiValue}>{total}</span>
          <span className={styles.kpiLabel}>Sessions</span>
        </div>
        <div className={styles.kpiItem}>
          <span className={styles.kpiValue} style={{ color: '#4318FF' }}>{tauxCompletion}%</span>
          <span className={styles.kpiLabel}>Complétion</span>
        </div>
        <div className={styles.kpiItem}>
          <span className={styles.kpiValue} style={{ color: '#05CD99' }}>{tauxPresence}%</span>
          <span className={styles.kpiLabel}>Présence</span>
        </div>
        <div className={styles.kpiItem}>
          <span className={styles.kpiValue} style={{ color: '#F5A623' }}>{moyParticipants}</span>
          <span className={styles.kpiLabel}>Moy/Session</span>
        </div>
      </div>

      {total === 0 ? (
        <div className={styles.emptyState}>
          <Calendar size={32} />
          <p>Aucune session dans SharePoint pour l&apos;instant</p>
        </div>
      ) : (
        <>
          <div className={styles.sessionStatsList}>
            {statuses.map((s, i) => (
              <div key={i} className={styles.sessionStatRow}>
                <div className={styles.sessionStatDot} style={{ background: s.color }} />
                <span className={styles.sessionStatName}>{s.label}</span>
                <div className={styles.sessionStatBar}>
                  <div
                    className={styles.sessionStatFill}
                    style={{
                      width: `${Math.round((s.count / maxStat) * 100)}%`,
                      background: s.color
                    }}
                  />
                </div>
                <span className={styles.sessionStatValue}>{s.count}</span>
              </div>
            ))}
          </div>

          {/* Gauge completion */}
          <div style={{ marginTop: '20px', display: 'flex', justifyContent: 'center' }}>
            <DonutGauge percent={tauxCompletion} color="#4318FF" label="Complétées" />
          </div>
        </>
      )}
    </div>
  );
}

// ─── Main Analytics Tab Component ────────────────────────────────────────────
export default function AnalyticsTab({ stats }: IAnalyticsTabProps): JSX.Element {
  const approbations = stats?.approbations;
  const budget       = stats?.budget;
  const sessionKPIs  = stats?.sessionKPIs;
  const formationKPIs = stats?.formationKPIs;

  const hasData = (approbations?.totalEnAttente ?? 0) +
                  (approbations?.totalApprouvees ?? 0) +
                  (sessionKPIs?.totalSessions ?? 0) +
                  (formationKPIs?.totalFormations ?? 0) > 0;

  // 🔥 EXPORT EXCEL — Analytiques Admin
  const exportToExcel = () => {
    const filename = `Analytiques_Admin_${new Date().toISOString().split('T')[0]}.xlsx`;
    const workbook = XLSX.utils.book_new();

    // Feuille 1 — Workflow Approbations
    const approData = [
      { 'Étape': 'Total soumises',           'Nombre': (approbations?.totalEnAttente ?? 0) + (approbations?.totalApprouvees ?? 0) + (approbations?.totalRejetees ?? 0) },
      { 'Étape': 'En attente de validation', 'Nombre': approbations?.totalEnAttente ?? 0 },
      { 'Étape': 'Approuvées',               'Nombre': approbations?.totalApprouvees ?? 0 },
      { 'Étape': 'Rejetées',                 'Nombre': approbations?.totalRejetees ?? 0 },
      { 'Étape': 'Taux d\'approbation (%)',   'Nombre': approbations?.tauxApprobation ?? 0 },
      { 'Étape': 'Délai moyen (jours)',       'Nombre': approbations?.tempsValidationMoyen ?? 0 }
    ];
    const ws1 = XLSX.utils.json_to_sheet(approData);
    ws1['!cols'] = [{ wch: 30 }, { wch: 15 }];
    XLSX.utils.book_append_sheet(workbook, ws1, 'Approbations');

    // Feuille 2 — Budget
    const budgetData = [
      { 'Poste': 'Budget total',      'Montant': budget?.budgetTotal ?? 0,      'Unité': 'EUR' },
      { 'Poste': 'Budget utilisé',    'Montant': budget?.budgetUtilise ?? 0,    'Unité': 'EUR' },
      { 'Poste': 'Budget disponible',  'Montant': budget?.budgetDisponible ?? 0, 'Unité': 'EUR' },
      { 'Poste': 'Taux d\'utilisation', 'Montant': budget?.tauxUtilisation ?? 0,  'Unité': '%' }
    ];
    const ws2 = XLSX.utils.json_to_sheet(budgetData);
    ws2['!cols'] = [{ wch: 25 }, { wch: 15 }, { wch: 10 }];
    XLSX.utils.book_append_sheet(workbook, ws2, 'Budget');

    // Feuille 3 — Formations par Domaine
    const domainMap = formationKPIs?.formationParDomaine ?? {};
    const formData = Object.entries(domainMap).map(([domaine, count]) => ({
      'Domaine': domaine || 'Non défini',
      'Nombre de formations': count as number
    }));
    if (formData.length > 0) {
      const ws3 = XLSX.utils.json_to_sheet(formData);
      ws3['!cols'] = [{ wch: 25 }, { wch: 22 }];
      XLSX.utils.book_append_sheet(workbook, ws3, 'Formations par Domaine');
    }

    // Feuille 4 — Sessions
    const sessData = [
      { 'Indicateur': 'Total sessions',              'Valeur': sessionKPIs?.totalSessions ?? 0 },
      { 'Indicateur': 'Sessions actives',             'Valeur': sessionKPIs?.sessionsActive ?? 0 },
      { 'Indicateur': 'Sessions terminées',           'Valeur': sessionKPIs?.sessionsTerminees ?? 0 },
      { 'Indicateur': 'Taux de complétion (%)',       'Valeur': sessionKPIs?.tauxCompletionSessions ?? 0 },
      { 'Indicateur': 'Taux de présence (%)',         'Valeur': sessionKPIs?.tauxPresence ?? 0 },
      { 'Indicateur': 'Participants moy./session',    'Valeur': sessionKPIs?.participantsMoyenParSession ?? 0 }
    ];
    const ws4 = XLSX.utils.json_to_sheet(sessData);
    ws4['!cols'] = [{ wch: 30 }, { wch: 15 }];
    XLSX.utils.book_append_sheet(workbook, ws4, 'Sessions');

    XLSX.writeFile(workbook, filename);
    console.log('✅ Export Excel Analytiques Admin:', filename);
  };

  return (
    <div className={styles.analyticsContainer}>

      {/* ── Header ── */}
      <div className={styles.analyticsHeader}>
        <div>
          <h2 className={styles.headerTitle}>
            <BarChart2 size={28} color="#E91E63" />
            Analytiques &amp; Rapports
          </h2>
          <p className={styles.headerSubtitle}>
            Tableaux de bord visuels — données en temps réel depuis SharePoint
          </p>
        </div>

        <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
          {!hasData && (
            <div style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              background: '#FFF7EC',
              border: '1px solid #F5A623',
              color: '#B45309',
              padding: '10px 16px',
              borderRadius: '12px',
              fontSize: '13px',
              fontWeight: 600
            }}>
              <RefreshCw size={16} />
              En attente des données SharePoint...
            </div>
          )}
          <button
            onClick={exportToExcel}
            title="Exporter les analytiques en Excel"
            style={{
              background: 'linear-gradient(135deg, #E91E63 0%, #AD1457 100%)',
              color: '#fff',
              border: 'none',
              padding: '10px 18px',
              borderRadius: '12px',
              cursor: 'pointer',
              fontWeight: 700,
              fontSize: '13px',
              display: 'flex',
              gap: '8px',
              alignItems: 'center',
              boxShadow: '0 4px 12px rgba(233,30,99,0.3)',
              transition: 'all 0.3s ease'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.transform = 'translateY(-2px)';
              e.currentTarget.style.boxShadow = '0 6px 18px rgba(233,30,99,0.45)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.transform = 'translateY(0)';
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(233,30,99,0.3)';
            }}
          >
            <Download size={15} />
            Exporter Excel
          </button>
        </div>
      </div>

      {/* ── KPI Quick Summary Row ── */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))',
        gap: '16px',
        marginBottom: '28px'
      }}>
        {[
          { label: 'Formations',      value: formationKPIs?.totalFormations ?? 0, color: '#4318FF', icon: <BookOpen size={24} color="#4318FF" />, bg: '#EEE9FF' },
          { label: 'Sessions',        value: sessionKPIs?.totalSessions ?? 0,     color: '#05CD99', icon: <Calendar size={24} color="#05CD99" />, bg: '#E6FAF5' },
          { label: 'Demandes totales',
            value: (approbations?.totalEnAttente ?? 0) + (approbations?.totalApprouvees ?? 0) + (approbations?.totalRejetees ?? 0),
            color: '#F5A623', icon: <ClipboardList size={24} color="#F5A623" />, bg: '#FFF7EC'
          },
          { label: 'Taux approbation', value: `${approbations?.tauxApprobation ?? 0}%`, color: '#F84F31', icon: <CheckCircle size={24} color="#F84F31" />, bg: '#FEF0ED' }
        ].map((kpi, i) => (
          <div key={i} style={{
            background: '#fff',
            borderRadius: '16px',
            padding: '20px',
            boxShadow: '0 2px 12px rgba(27,37,89,0.06)',
            border: '1px solid #E0E5F2',
            display: 'flex',
            alignItems: 'center',
            gap: '14px'
          }}>
            <div style={{
              width: '44px',
              height: '44px',
              borderRadius: '12px',
              background: kpi.bg,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '20px',
              flexShrink: 0
            }}>
              {kpi.icon}
            </div>
            <div>
              <div style={{ fontSize: '22px', fontWeight: 900, color: kpi.color, lineHeight: 1 }}>
                {kpi.value}
              </div>
              <div style={{ fontSize: '12px', fontWeight: 600, color: '#A3AED0', marginTop: '2px' }}>
                {kpi.label}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* ── 4 Main Panels Grid ── */}
      <div className={styles.analyticsGrid}>
        <FunnelPanel approbations={approbations} />
        <BudgetPanel budget={budget} />
        <FormationsPanel formationKPIs={formationKPIs} />
        <SessionsPanel sessionKPIs={sessionKPIs} />
      </div>



      {/* ── Footer note ── */}
      <div style={{
        marginTop: '28px',
        padding: '16px 20px',
        background: '#F4F7FE',
        borderRadius: '14px',
        display: 'flex',
        alignItems: 'center',
        gap: '12px',
        fontSize: '13px',
        color: '#707EAE',
        fontWeight: 500
      }}>
        <RefreshCw size={16} color="#A3AED0" />
        Les données sont chargées depuis SharePoint à l&apos;ouverture du portail.
        Pour rafraîchir, rechargez le portail ou naviguez vers le Dashboard.
        {approbations?.tempsValidationMoyen > 0 && (
          <span style={{ marginLeft: 'auto', fontWeight: 700, color: '#1B2559' }}>
            Délai moyen de validation : <strong>{approbations.tempsValidationMoyen} jour(s)</strong>
          </span>
        )}
      </div>
    </div>
  );
}
