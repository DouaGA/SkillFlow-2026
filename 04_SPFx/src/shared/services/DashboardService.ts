/**
 * DashboardService - Service pour générer les KPIs et statistiques du tableau de bord
 * Collecte les données de FormationService, SessionService, DemandeService, ApprobationService
 */

import { FormationService } from './FormationService';
import { SessionService } from './SessionService';
import { DemandeService } from './DemandeService';
import { ApprobationService } from './ApprobationService';
import { BudgetService } from './BudgetService';

export type ApprobationEtape = 'Manager' | 'RH' | 'Admin' | 'Employe';

export interface IKPIFormations {
  totalFormations: number;
  formationsActives: number;
  formationParDomaine: Record<string, number>;
  tauxUtilisation: number; // %
  placesOccupees: number;
  placesDisponibles: number;
}

export interface IKPIApprobations {
  totalEnAttente: number;
  totalApprouvees: number;
  totalRejetees: number;
  tauxApprobation: number; // %
  tempsValidationMoyen: number; // en jours
  parEtape: {
    manager: number;
    rh: number;
    admin: number;
    employe: number;
  };
}

export interface IKPIBudget {
  budgetTotal: number;
  budgetUtilise: number;
  budgetDisponible: number;
  tauxUtilisation: number; // %
  coutParDomaine: Record<string, number>;
}

export interface IKPISessions {
  totalSessions: number;
  sessionsActive: number;
  sessionsTerminees: number;
  tauxCompletionSessions: number; // %
  participantsMoyenParSession: number;
  tauxPresence: number; // %
  totalParticipants: number;
}

export interface IKPIEmployes {
  totalEmployes: number;
  employesEnFormation: number;
  employesCompletionRate: number; // %
  progression: {
    [key: string]: {
      total: number;
      complets: number;
      pourcentage: number;
    };
  };
}

export interface IDashboardData {
  timestamp: string;
  formations: IKPIFormations;
  approbations: IKPIApprobations;
  budget: IKPIBudget;
  sessions: IKPISessions;
  employes: IKPIEmployes;
  tendances?: {
    formationsParMois: number[];
    approbationsParMois: number[];
  };
}

export class DashboardService {
  private static cache: Map<string, { data: any; timestamp: number }> = new Map();

  /**
   * Récupère les données KPI du tableau de bord
   */
  public static async getDashboardData(): Promise<IDashboardData> {
    try {
      const timestamp = new Date().toISOString();

      const [formations, approbations, budget, sessions, employes] = await Promise.all([
        this.getKPIFormations(),
        this.getKPIApprobations(),
        this.getKPIBudget(),
        this.getKPISessions(),
        this.getKPIEmployes()
      ]);

      return {
        timestamp,
        formations,
        approbations,
        budget,
        sessions,
        employes
      };
    } catch (error) {
      console.error('❌ Error getting dashboard data:', error);
      throw error;
    }
  }

  /**
   * Récupère les KPI Formations
   */
  public static async getKPIFormations(): Promise<IKPIFormations> {
    try {
      // Pour l'admin, on veut voir TOUTES les formations (actives ou non) dans le total global
      const formations = await FormationService.getAll(false);
      
      const formationParDomaine: Record<string, number> = {};
      let placesOccupees = 0;
      let placesDisponibles = 0;

      formations.forEach(f => {
        // Grouper par domaine
        formationParDomaine[f.Domaine] = (formationParDomaine[f.Domaine] || 0) + 1;
        placesOccupees += (f.PlacesDisponibles - (f.PlacesDisponibles || 0));
        placesDisponibles += f.PlacesDisponibles;
      });

      const tauxUtilisation = placesDisponibles > 0 ? (placesOccupees / placesDisponibles) * 100 : 0;

      return {
        totalFormations: formations.length,
        formationsActives: formations.filter(f => f.Actif).length,
        formationParDomaine,
        tauxUtilisation: Math.round(tauxUtilisation),
        placesOccupees,
        placesDisponibles
      };
    } catch (error) {
      console.error('❌ Error getting KPI formations:', error);
      return {
        totalFormations: 0,
        formationsActives: 0,
        formationParDomaine: {},
        tauxUtilisation: 0,
        placesOccupees: 0,
        placesDisponibles: 0
      };
    }
  }

  /**
   * Récupère les KPI Approbations
   */
  public static async getKPIApprobations(): Promise<IKPIApprobations> {
    try {
      // ✅ Récupérer à la fois les stats d'approbations flux et les demandes directes
      const [stats, , demandes] = await Promise.all([
        ApprobationService.getStatistics(),
        ApprobationService.getAll(),
        DemandeService.getAllDemandes()
      ]);

      // Synthèse des données pour être sûr de ne rien rater
      const totalDemandes = demandes.length;
      const totalEnAttente = demandes.filter(d => d.Status === 'Soumise' || d.Status === 'Approuvee_Manager').length;
      const totalApprouvees = demandes.filter(d => d.Status === 'Acceptee').length;
      const totalRejetees = demandes.filter(d => d.Status === 'Rejetee').length;

      const total = totalDemandes;
      const tauxApprobation = total > 0 ? (totalApprouvees / total) * 100 : 0;

      // Calculer le temps moyen d'approbation (basé sur les demandes si possible)
      let tempsTotal = 0;
      let count = 0;
      demandes.forEach(d => {
        if (d.Status === 'Acceptee' && d.DateSoumission && d.DateApprobationRH) {
          const start = new Date(d.DateSoumission);
          const end = new Date(d.DateApprobationRH);
          const jours = (end.getTime() - start.getTime()) / (1000 * 60 * 60 * 24);
          if (jours >= 0) {
            tempsTotal += jours;
            count++;
          }
        }
      });
      const tempsValidationMoyen = count > 0 ? Math.round(tempsTotal / count) : 0;

      return {
        totalEnAttente: totalEnAttente || stats.totalAttente,
        totalApprouvees: totalApprouvees || stats.totalapprouvees,
        totalRejetees: totalRejetees || stats.totalrejetees,
        tauxApprobation: Math.round(tauxApprobation),
        tempsValidationMoyen,
        parEtape: {
          manager: stats.parEtape.manager || 0,
          rh: stats.parEtape.rh || 0,
          admin: stats.parEtape.admin || 0,
          employe: stats.parEtape.employe || 0
        }
      };
    } catch (error) {
      console.error('❌ Error getting KPI approbations:', error);
      return {
        totalEnAttente: 0,
        totalApprouvees: 0,
        totalRejetees: 0,
        tauxApprobation: 0,
        tempsValidationMoyen: 0,
        parEtape: { manager: 0, rh: 0, admin: 0, employe: 0 }
      };
    }
  }

  /**
   * Récupère les KPI Budget
   */
  public static async getKPIBudget(): Promise<IKPIBudget> {
    try {
      const [budgets, demandes] = await Promise.all([
        BudgetService.getAllBudgets(),
        DemandeService.getAllDemandes()
      ]);
      
      const now = new Date();
      const currentMonth = now.getMonth();
      const currentYear = now.getFullYear();

      let budgetTotal = 0;
      let budgetUtilise = 0;
      let budgetMois = 0;

      budgets.forEach(b => {
        budgetTotal += b.AnnualBudget || 0;
        budgetUtilise += b.Spent || 0;
      });

      // Calculer le budget du mois basé sur les demandes approuvées ce mois-ci
      demandes.forEach(d => {
        if (d.Status === 'Acceptee' && d.DateApprobationRH) {
          const dateApprobation = new Date(d.DateApprobationRH);
          if (dateApprobation.getMonth() === currentMonth && dateApprobation.getFullYear() === currentYear) {
            budgetMois += d.BudgetDemande || 0;
          }
        }
      });

      const budgetDisponible = budgetTotal - budgetUtilise;
      const tauxUtilisation = budgetTotal > 0 ? (budgetUtilise / budgetTotal) * 100 : 0;

      return {
        budgetTotal: budgetMois > 0 ? budgetMois : budgetTotal, // On renvoie le budget mois si dispo pour la carte
        budgetUtilise,
        budgetDisponible,
        tauxUtilisation: Math.round(tauxUtilisation),
        coutParDomaine: {}
      };
    } catch (error) {
      console.error('❌ Error getting KPI budget:', error);
      return {
        budgetTotal: 0,
        budgetUtilise: 0,
        budgetDisponible: 0,
        tauxUtilisation: 0,
        coutParDomaine: {}
      };
    }
  }

  /**
   * Récupère les KPI Sessions
   */
  public static async getKPISessions(): Promise<IKPISessions> {
    try {
      const sessions = await SessionService.getAll();

      let totalSessions = sessions.length;
      let sessionsActive = sessions.filter(s => 
        (s.Statut === 'Confirmée' || s.Statut === 'Programmée' || s.Statut === 'Proposée')
      ).length;
      let sessionsTerminees = sessions.filter(s => s.Statut === 'Terminée').length;
      let tauxCompletionSessions = totalSessions > 0 ? (sessionsTerminees / totalSessions) * 100 : 0;
      
      let totalParticipants = 0;
      let totalPlaces = 0;
      
      sessions.forEach(s => {
        totalParticipants += s.PlacesOccupees;
        totalPlaces += s.PlacesMax;
      });

      const participantsMoyenParSession = totalSessions > 0 ? Math.round(totalParticipants / totalSessions) : 0;
      const tauxPresence = totalPlaces > 0 ? (totalParticipants / totalPlaces) * 100 : 0;

      // Filtrer les participants du mois pour le KPI Inscrits
      const now = new Date();
      let participantsMois = 0;
      sessions.forEach(s => {
        if (s.DateDebut) {
          const d = new Date(s.DateDebut);
          if (d.getMonth() === now.getMonth() && d.getFullYear() === now.getFullYear()) {
            participantsMois += s.PlacesOccupees;
          }
        }
      });

      return {
        totalSessions,
        sessionsActive,
        sessionsTerminees,
        tauxCompletionSessions: Math.round(tauxCompletionSessions),
        participantsMoyenParSession,
        tauxPresence: Math.round(tauxPresence),
        totalParticipants: participantsMois || totalParticipants
      };
    } catch (error) {
      console.error('❌ Error getting KPI sessions:', error);
      return {
        totalSessions: 0,
        sessionsActive: 0,
        sessionsTerminees: 0,
        tauxCompletionSessions: 0,
        participantsMoyenParSession: 0,
        tauxPresence: 0,
        totalParticipants: 0
      };
    }
  }

  /**
   * Récupère les KPI Employés
   */
  public static async getKPIEmployes(): Promise<IKPIEmployes> {
    try {
      const demandes = await DemandeService.getAllDemandes();
      const approbations = await ApprobationService.getAll();

      // Un employé unique par demande
      const employesSet = new Set<number>();
      const employesEnFormation = new Set<number>();
      const progression: Record<string, { total: number; complets: number; pourcentage: number }> = {};

      demandes.forEach(d => {
        if (d.EmployeId) employesSet.add(d.EmployeId);
        if (d.Status === 'Acceptee' && d.EmployeId) {
          employesEnFormation.add(d.EmployeId);
        }
      });

      approbations.forEach(app => {
        if (app.Statut === 'Approuvee' && app.EmployeId) {
          employesEnFormation.add(app.EmployeId);
        }
        if (app.Domaine) {
          if (!progression[app.Domaine]) {
            progression[app.Domaine] = { total: 0, complets: 0, pourcentage: 0 };
          }
          progression[app.Domaine].total++;
          if (app.Statut === 'Approuvee') {
            progression[app.Domaine].complets++;
          }
        }
      });

      // Calculer les pourcentages
      Object.keys(progression).forEach(domaine => {
        const total = progression[domaine].total;
        progression[domaine].pourcentage = total > 0 ? Math.round((progression[domaine].complets / total) * 100) : 0;
      });

      const totalEmployes = employesSet.size;
      const employesCompletionRate = totalEmployes > 0 ? Math.round((employesEnFormation.size / totalEmployes) * 100) : 0;

      return {
        totalEmployes,
        employesEnFormation: employesEnFormation.size,
        employesCompletionRate,
        progression
      };
    } catch (error) {
      console.error('❌ Error getting KPI employes:', error);
      return {
        totalEmployes: 0,
        employesEnFormation: 0,
        employesCompletionRate: 0,
        progression: {}
      };
    }
  }

  /**
   * Invalide le cache
   */
  public static invalidateCache(key?: string): void {
    if (key) {
      this.cache.delete(key);
    } else {
      this.cache.clear();
    }
  }
}
