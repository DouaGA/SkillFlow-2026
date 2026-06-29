// ═══════════════════════════════════════════════════════════════════════════════
// PlanDevService.ts - Gestion des plans de développement
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface IPlanDev {
  Id?: number;
  Employe: string;
  Manager: string;
  Annee: number;
  SkillsCibles?: string[];
  FormationsPlanifiees?: string;
  DateCreation?: string;
  DateRevue?: string;
  Statut?: string;
  Feedback?: string;
}

export class PlanDevService {
  private static readonly LIST_NAME = 'PlansDevDeveloppement';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Development plans management');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  public static async getAllPlans(): Promise<IPlanDev[]> {
    try {
      return await PnPService.getListItems('PlansDevDeveloppement');
    } catch (error: unknown) {
      console.error('Erreur getAllPlans:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getPlanById(id: number): Promise<IPlanDev | null> {
    try {
      return await PnPService.getListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur getPlanById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getPlansByEmploye(employeId: string): Promise<IPlanDev[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `Employe eq '${employeId}'`});
    } catch (error: unknown) {
      console.error('Erreur getPlansByEmploye:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getPlanByEmployeAndYear(employeId: string, year: number): Promise<IPlanDev | null> {
    try {
      const items = await PnPService.queryList(this.LIST_NAME, 
        {filter: `Employe eq '${employeId}' AND Annee eq ${year}`});
      return items.length > 0 ? items[0] : null;
    } catch (error: unknown) {
      console.error('Erreur getPlanByEmployeAndYear:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async createPlan(plan: IPlanDev): Promise<any> {
    try {
      plan.DateCreation = new Date().toISOString();
      plan.Statut = 'Brouillon';
      return await PnPService.createListItem('PlansDevDeveloppement', plan);
    } catch (error: unknown) {
      console.error('Erreur createPlan:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updatePlan(id: number, plan: IPlanDev): Promise<any> {
    try {
      return await PnPService.updateListItem(this.LIST_NAME, id, plan);
    } catch (error: unknown) {
      console.error('Erreur updatePlan:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async approvePlan(id: number, managerfeedback: string): Promise<void> {
    try {
      const plan = await this.getPlanById(id);
      if (plan) {
        plan.Statut = 'Approuve';
        plan.Feedback = managerfeedback;
        await this.updatePlan(id, plan);
      }
    } catch (error: unknown) {
      console.error('Erreur approvePlan:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async startPlan(id: number): Promise<void> {
    try {
      const plan = await this.getPlanById(id);
      if (plan) {
        plan.Statut = 'EnCours';
        await this.updatePlan(id, plan);
      }
    } catch (error: unknown) {
      console.error('Erreur startPlan:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async completePlan(id: number): Promise<void> {
    try {
      const plan = await this.getPlanById(id);
      if (plan) {
        plan.Statut = 'Termine';
        plan.DateRevue = new Date().toISOString();
        await this.updatePlan(id, plan);
      }
    } catch (error: unknown) {
      console.error('Erreur completePlan:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deletePlan(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deletePlan:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }
}


