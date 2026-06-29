import { PnPService } from './PnPService';

export interface ITalent9Box {
  Id?: number;
  EmployeId: number;
  Performance: number; // 1-3
  Potential: number;   // 1-3
  FiscalYear: number;
  Notes?: string;
  EmployeNom?: string;
  EmployeEmail?: string;
}

export class Talent9BoxService {
  private static readonly LIST_NAME = 'Talent9Box';

  public static async getMatrixData(managerId: number): Promise<ITalent9Box[]> {
    try {
      // On récupère tout pour la démo. 
      // Si managerId > 0, le filtrage se fera plus précisément (ou via OData filter sur EmployeLookup/ManagerId si configuré)
      const allItems = await PnPService.queryList<any>(this.LIST_NAME, {
        select: ['*', 'EmployeLookup/Title', 'EmployeLookup/Email'],
        expand: ['EmployeLookup']
      });

      return allItems.map(item => ({
        Id: item.Id,
        EmployeId: item.EmployeId,
        Performance: item.Performance || 2,
        Potential: item.Potential || 2,
        FiscalYear: item.FiscalYear || new Date().getFullYear(),
        Notes: item.Notes || '',
        EmployeNom: item.EmployeLookup?.Title || 'Employé',
        EmployeEmail: item.EmployeLookup?.Email || ''
      }));
    } catch (error) {
      console.error('❌ Error getting Talent 9-Box data:', error);
      return [];
    }
  }

  public static async updateTalentScore(id: number, performance: number, potential: number): Promise<boolean> {
    try {
      await PnPService.updateListItem(this.LIST_NAME, id, {
        Performance: performance,
        Potential: potential
      });
      return true;
    } catch (error) {
      console.error('❌ Error updating Talent 9-Box score:', error);
      return false;
    }
  }

  public static async createTalentScore(data: ITalent9Box): Promise<number | null> {
    try {
      const result = await PnPService.createListItem(this.LIST_NAME, {
        EmployeLookupId: data.EmployeId,
        Performance: data.Performance,
        Potential: data.Potential,
        FiscalYear: data.FiscalYear,
        Notes: data.Notes
      });
      return result?.Id || null;
    } catch (error) {
      console.error('❌ Error creating Talent 9-Box score:', error);
      return null;
    }
  }
}
