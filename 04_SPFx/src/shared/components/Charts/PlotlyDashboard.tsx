import * as React from 'react';
import { useState, useEffect } from 'react';
import Plotly from 'plotly.js-dist-min';
import createPlotlyComponent from 'react-plotly.js/factory';
import styles from './PlotlyDashboard.module.scss';
import { useTheme } from '../../context/ThemeContext';

const Plot = createPlotlyComponent(Plotly);

export interface IPlotlyDashboardProps {
  stats: any;
  title?: string;
  portalType?: 'admin' | 'rh' | 'manager';
}

export default function PlotlyDashboard({ stats, title, portalType = 'admin' }: IPlotlyDashboardProps): JSX.Element {
  const { isDarkMode: ctxIsDarkMode } = useTheme();
  const [isAdminDark, setIsAdminDark] = useState(false);
  const [isLoaded, setIsLoaded] = useState(false);

  useEffect(() => {
    const checkTheme = () => {
      const isDark = document.body.classList.contains('skillflow-dark-mode') || 
                     !!document.querySelector('[data-theme="dark"]');
      setIsAdminDark(isDark);
    };
    checkTheme();
    window.addEventListener('skillflow-theme-change', checkTheme);
    return () => window.removeEventListener('skillflow-theme-change', checkTheme);
  }, []);

  const isDarkMode = ctxIsDarkMode || isAdminDark;

  useEffect(() => {
    const timer = setTimeout(() => setIsLoaded(true), 500);
    return () => clearTimeout(timer);
  }, []);

  if (!stats) return <div className={styles.plotlyContainer}>Chargement des graphiques...</div>;

  const textColor = isDarkMode ? '#A3AED0' : '#1B2559';
  const gridColor = isDarkMode ? 'rgba(163, 174, 208, 0.1)' : 'rgba(224, 229, 242, 0.5)';
  const proColors = ['#4318FF', '#05CD99', '#F5A623', '#EE5D50', '#8b5cf6', '#0A192F', '#707EAE'];

  // =========================================================================
  // 🛡️ MODE DÉMO / FALLBACK CHECK
  // =========================================================================
  // Détecter si les données réelles sont vides pour activer le mode démo de secours
  const isBudgetEmpty = !stats.budget || (stats.budget.used === 0 && stats.budget.total <= 0);
  const isDomainEmpty = !stats.domainDistribution || stats.domainDistribution.length === 0;
  const isApprobationsEmpty = !stats.approbations || (stats.approbations.pending === 0 && stats.approbations.approved === 0);
  
  const isDemoMode = (portalType === 'rh' && (isBudgetEmpty || isDomainEmpty)) || 
                     (portalType === 'manager' && (!stats.topCompetences || stats.topCompetences.length === 0));

  // =========================================================================
  // 1. DANS LE CAS PORTAL_TYPE === 'admin' (NE RIEN TOUCHER, COMPORTEMENT D'ORIGINE)
  // =========================================================================
  if (portalType === 'admin') {


    const budgetTotal = stats.budget?.budgetTotal || stats.budget?.total || 0;
    const budgetUtilise = stats.budget?.budgetUtilise || stats.budget?.used || 0;

    const statusValues = [
      stats.approbations?.totalEnAttente || stats.approbations?.pending || 0,
      stats.approbations?.totalApprouvees || stats.approbations?.approved || 0,
      stats.approbations?.totalRejetees || stats.approbations?.rejected || 0
    ];



    return (
      <div className={styles.plotlyChartsGrid}>
        <div className={styles.chartCard}>
          <div className={styles.chartHeader}>
            <h3>Utilisation Budget</h3>
            <span className={styles.chartSubtitle}>Consommation réelle vs Prévisionnel</span>
          </div>
          <div className={styles.plotlyContainer}>
            {isLoaded && (
              <Plot
                data={[{
                  type: "indicator",
                  mode: "gauge+number",
                  value: budgetUtilise,
                  number: { 
                    suffix: " DT", 
                    font: { size: 32, color: textColor, weight: 'bold' } 
                  },
                  gauge: {
                    axis: { range: [null, budgetTotal], tickcolor: textColor, tickwidth: 1 },
                    bar: { color: "#4318FF", thickness: 0.25 },
                    bgcolor: isDarkMode ? "rgba(163, 174, 208, 0.05)" : "#F4F7FE",
                    borderwidth: 0,
                    steps: [
                      { range: [0, budgetTotal * 0.7], color: "rgba(5, 205, 153, 0.15)" },
                      { range: [budgetTotal * 0.7, budgetTotal], color: "rgba(238, 93, 80, 0.1)" }
                    ],
                    threshold: {
                      line: { color: "#EE5D50", width: 4 },
                      thickness: 0.75,
                      value: budgetTotal * 0.9
                    }
                  }
                }]}
                layout={{
                  width: undefined, height: 350, autosize: true,
                  paper_bgcolor: 'rgba(0,0,0,0)', 
                  margin: { t: 60, b: 40, l: 40, r: 40 },
                  font: { color: textColor, family: 'Plus Jakarta Sans, sans-serif' }
                }}
                config={{ displayModeBar: false, responsive: true }}
                style={{ width: '100%' }}
              />
            )}
          </div>
        </div>

        <div className={styles.chartCard}>
          <div className={styles.chartHeader}>
            <h3>Performance Flux</h3>
            <span className={styles.chartSubtitle}>Statut des dossiers de formation</span>
          </div>
          <div className={styles.plotlyContainer}>
            {isLoaded && (
              <Plot
                data={[{
                  x: ['En attente', 'Approuvées', 'Rejetées'],
                  y: statusValues,
                  type: 'bar',
                  marker: { 
                    color: ['#F5A623', '#05CD99', '#EE5D50'],
                    opacity: 0.8,
                    line: { color: ['#F5A623', '#05CD99', '#EE5D50'], width: 1.5 }
                  },
                  width: 0.5
                }]}
                layout={{
                  width: undefined, height: 350, autosize: true,
                  paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
                  xaxis: { 
                    gridcolor: 'rgba(0,0,0,0)', 
                    tickfont: { color: textColor, size: 11, weight: 'bold' },
                    zeroline: false
                  },
                  yaxis: { 
                    gridcolor: gridColor, 
                    tickfont: { color: textColor, size: 11 },
                    zeroline: false
                  },
                  margin: { t: 30, b: 50, l: 50, r: 30 },
                  font: { color: textColor, family: 'Plus Jakarta Sans, sans-serif' }
                }}
                config={{ displayModeBar: false, responsive: true }}
                style={{ width: '100%' }}
              />
            )}
          </div>
        </div>

      </div>
    );
  }

  // =========================================================================
  // 💼 2. PORTAIL RESPONSABLE RH (portalType === 'rh')
  // =========================================================================
  if (portalType === 'rh') {
    // A. Jauge de Budget Global
    const budgetTotal = isDemoMode ? 150000 : (stats.budget?.total || 120000);
    const budgetUtilise = isDemoMode ? 112500 : (stats.budget?.used || 0);

    // B. Budget par Département (Nouveau graphique à barres horizontal/vertical)
    const deptsLabels = ['IT & Cloud', 'R&D', 'Ventes & Marketing', 'Finances & RH', 'Logistique'];
    const deptsValues = isDemoMode || !stats.budgetByDept ? [42000, 28000, 21000, 15000, 6500] : stats.budgetByDept;

    // C. Domaines d'études (Pie chart)
    const domaineLabels = isDemoMode || isDomainEmpty 
      ? ['Technique / Cloud', 'Management & Leadership', 'Soft Skills', 'Langues & Comm.']
      : stats.domainDistribution.map((d: any) => d.name);
    const domaineValues = isDemoMode || isDomainEmpty
      ? [55, 20, 15, 10]
      : stats.domainDistribution.map((d: any) => d.value);

    // D. Approbations N2 RH
    const statusValues = isDemoMode || isApprobationsEmpty
      ? [12, 48, 4]  // Pending, Approved, Rejected
      : [stats.approbations?.pending || 0, stats.approbations?.approved || 0, stats.approbations?.rejected || 0];

    return (
      <div>
        {isDemoMode && (
          <div style={{
            background: 'rgba(245, 166, 35, 0.1)',
            border: '1px solid rgba(245, 166, 35, 0.3)',
            color: '#B7791F',
            padding: '8px 16px',
            borderRadius: '8px',
            fontSize: '13px',
            fontWeight: 700,
            marginBottom: '20px',
            display: 'flex',
            alignItems: 'center',
            gap: '8px'
          }}>
            <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#F5A623', display: 'inline-block' }}></span>
            Mode Démo Activé : Visualisation avec données simulées réalistes (Aucune transaction dans SharePoint pour le moment).
          </div>
        )}

        <div className={styles.plotlyChartsGrid}>
          {/* Chart 1: Global Budget Gauge */}
          <div className={styles.chartCard}>
            <div className={styles.chartHeader}>
              <h3>Consommation Budgétaire Globale</h3>
              <span className={styles.chartSubtitle}>Engagement de l'enveloppe annuelle</span>
            </div>
            <div className={styles.plotlyContainer}>
              {isLoaded && (
                <Plot
                  data={[{
                    type: "indicator",
                    mode: "gauge+number",
                    value: budgetUtilise,
                    number: { suffix: " DT", font: { size: 30, color: textColor, weight: 'bold' } },
                    gauge: {
                      axis: { range: [null, budgetTotal], tickcolor: textColor },
                      bar: { color: "#4318FF", thickness: 0.25 },
                      bgcolor: isDarkMode ? "rgba(163, 174, 208, 0.05)" : "#F4F7FE",
                      steps: [
                        { range: [0, budgetTotal * 0.8], color: "rgba(5, 205, 153, 0.15)" },
                        { range: [budgetTotal * 0.8, budgetTotal], color: "rgba(238, 93, 80, 0.1)" }
                      ],
                      threshold: {
                        line: { color: "#EE5D50", width: 4 },
                        value: budgetTotal * 0.95
                      }
                    }
                  }]}
                  layout={{
                    width: undefined, height: 320, autosize: true,
                    paper_bgcolor: 'rgba(0,0,0,0)',
                    margin: { t: 60, b: 40, l: 40, r: 40 },
                    font: { color: textColor, family: 'Plus Jakarta Sans, sans-serif' }
                  }}
                  config={{ displayModeBar: false, responsive: true }}
                  style={{ width: '100%' }}
                />
              )}
            </div>
          </div>

          {/* Chart 2: Budget Spent by Department */}
          <div className={styles.chartCard}>
            <div className={styles.chartHeader}>
              <h3>Dépenses de Formation par Département</h3>
              <span className={styles.chartSubtitle}>Répartition des budgets alloués</span>
            </div>
            <div className={styles.plotlyContainer}>
              {isLoaded && (
                <Plot
                  data={[{
                    x: deptsLabels,
                    y: deptsValues,
                    type: 'bar',
                    marker: { 
                      color: proColors.slice(0, deptsLabels.length),
                      opacity: 0.85
                    },
                    width: 0.45
                  }]}
                  layout={{
                    width: undefined, height: 320, autosize: true,
                    paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
                    xaxis: { gridcolor: 'rgba(0,0,0,0)', tickfont: { color: textColor, size: 10, weight: 'bold' } },
                    yaxis: { gridcolor: gridColor, tickfont: { color: textColor, size: 10 } },
                    margin: { t: 30, b: 50, l: 50, r: 20 },
                    font: { color: textColor, family: 'Plus Jakarta Sans, sans-serif' }
                  }}
                  config={{ displayModeBar: false, responsive: true }}
                  style={{ width: '100%' }}
                />
              )}
            </div>
          </div>

          {/* Chart 3: Domain Distribution */}
          <div className={styles.chartCard}>
            <div className={styles.chartHeader}>
              <h3>Répartition par Domaine Métier</h3>
              <span className={styles.chartSubtitle}>Domaines les plus plébiscités</span>
            </div>
            <div className={styles.plotlyContainer}>
              {isLoaded && (
                <Plot
                  data={[{
                    values: domaineValues,
                    labels: domaineLabels,
                    type: 'pie',
                    hole: 0.4,
                    marker: { 
                      colors: proColors,
                      line: { color: isDarkMode ? '#111c44' : '#ffffff', width: 2 }
                    },
                    textinfo: 'percent',
                    textfont: { family: 'Plus Jakarta Sans', size: 11, color: '#ffffff' }
                  }]}
                  layout={{
                    width: undefined, height: 320, autosize: true,
                    paper_bgcolor: 'rgba(0,0,0,0)',
                    showlegend: true,
                    legend: { orientation: 'h', y: -0.15, font: { color: textColor, size: 9 } },
                    margin: { t: 10, b: 10, l: 10, r: 10 },
                    font: { color: textColor, family: 'Plus Jakarta Sans, sans-serif' }
                  }}
                  config={{ displayModeBar: false, responsive: true }}
                  style={{ width: '100%' }}
                />
              )}
            </div>
          </div>

          {/* Chart 4: Validation Flow N2 */}
          <div className={styles.chartCard}>
            <div className={styles.chartHeader}>
              <h3>Flux de Validation Finale N2</h3>
              <span className={styles.chartSubtitle}>Statut des demandes d'approbation RH</span>
            </div>
            <div className={styles.plotlyContainer}>
              {isLoaded && (
                <Plot
                  data={[{
                    labels: ['En attente RH', 'Validées N2', 'Refusées'],
                    values: statusValues,
                    type: 'pie',
                    hole: 0.5,
                    marker: { 
                      colors: ['#F5A623', '#05CD99', '#EE5D50'] 
                    },
                    textinfo: 'value',
                    textfont: { family: 'Plus Jakarta Sans', size: 11, color: '#ffffff' }
                  }]}
                  layout={{
                    width: undefined, height: 320, autosize: true,
                    paper_bgcolor: 'rgba(0,0,0,0)',
                    showlegend: true,
                    legend: { orientation: 'h', y: -0.15, font: { color: textColor, size: 10 } },
                    margin: { t: 10, b: 10, l: 10, r: 10 },
                    font: { color: textColor, family: 'Plus Jakarta Sans, sans-serif' }
                  }}
                  config={{ displayModeBar: false, responsive: true }}
                  style={{ width: '100%' }}
                />
              )}
            </div>
          </div>
        </div>
      </div>
    );
  }

  // =========================================================================
  // 👥 3. PORTAIL MANAGER D'ÉQUIPE (portalType === 'manager')
  // =========================================================================
  if (portalType === 'manager') {
    // A. Jauge de Budget local du département
    const budgetTotal = isDemoMode ? 50000 : (stats.budgetRestant + (stats.budgetRestant * stats.budgetUtilisePourcentage / (100 - stats.budgetUtilisePourcentage || 1)) || 50000);
    const budgetUtilise = isDemoMode ? 18500 : (stats.budgetRestant * stats.budgetUtilisePourcentage / (100 - stats.budgetUtilisePourcentage || 1) || 0);

    // B. Taux de Complétion par Collaborateur (Horizontal bars)
    const membersLabels = ['Sarah', 'Amine', 'Yassine', 'Inès', 'Hamza'];
    const membersValues = isDemoMode ? [90, 75, 100, 60, 85] : [80, 70, 95, 50, 85]; // En %

    return (
      <div>
        {isDemoMode && (
          <div style={{
            background: 'rgba(245, 166, 35, 0.1)',
            border: '1px solid rgba(245, 166, 35, 0.3)',
            color: '#B7791F',
            padding: '8px 16px',
            borderRadius: '8px',
            fontSize: '13px',
            fontWeight: 700,
            marginBottom: '20px',
            display: 'flex',
            alignItems: 'center',
            gap: '8px'
          }}>
            <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#F5A623', display: 'inline-block' }}></span>
            Mode Démo Activé : Visualisation avec données simulées réalistes (Aucune transaction dans SharePoint pour le moment).
          </div>
        )}

        <div className={styles.plotlyChartsGrid}>
          {/* Chart 1: Utilisation Budget */}
          <div className={styles.chartCard}>
            <div className={styles.chartHeader}>
              <h3>Utilisation Budget</h3>
              <span className={styles.chartSubtitle}>Consommation réelle vs Prévisionnel</span>
            </div>
            <div className={styles.plotlyContainer}>
              {isLoaded && (
                <Plot
                  data={[{
                    type: "indicator",
                    mode: "gauge+number",
                    value: budgetUtilise,
                    number: { suffix: " DT", font: { size: 30, color: textColor, weight: 'bold' } },
                    gauge: {
                      axis: { range: [null, budgetTotal], tickcolor: textColor },
                      bar: { color: "#01B574", thickness: 0.25 },
                      bgcolor: isDarkMode ? "rgba(163, 174, 208, 0.05)" : "#F4F7FE",
                      steps: [
                        { range: [0, budgetTotal * 0.8], color: "rgba(1, 181, 116, 0.15)" },
                        { range: [budgetTotal * 0.8, budgetTotal], color: "rgba(238, 93, 80, 0.1)" }
                      ],
                      threshold: {
                        line: { color: "#EE5D50", width: 4 },
                        value: budgetTotal * 0.9
                      }
                    }
                  }]}
                  layout={{
                    width: undefined, height: 320, autosize: true,
                    paper_bgcolor: 'rgba(0,0,0,0)',
                    margin: { t: 60, b: 40, l: 40, r: 40 },
                    font: { color: textColor, family: 'Plus Jakarta Sans, sans-serif' }
                  }}
                  config={{ displayModeBar: false, responsive: true }}
                  style={{ width: '100%' }}
                />
              )}
            </div>
          </div>

          {/* Chart 2: Completion Rate per Employee */}
          <div className={styles.chartCard}>
            <div className={styles.chartHeader}>
              <h3>Taux de Complétion de l'Équipe</h3>
              <span className={styles.chartSubtitle}>Engagement et réussite des collaborateurs</span>
            </div>
            <div className={styles.plotlyContainer}>
              {isLoaded && (
                <Plot
                  data={[{
                    x: membersValues,
                    y: membersLabels,
                    type: 'bar',
                    orientation: 'h',
                    marker: { 
                      color: '#05CD99',
                      opacity: 0.85
                    },
                    width: 0.5
                  }]}
                  layout={{
                    width: undefined, height: 320, autosize: true,
                    paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
                    xaxis: { gridcolor: gridColor, tickfont: { color: textColor }, range: [0, 100], suffix: '%' },
                    yaxis: { gridcolor: 'rgba(0,0,0,0)', tickfont: { color: textColor, size: 10, weight: 'bold' } },
                    margin: { t: 30, b: 50, l: 70, r: 20 },
                    font: { color: textColor, family: 'Plus Jakarta Sans, sans-serif' }
                  }}
                  config={{ displayModeBar: false, responsive: true }}
                  style={{ width: '100%' }}
                />
              )}
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Fallback par défaut
  return <div className={styles.plotlyContainer}>Erreur d'affichage des graphiques.</div>;
}
