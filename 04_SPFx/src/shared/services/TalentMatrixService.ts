// ═══════════════════════════════════════════════════════════════════════════════
// TalentMatrixService.ts - Gestion de la matrice talent/compétences
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface ITalentMatrix {
  Id?: number;
  Competence: string;
  NiveauRequisPoste: number;
  EmployesPresents?: string[];
  EmployesManquants?: string[];
  Gap?: number;
  RecommandationsFormation?: string;
}

export class TalentMatrixService {
  private static readonly LIST_NAME = 'TalentMatrixCompetences';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Talent matrix management');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  public static async getAllMatrixItems(): Promise<ITalentMatrix[]> {
    try {
      return await PnPService.getListItems('TalentMatrixCompetences');
    } catch (error: unknown) {
      console.error('Erreur getAllMatrixItems:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getMatrixById(id: number): Promise<ITalentMatrix | null> {
    try {
      return await PnPService.getListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur getMatrixById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getMatrixByCompetence(competenceId: string): Promise<ITalentMatrix | null> {
    try {
      const items = await PnPService.queryList(this.LIST_NAME, {filter: `Competence eq '${competenceId}'`});
      return items.length > 0 ? items[0] : null;
    } catch (error: unknown) {
      console.error('Erreur getMatrixByCompetence:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async createMatrixItem(matrix: ITalentMatrix): Promise<any> {
    try {
      return await PnPService.createListItem('TalentMatrixCompetences', matrix);
    } catch (error: unknown) {
      console.error('Erreur createMatrixItem:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updateMatrixItem(id: number, matrix: ITalentMatrix): Promise<any> {
    try {
      return await PnPService.updateListItem(this.LIST_NAME, id, matrix);
    } catch (error: unknown) {
      console.error('Erreur updateMatrixItem:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async calculateGap(matrixId: number, presentsCount: number, requiredsCount: number): Promise<void> {
    try {
      const matrix = await this.getMatrixById(matrixId);
      if (matrix) {
        matrix.Gap = requiredsCount - presentsCount;
        await this.updateMatrixItem(matrixId, matrix);
      }
    } catch (error: unknown) {
      console.error('Erreur calculateGap:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async addEmployePresent(matrixId: number, employeId: string): Promise<void> {
    try {
      const matrix = await this.getMatrixById(matrixId);
      if (matrix) {
        const presentList = matrix.EmployesPresents || [];
        if (!presentList.includes(employeId)) {
          presentList.push(employeId);
          matrix.EmployesPresents = presentList;
          await this.updateMatrixItem(matrixId, matrix);
        }
      }
    } catch (error: unknown) {
      console.error('Erreur addEmployePresent:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deleteMatrixItem(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deleteMatrixItem:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async getGapAnalysis(): Promise<any> {
    try {
      const items = await this.getAllMatrixItems();
      const totalGaps = items.reduce((sum: number, item: ITalentMatrix) => sum + (item.Gap || 0), 0);
      const criticalGaps = items.filter((item: ITalentMatrix) => (item.Gap || 0) > 3).length;
      
      return {
        totalCompetences: items.length,
        totalGaps: totalGaps,
        criticalGaps: criticalGaps,
        competencesWithGaps: items.filter((item: ITalentMatrix) => item.Gap && item.Gap > 0).length,
      };
    } catch (error: unknown) {
      console.error('Erreur getGapAnalysis:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }
}


