export interface IStatsCardsProps {
  stats: {
    formations: number;
    formateurs: number;
    sessions: number;
    inscriptions: number;
    certificatsAttente: number;
    budgetMois: number;
    // Extra KPI fields from DashboardService (for Analytics tab)
    approbations?: any;
    budget?: any;
    sessionKPIs?: any;
    formationKPIs?: any;
    [key: string]: any; // Allow extra live KPI fields
  };
}
