import { PnPService } from './PnPService';

export interface ISkillMatrix {
  skillName: string;
  category: string;
  employeeLevels: { [employeeId: number]: number };
  averageLevel: number;
}

export class CompetenceService {
  private static readonly LIST_NAME = 'EmployeeCompetencies';

  /**
   * Récupère la matrice des compétences pour une liste d'employés (Heatmap)
   */
  public static async getTeamSkillMatrix(employeeIds: number[]): Promise<ISkillMatrix[]> {
    if (employeeIds.length === 0) return [];

    try {
      // 1. Récupérer toutes les compétences des employés ciblés
      // Note: OData filter limitations mean we might need to batch or get all and filter
      const allComp = await PnPService.queryList<any>(this.LIST_NAME, {});
      const teamComp = allComp.filter(c => employeeIds.includes(c.EmployeId));

      // 2. Grouper par compétence
      const matrixMap: { [skill: string]: ISkillMatrix } = {};

      teamComp.forEach(c => {
        const skill = c.CompetenceNom || c.Title || 'Inconnu';
        if (!matrixMap[skill]) {
          matrixMap[skill] = {
            skillName: skill,
            category: c.Categorie || 'Non classé',
            employeeLevels: {},
            averageLevel: 0
          };
        }
        matrixMap[skill].employeeLevels[c.EmployeId] = c.CurrentLevel || c.Niveau || 0;
      });

      // 3. Calculer les moyennes
      Object.values(matrixMap).forEach(m => {
        const levels = Object.values(m.employeeLevels);
        m.averageLevel = levels.reduce((a, b) => a + b, 0) / (levels.length || 1);
      });

      return Object.values(matrixMap);
    } catch (error) {
      console.error('❌ Error getting skill matrix:', error);
      return [];
    }
  }

  /**
   * Met à jour ou crée le niveau d'une compétence pour un employé
   */
  public static async updateEmployeeSkillLevel(employeId: number, skillName: string, category: string, level: number): Promise<boolean> {
    try {
      // 1. Chercher si l'employé a déjà cette compétence
      const allItems = await PnPService.queryList<any>(this.LIST_NAME, {});
      const existing = allItems.filter(c => {
        const empId = c.EmployeIdId ?? c.EmployeId;
        const name = c.CompetenceNom || c.Title || '';
        return Number(empId) === employeId && (name.toLowerCase() === skillName.toLowerCase());
      });

      const payload = {
        EmployeId: employeId,
        CompetenceNom: skillName,
        Title: `${skillName} - ${employeId}`,
        Categorie: category || 'Technique',
        CurrentLevel: level,
        DateAcquisition: new Date().toISOString()
      };

      if (existing.length > 0) {
        // Update
        await PnPService.updateListItem(this.LIST_NAME, existing[0].Id, payload);
        console.log(`✅ [CompetenceService] Updated skill ${skillName} for employee ${employeId} to level ${level}`);
      } else {
        // Create
        await PnPService.createListItem(this.LIST_NAME, payload);
        console.log(`✅ [CompetenceService] Created new skill ${skillName} for employee ${employeId} at level ${level}`);
      }
      return true;
    } catch (error) {
      console.error('❌ [CompetenceService] Error updating skill level:', error);
      return false;
    }
  }

  /**
   * Récupère toutes les compétences disponibles dans le catalogue
   */
  public static async getAllAvailableSkills(): Promise<string[]> {
    try {
      const items = await PnPService.queryList<any>('Competences', { filter: 'IsActive eq true' });
      return items.map(i => i.Title);
    } catch (error) {
       console.error('❌ Error getting available skills:', error);
       return ['React', 'TypeScript', 'Node.js', 'Azure', 'Python', 'Management']; // Fallback
    }
  }
}
