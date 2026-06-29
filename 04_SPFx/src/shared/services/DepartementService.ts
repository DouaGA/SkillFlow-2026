// ═══════════════════════════════════════════════════════════════════════════════
// DepartementService.ts - Gestion des départements
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface IDepartement {
  ID?: string;
  Title: string;
  Manager?: any;
  ManagerNom?: string;
  ManagerEmail?: string;
  BudgetFormationAnnuel?: number;
  BudgetAnnuel?: number;
  BudgetConsomme?: number;
  Description?: string;
  Actif?: boolean;
  DateCreation?: string;
}

export class DepartementService {
  private static readonly LIST_NAME = 'Departements';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Gestion des départements');
      
      const fieldsToAdd = [
        { name: 'Manager', type: 'text' },
        { name: 'BudgetFormationAnnuel', type: 'number' },
        { name: 'BudgetConsomme', type: 'number' },
        { name: 'Description', type: 'text' },
        { name: 'Actif', type: 'boolean' },
        { name: 'DateCreation', type: 'datetime' }
      ];

      for (const field of fieldsToAdd) {
        await PnPService.addFieldToList(this.LIST_NAME, field.name, field.type, false);
      }
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  public static async getAllDepartements(): Promise<IDepartement[]> {
    try {
      return await PnPService.queryList<IDepartement>(this.LIST_NAME, {
        filter: 'Actif eq true',
        orderBy: 'Title'
      });
    } catch (error: unknown) {
      console.error('Erreur getAllDepartements:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getDepartementById(id: number): Promise<IDepartement | null> {
    try {
      return await PnPService.getListItem<IDepartement>(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur getDepartementById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getDepartementByName(name: string): Promise<IDepartement | null> {
    try {
      const items = await PnPService.queryList<IDepartement>(this.LIST_NAME, {
        filter: `Title eq '${name}'`
      });
      return items.length > 0 ? items[0] : null;
    } catch (error: unknown) {
      console.error('Erreur getDepartementByName:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async createDepartement(dept: IDepartement): Promise<any> {
    try {
      const itemData = {
        Title: dept.Title,
        Manager: dept.Manager,
        ManagerNom: dept.ManagerNom,
        ManagerEmail: dept.ManagerEmail,
        BudgetFormationAnnuel: dept.BudgetFormationAnnuel || dept.BudgetAnnuel || 0,
        BudgetAnnuel: dept.BudgetAnnuel || dept.BudgetFormationAnnuel || 0,
        BudgetConsomme: dept.BudgetConsomme || 0,
        Description: dept.Description,
        Actif: dept.Actif !== undefined ? dept.Actif : true,
        DateCreation: dept.DateCreation || new Date().toISOString()
      };
      return await PnPService.createListItem(this.LIST_NAME, itemData);
    } catch (error: unknown) {
      console.error('Erreur createDepartement:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updateDepartement(id: number, updates: Partial<IDepartement>): Promise<any> {
    try {
      return await PnPService.updateListItem(this.LIST_NAME, id, updates);
    } catch (error: unknown) {
      console.error('Erreur updateDepartement:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deleteDepartement(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deleteDepartement:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async getDepartementStats(): Promise<any> {
    try {
      const depts = await this.getAllDepartements();
      return {
        totalDepartements: depts.length,
        totalBudgetAlloue: depts.reduce((sum: number, d: IDepartement) => sum + (d.BudgetFormationAnnuel || 0), 0),
        totalBudgetConsomme: depts.reduce((sum: number, d: IDepartement) => sum + (d.BudgetConsomme || 0), 0),
        departementActifs: depts.filter((d: IDepartement) => d.Actif).length,
      };
    } catch (error: unknown) {
      console.error('Erreur getDepartementStats:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getBudgetRemaining(deptId: number): Promise<number | null> {
    try {
      const dept = await this.getDepartementById(deptId);
      if (!dept) return null;
      return (dept.BudgetFormationAnnuel || 0) - (dept.BudgetConsomme || 0);
    } catch (error: unknown) {
      console.error('Erreur getBudgetRemaining:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async archiveDepartement(id: number): Promise<void> {
    try {
      const dept = await this.getDepartementById(id);
      if (dept) {
        dept.Actif = false;
        await this.updateDepartement(id, dept);
      }
    } catch (error: unknown) {
      console.error('Erreur archiveDepartement:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }
}


