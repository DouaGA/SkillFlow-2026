import * as React from 'react';
import { useState, useEffect } from 'react';
import { DashboardService, type IDashboardData } from '../../../../shared/services/DashboardService';
import { PriorityPanel } from '../../../../shared/components/PriorityPanel/PriorityPanel';
import styles from './DashboardTab.module.scss';
import KPICard from './KPICard';
import KPIChart from './KPIChart';
import { BarChart3, TrendingUp, Users, DollarSign, CheckCircle, AlertCircle } from 'lucide-react';

interface IDashboardTabProps {
  webPartContext?: any;
}

export const DashboardTab: React.FC<IDashboardTabProps> = ({ webPartContext }) => {
  const [dashboardData, setDashboardData] = useState<IDashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await DashboardService.getDashboardData();
      setDashboardData(data);
    } catch (err) {
      console.error('Error loading dashboard data:', err);
      setError('Une erreur est survenue lors du chargement des données du tableau de bord');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className={(styles as any).container}>
        <div className={styles.loadingSpinner}>
          <div className={styles.spinner} />
          <p>Chargement du tableau de bord...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className={(styles as any).container}>
        <div className={styles.errorMessage}>
          <AlertCircle size={32} />
          <p>{error}</p>
          <button onClick={loadDashboardData}>Réessayer</button>
        </div>
      </div>
    );
  }

  if (!dashboardData) {
    return (
      <div className={(styles as any).container}>
        <p>Aucune donnée disponible</p>
      </div>
    );
  }

  const { formations, approbations, budget, sessions, employes } = dashboardData;

  return (
    <div className={styles.dashboardWrapper}>
      {/* Colonne Principale */}
      <div className={styles.mainContent}>
        <div className={styles.dashboard}>
          {/* En-tête */}
          <div className={styles.header}>
            <h1>Tableau de Bord Manager</h1>
            <p>Dernière mise à jour: {new Date(dashboardData.timestamp).toLocaleString('fr-FR')}</p>
            <button onClick={loadDashboardData} className={styles.refreshButton}>
              ↻ Actualiser
            </button>
          </div>

          {/* Section Formations */}
          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>
              <TrendingUp size={24} />
              Formations
            </h2>
            <div className={styles.kpiGrid}>
              <KPICard
                icon={<BarChart3 size={32} />}
                title="Total Formations"
                value={formations.totalFormations}
                subtitle={`${formations.formationsActives} actives`}
                color="blue"
              />
              <KPICard
                icon={<Users size={32} />}
                title="Utilisation Places"
                value={`${formations.tauxUtilisation}%`}
                subtitle={`${formations.placesOccupees}/${formations.placesDisponibles} places`}
                color="green"
                progressBar={formations.tauxUtilisation}
              />
            </div>

            {/* Graphique Formations par Domaine */}
            <div className={styles.chartContainer}>
              <h3>Formations par Domaine</h3>
              <KPIChart
                type="bar"
                data={formations.formationParDomaine}
                title="Répartition par Domaine"
              />
            </div>
          </section>

          {/* Section Approbations */}
          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>
              <CheckCircle size={24} />
              Approbations
            </h2>
            <div className={styles.kpiGrid}>
              <KPICard
                icon={<AlertCircle size={32} />}
                title="En Attente"
                value={approbations.totalEnAttente}
                subtitle="À valider"
                color="gold"
              />
              <KPICard
                icon={<CheckCircle size={32} />}
                title="Approuvées"
                value={approbations.totalApprouvees}
                subtitle={`${approbations.tauxApprobation}% de taux`}
                color="green"
              />
              <KPICard
                icon={<AlertCircle size={32} />}
                title="Rejetées"
                value={approbations.totalRejetees}
                subtitle="Demandes refusées"
                color="red"
              />
            </div>

            {/* Graphique par Étape */}
            <div className={styles.chartContainer}>
              <h3>Approbations par Étape</h3>
              <KPIChart
                type="doughnut"
                data={{
                  'Manager': approbations.parEtape.manager,
                  'RH': approbations.parEtape.rh,
                  'Admin': approbations.parEtape.admin,
                  'Employé': approbations.parEtape.employe
                }}
                colors={['#FF6B6B', '#FFA500', '#4ECDC4', '#45B7D1']}
              />
            </div>

            {/* Métrique de Temps */}
            <div className={styles.metricsRow}>
              <div className={styles.metric}>
                <label>Temps de Validation Moyen</label>
                <span className={(styles as any).largeValue}>{approbations.tempsValidationMoyen} jours</span>
              </div>
            </div>
          </section>

          {/* Section Budget */}
          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>
              <DollarSign size={24} />
              Budget
            </h2>
            <div className={styles.kpiGrid}>
              <KPICard
                icon={<DollarSign size={32} />}
                title="Budget Total"
                value={`${budget.budgetTotal.toLocaleString('fr-FR')} €`}
                subtitle="Allocation annuelle"
                color="blue"
              />
              <KPICard
                icon={<DollarSign size={32} />}
                title="Utilisé"
                value={`${budget.budgetUtilise.toLocaleString('fr-FR')} €`}
                subtitle={`${budget.tauxUtilisation}% du budget`}
                color="green"
                progressBar={budget.tauxUtilisation}
              />
              <KPICard
                icon={<DollarSign size={32} />}
                title="Disponible"
                value={`${budget.budgetDisponible.toLocaleString('fr-FR')} €`}
                subtitle="Reste à allouer"
                color={budget.budgetDisponible > 0 ? 'blue' : 'red'}
              />
            </div>

            {/* Graphique Coût par Domaine */}
            <div className={styles.chartContainer}>
              <h3>Coût par Domaine</h3>
              <KPIChart
                type="bar"
                data={budget.coutParDomaine}
                title="Budget par Domaine (€)"
                formatValue={(v) => `${(v / 1000).toFixed(1)}k€`}
              />
            </div>
          </section>

          {/* Section Sessions */}
          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>
              <Users size={24} />
              Sessions
            </h2>
            <div className={styles.kpiGrid}>
              <KPICard
                icon={<Users size={32} />}
                title="Total Sessions"
                value={sessions.totalSessions}
                subtitle={`${sessions.sessionsActive} actives`}
                color="blue"
              />
              <KPICard
                icon={<Users size={32} />}
                title="Taux de Présence"
                value={`${sessions.tauxPresence}%`}
                subtitle={`${sessions.participantsMoyenParSession} participants/session`}
                color="green"
                progressBar={sessions.tauxPresence}
              />
              <KPICard
                icon={<BarChart3 size={32} />}
                title="Completion"
                value={`${sessions.tauxCompletionSessions}%`}
                subtitle={`${sessions.sessionsTerminees} terminées`}
                color="blue"
              />
            </div>
          </section>

          {/* Section Employés */}
          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>
              <Users size={24} />
              Employés & Progression
            </h2>
            <div className={styles.kpiGrid}>
              <KPICard
                icon={<Users size={32} />}
                title="Total Employés"
                value={employes.totalEmployes}
                subtitle="Actifs"
                color="blue"
              />
              <KPICard
                icon={<Users size={32} />}
                title="En Formation"
                value={employes.employesEnFormation}
                subtitle={`${employes.employesCompletionRate}% du total`}
                color="green"
                progressBar={employes.employesCompletionRate}
              />
            </div>

            {/* Progression par Domaine */}
            <div className={styles.chartContainer}>
              <h3>Progression par Domaine</h3>
              <div className={styles.progressionTable}>
                {Object.entries(employes.progression).map(([domaine, data]) => (
                  <div key={domaine} className={styles.progressionRow}>
                    <span className={styles.progressionLabel}>{domaine}</span>
                    <div className={(styles as any).progressBar}>
                      <div
                        className={(styles as any).progressFill}
                        style={{ width: `${data.pourcentage}%` }}
                      />
                    </div>
                    <span className={(styles as any).progressionValue}>{data.pourcentage}%</span>
                  </div>
                ))}
              </div>
            </div>
          </section>
        </div>
      </div>

      {/* Colonne Latérale - Priorités */}
      <aside className={styles.sidebar}>
        <PriorityPanel role="Manager" />
      </aside>
    </div>
  );
};

export default DashboardTab;
