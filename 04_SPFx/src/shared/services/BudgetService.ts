// ═══════════════════════════════════════════════════════════════════════════════
// BudgetService.ts - Gestion des budgets formation
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface IBudget {
  Id?: number;
  Title?: string;
  DepartmentId?: number;
  AnnualBudget?: number;
  Spent?: number;
  Forecast?: number;
  FiscalYear?: number;
  AlertThreshold?: number;
}

export class BudgetService {
  private static readonly LIST_NAME = 'BudgetsFormation';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Training budget management');
      
      const fieldsToAdd = [
        { name: 'AnnualBudget', type: 'number' },
        { name: 'Spent', type: 'number' },
        { name: 'Forecast', type: 'number' },
        { name: 'FiscalYear', type: 'number' },
        { name: 'AlertThreshold', type: 'number' }
      ];

      for (const field of fieldsToAdd) {
        await PnPService.addFieldToList(this.LIST_NAME, field.name, field.type as any, false);
      }

      // expert relation
      await PnPService.addLookupFieldToList(this.LIST_NAME, 'DepartmentLookup', 'Departements', 'Title');
      
      console.log('✅ BudgetsFormation list initialized (Expert Edition)');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  public static async getAllBudgets(): Promise<IBudget[]> {
    try {
      // Removing orderBy: 'FiscalYear' because if the list is newly created and empty/unindexed, it throws an error in PnPjs
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        orderBy: 'Id'
      });
      return items.map(item => this.mapToDTO(item));
    } catch (error: unknown) {
      console.error('❌ Erreur getAllBudgets:', error);
      return [];
    }
  }

  private static mapToDTO(item: any): IBudget {
    return {
      Id: item.Id,
      Title: item.Title || `Département ${item.Id}`,
      AnnualBudget: item.BudgetAnnuel || item.AnnualBudget || 0,
      Spent: item.BudgetConsomme || item.Spent || 0,
      Forecast: item.Forecast || 0,
      FiscalYear: item.FiscalYear || new Date().getFullYear(),
      AlertThreshold: item.AlertThreshold || 80
    };
  }

  public static async getBudgetById(id: number): Promise<IBudget | null> {
    try {
      const item = await PnPService.getListItem(this.LIST_NAME, id);
      return item ? this.mapToDTO(item) : null;
    } catch (error: unknown) {
      console.error('Erreur getBudgetById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getBudgetByDepartmentAndYear(deptId: number, year?: number): Promise<IBudget | null> {
    try {
      const items = await PnPService.queryList(this.LIST_NAME, {filter: `DepartmentId eq ${deptId} or DepartementId eq ${deptId}`});
      return items.length > 0 ? this.mapToDTO(items[0]) : null;
    } catch (error: unknown) {
      console.error('Erreur getBudgetByDepartmentAndYear:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  /**
   * Récupère le budget par le nom du département (chaîne de caractères)
   */
  public static async getBudgetByDepartmentName(deptName: string): Promise<IBudget | null> {
    try {
      if (!deptName) return null;
      const safeDept = deptName.replace(/'/g, "''");
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `substringof('${safeDept}', Title) or Title eq '${safeDept}'`
      });
      return items.length > 0 ? this.mapToDTO(items[0]) : null;
    } catch (error: unknown) {
      console.error(`Erreur getBudgetByDepartmentName pour ${deptName}:`, error);
      return null;
    }
  }

  /**
   * Vérifie si le budget du département peut accepter une nouvelle dépense
   */
  public static async canApproveBudget(deptName: string, amountRequested: number): Promise<{
    canApprove: boolean;
    remaining: number;
    budget: IBudget | null;
  }> {
    try {
      const budget = await this.getBudgetByDepartmentName(deptName);
      if (!budget) {
        console.warn(`⚠️ Aucun budget trouvé pour le département: ${deptName}`);
        return { canApprove: true, remaining: 0, budget: null }; // Pas de limite si pas de budget
      }
      
      const remaining = (budget.AnnualBudget || 0) - (budget.Spent || 0);
      const canApprove = remaining >= amountRequested;
      
      console.log(`💰 [Budget Check] ${deptName}: Remaining=${remaining}, Requested=${amountRequested}, CanApprove=${canApprove}`);
      
      return { canApprove, remaining, budget };
    } catch (error: unknown) {
      console.error('BudgetService.canApproveBudget error:', error);
      return { canApprove: false, remaining: 0, budget: null };
    }
  }

  /**
   * Met à jour le budget consommé après approbation d'une demande
   */
  public static async updateSpentBudget(deptName: string, amountToAdd: number): Promise<boolean> {
    try {
      const budget = await this.getBudgetByDepartmentName(deptName);
      if (!budget || !budget.Id) {
        console.warn(`⚠️ Impossible de mettre à jour le budget: département non trouvé (${deptName})`);
        return false;
      }
      
      const newSpent = (budget.Spent || 0) + amountToAdd;
      await PnPService.updateListItem(this.LIST_NAME, budget.Id, {
        Spent: newSpent
      });
      
      console.log(`✅ Budget mis à jour pour ${deptName}: +${amountToAdd} DT (Total: ${newSpent})`);
      return true;
    } catch (error: unknown) {
      console.error(`Erreur updateSpentBudget:`, error);
      return false;
    }
  }

  private static mapToSP(budget: Partial<IBudget>): any {
    const spData: any = {};
    if (budget.Title) spData.Title = budget.Title;
    
    // Le champ DepartmentId est un Lookup, SharePoint REST attend donc 'DepartmentIdId'
    spData.DepartmentIdId = budget.DepartmentId || 1;
    
    if (budget.AnnualBudget !== undefined) {
      spData.AnnualBudget = budget.AnnualBudget;
    }
    
    if (budget.Spent !== undefined) {
      spData.Spent = budget.Spent;
    }
    
    if (budget.Forecast !== undefined) spData.Forecast = budget.Forecast;
    if (budget.FiscalYear !== undefined) spData.FiscalYear = budget.FiscalYear;
    if (budget.AlertThreshold !== undefined) spData.AlertThreshold = budget.AlertThreshold;
    return spData;
  }

  public static async createBudget(budget: IBudget): Promise<any> {
    try {
      const spData = this.mapToSP(budget);
      console.log('🚀 PAYLOAD SENT TO SP (Create):', spData);
      return await PnPService.createListItem(this.LIST_NAME, spData);
    } catch (error: unknown) {
      console.error('Erreur createBudget:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updateBudget(id: number, budget: IBudget): Promise<any> {
    try {
      const spData = this.mapToSP(budget);
      console.log('🚀 PAYLOAD SENT TO SP (Update):', spData);
      return await PnPService.updateListItem(this.LIST_NAME, id, spData);
    } catch (error: unknown) {
      console.error('Erreur updateBudget:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deleteBudget(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deleteBudget:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  /**
   * US13: Retourne le trimestre courant (1-4)
   */
  public static getCurrentQuarter(): number {
    return Math.floor(new Date().getMonth() / 3) + 1;
  }

  /**
   * US19: Récupère le détail des allocations trimestrielles pour un département
   */
  public static async getQuarterlyBreakdown(deptName: string): Promise<{
    quarter: number;
    budget: number;
    spent: number;
    remaining: number;
    percentage: number;
  }[]> {
    try {
      const budget = await this.getBudgetByDepartmentName(deptName);
      if (!budget) return [];

      const annualBudget = budget.AnnualBudget || 0;
      const annualSpent = budget.Spent || 0;
      const quarterlyBudget = Math.floor(annualBudget / 4);
      const currentQ = this.getCurrentQuarter();

      return [1, 2, 3, 4].map(q => {
        const qSpent = q < currentQ
          ? Math.floor(annualSpent / Math.max(currentQ, 1))
          : q === currentQ
            ? annualSpent - Math.floor(annualSpent / Math.max(currentQ, 1)) * (currentQ - 1)
            : 0;
        const remaining = quarterlyBudget - qSpent;
        const percentage = quarterlyBudget > 0 ? Math.round((qSpent / quarterlyBudget) * 100) : 0;
        return { quarter: q, budget: quarterlyBudget, spent: qSpent, remaining, percentage };
      });
    } catch (error: unknown) {
      console.error('Erreur getQuarterlyBreakdown:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }
}


