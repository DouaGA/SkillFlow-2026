// @ts-nocheck
import * as React from 'react';
import { useState, useEffect } from 'react';
import styles from './PowerBIDashboard.module.scss';

export interface IPowerBIDashboardProps {
  stats?: any;
}

// ─── Composants de Graphiques ────────────────────────────────────────────────
const TrendLine = ({ data, color }) => {
  const width = 600;
  const height = 180;
  const padding = 20;
  const max = Math.max(...data, 10);
  
  const points = data.map((val, i) => {
    const x = (i / (data.length - 1)) * (width - padding * 2) + padding;
    const y = height - ((val / max) * (height - padding * 2) + padding);
    return `${x},${y}`;
  }).join(' ');

  return (
    <svg width="100%" height={height} viewBox={`0 0 ${width} ${height}`} style={{ overflow: 'visible' }}>
      <defs>
        <linearGradient id="lineGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={color} stopOpacity="0.3" />
          <stop offset="100%" stopColor={color} stopOpacity="0" />
        </linearGradient>
      </defs>
      <polyline points={points} className={styles.linePath} style={{ stroke: color }} />
      <path d={`M ${padding},${height} L ${points} L ${width - padding},${height} Z`} fill="url(#lineGrad)" />
    </svg>
  );
};

export default function PowerBIDashboard({ stats }: IPowerBIDashboardProps): JSX.Element {
  const [activeTab, setActiveTab] = useState('General');
  const [filterDomain, setFilterDomain] = useState('Tous');
  const [isUpdating, setIsUpdating] = useState(false);
  const [localStats, setLocalStats] = useState(stats);

  // Simulation de mise à jour des filtres
  const handleApplyFilters = () => {
    setIsUpdating(true);
    setTimeout(() => {
      setIsUpdating(false);
      // Ici on pourrait filtrer les stats localement
    }, 800);
  };

  useEffect(() => {
    setLocalStats(stats);
  }, [stats]);

  const formationKPIs = localStats?.formationKPIs || {};
  const approbations = localStats?.approbations || {};
  const historyData = [15, 22, 18, 30, 42, 35, 50, 45, 60, 55];

  return (
    <div className={styles.container}>
      {/* Top Header SkillFlow */}
      <div className={styles.topBar}>
        <div>
          <h1 className={styles.topTitle}>Dashboard BI SkillFlow</h1>
          <p className={styles.topSubtitle}>Analyse prédictive et supervision des formations</p>
        </div>
        <div className={styles.tabNav}>
          <button 
            className={`${styles.tabBtn} ${activeTab === 'General' ? styles.active : ''}`} 
            onClick={() => setActiveTab('General')}
          >
            General Insights
          </button>
          <button 
            className={`${styles.tabBtn} ${activeTab === 'User' ? styles.active : ''}`} 
            onClick={() => setActiveTab('User')}
          >
            User Level
          </button>
          <button 
            className={`${styles.tabBtn} ${activeTab === 'Contact' ? styles.active : ''}`} 
            onClick={() => setActiveTab('Contact')}
          >
            Contact
          </button>
        </div>
      </div>

      {activeTab === 'General' && (
        <div className={isUpdating ? styles.loadingOverlay : ''}>
          {/* KPI Cards Row */}
          <div className={styles.kpiRow}>
            <div className={styles.kpiCard}>
              <span className={styles.kpiLabel}>Demandes Totales</span>
              <span className={styles.kpiValue}>{approbations.totalEnAttente + approbations.totalApprouvees + approbations.totalRejetees || 0}</span>
              <span className={styles.trendUp}>↑ +15% ce mois</span>
            </div>
            <div className={styles.kpiCard}>
              <span className={styles.kpiLabel}>Taux d'Approbation</span>
              <span className={styles.kpiValue}>{approbations.tauxApprobation || 0}%</span>
              <span className={styles.trendNeutral}>Stable</span>
            </div>
            <div className={styles.kpiCard}>
              <span className={styles.kpiLabel}>Budget Engagé</span>
              <span className={styles.kpiValue}>{(localStats?.budget?.budgetUtilise || 0).toLocaleString()} TND</span>
              <span className={styles.trendDown}>↓ -5% budget</span>
            </div>
            <div className={styles.kpiCard}>
              <span className={styles.kpiLabel}>Délai Moyen</span>
              <span className={styles.kpiValue}>{approbations.tempsValidationMoyen || 0} jours</span>
              <span className={styles.trendUp}>↑ +2j vs N-1</span>
            </div>
          </div>

          <div className={styles.mainGrid}>
            <div className={styles.chartPanel}>
              <div className={styles.panelHeader}>
                <h3 className={styles.panelTitle}>Évolution du Catalogue</h3>
                <span className={styles.badge}>Live Data</span>
              </div>
              <TrendLine data={historyData} color="#4318FF" />
            </div>

            {/* Sidebar Filtres Fonctionnels */}
            <div className={styles.filterPane}>
              <h3 className={styles.panelTitle} style={{ marginBottom: '20px' }}>Filtres de recherche</h3>
              
              <div className={styles.filterGroup}>
                <label>Période d'analyse</label>
                <input type="range" className={styles.rangeInput} />
              </div>

              <div className={styles.filterGroup}>
                <label>Domaine de Formation</label>
                <select 
                  className={styles.selectInput}
                  value={filterDomain}
                  onChange={(e) => setFilterDomain(e.target.value)}
                >
                  <option value="Tous">Tous les domaines</option>
                  <option value="IT">Technologie & IT</option>
                  <option value="Soft">Soft Skills</option>
                </select>
              </div>

              <button 
                className={styles.applyBtn}
                onClick={handleApplyFilters}
                disabled={isUpdating}
              >
                {isUpdating ? 'Mise à jour...' : 'Appliquer les filtres'}
              </button>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'User' && (
        <div className={styles.chartPanel}>
          <h3 className={styles.panelTitle}>Analyse au Niveau Utilisateur</h3>
          <p style={{ color: '#A3AED0' }}>Ici s'afficheront les statistiques individuelles par employé.</p>
        </div>
      )}

      {activeTab === 'Contact' && (
        <div className={styles.chartPanel}>
          <h3 className={styles.panelTitle}>Support Technique SkillFlow</h3>
          <p style={{ color: '#A3AED0' }}>Contactez l'administrateur pour toute question sur les données BI.</p>
        </div>
      )}
    </div>
  );
}
