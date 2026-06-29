// ═══════════════════════════════════════════════════════════════════════════════
// Eval360Service.ts - Gestion des évaluations 360°
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface IEval360 {
  Id?: number;
  EmployeEvalue: string;
  EvaluateurManager?: string;
  EvaluateursPairs?: string[];
  EvaluateursSubordonnes?: string[];
  Periode: number;
  Scores?: string;
  Feedback?: string;
  DateSubmission?: string;
  Statut?: string;
}

export class Eval360Service {
  private static readonly LIST_NAME = 'EvaluationsCognition360';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, '360 degree evaluations');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }



  public static async getAllEvaluations(): Promise<IEval360[]> {
    try {
      return await PnPService.getListItems('EvaluationsCognition360');
    } catch (error: unknown) {
      console.error('Erreur getAllEvaluations:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getEvalById(id: number): Promise<IEval360 | null> {
    try {
      return await PnPService.getListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur getEvalById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getEvalsByEmploye(employeId: string): Promise<IEval360[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `EmployeEvalue eq '${employeId}'`});
    } catch (error: unknown) {
      console.error('Erreur getEvalsByEmploye:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getEvalsByPeriode(periode: number): Promise<IEval360[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `Periode eq ${periode}`});
    } catch (error: unknown) {
      console.error('Erreur getEvalsByPeriode:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async createEval(eval360: IEval360): Promise<any> {
    try {
      eval360.Statut = 'Brouillon';
      return await PnPService.createListItem('EvaluationsCognition360', eval360);
    } catch (error: unknown) {
      console.error('Erreur createEval:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updateEval(id: number, eval360: IEval360): Promise<any> {
    try {
      return await PnPService.updateListItem(this.LIST_NAME, id, eval360);
    } catch (error: unknown) {
      console.error('Erreur updateEval:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async submitEval(id: number): Promise<void> {
    try {
      const eval360 = await this.getEvalById(id);
      if (eval360) {
        eval360.Statut = 'Soumis';
        eval360.DateSubmission = new Date().toISOString();
        await this.updateEval(id, eval360);
      }
    } catch (error: unknown) {
      console.error('Erreur submitEval:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async consolidateEval(id: number, consolidatedScores: string): Promise<void> {
    try {
      const eval360 = await this.getEvalById(id);
      if (eval360) {
        eval360.Statut = 'Consolide';
        eval360.Scores = consolidatedScores;
        await this.updateEval(id, eval360);
      }
    } catch (error: unknown) {
      console.error('Erreur consolidateEval:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deleteEval(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deleteEval:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }
}


