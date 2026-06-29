// ═══════════════════════════════════════════════════════════════════════════════
// SuccessionService.ts - Gestion de la planification de succession
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface ISuccession {
  Id?: number;
  PosteKey: string;
  TitulaireCurrent: string;
  Successeurs?: string;
  FormationsNecessaires?: string;
  ReadinessScores?: string;
  DateTargetTransition?: string;
  GapAnalysis?: string;
}

export class SuccessionService {
  private static readonly LIST_NAME = 'SuccessionPlanning';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Gestion de la succession');
      
      const fieldsToAdd = [
        { name: 'PosteKey', type: 'text' },
        { name: 'TitulaireCurrent', type: 'lookup' },
        { name: 'Successeurs', type: 'text' },
        { name: 'FormationsNecessaires', type: 'text' },
        { name: 'ReadinessScores', type: 'text' },
        { name: 'DateTargetTransition', type: 'datetime' },
        { name: 'GapAnalysis', type: 'text' }
      ];

      for (const field of fieldsToAdd) {
        await PnPService.addFieldToList(this.LIST_NAME, field.name, field.type, false);
      }
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  public static async getAllSuccessions(): Promise<ISuccession[]> {
    try {
      return await PnPService.getListItems('SuccessionPlanning');
    } catch (error: unknown) {
      console.error('Erreur getAllSuccessions:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getSuccessionById(id: number): Promise<ISuccession | null> {
    try {
      return await PnPService.getListItem<ISuccession>(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur getSuccessionById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getSuccessionByPoste(posteKey: string): Promise<ISuccession | null> {
    try {
      const items = await PnPService.queryList<ISuccession>(this.LIST_NAME, {
        filter: `PosteKey eq '${posteKey}'`
      });
      return items.length > 0 ? items[0] : null;
    } catch (error: unknown) {
      console.error('Erreur getSuccessionByPoste:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async createSuccession(succession: ISuccession): Promise<any> {
    try {
      return await PnPService.createListItem(this.LIST_NAME, succession);
    } catch (error: unknown) {
      console.error('Erreur createSuccession:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updateSuccession(id: number, succession: ISuccession): Promise<any> {
    try {
      return await PnPService.updateListItem(this.LIST_NAME, id, succession);
    } catch (error: unknown) {
      console.error('Erreur updateSuccession:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async addSuccessor(successionId: number, successor: string, readinessScore: number): Promise<void> {
    try {
      const succession = await this.getSuccessionById(successionId);
      if (succession) {
        const successors = succession.Successeurs ? JSON.parse(succession.Successeurs) : [];
        const scores = succession.ReadinessScores ? JSON.parse(succession.ReadinessScores) : {};
        
        if (!successors.includes(successor)) {
          successors.push(successor);
          scores[successor] = readinessScore;
          
          succession.Successeurs = JSON.stringify(successors);
          succession.ReadinessScores = JSON.stringify(scores);
          await this.updateSuccession(successionId, succession);
        }
      }
    } catch (error: unknown) {
      console.error('Erreur addSuccessor:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deleteSuccession(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deleteSuccession:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async getSuccessionPipeline(): Promise<any> {
    try {
      const successions = await this.getAllSuccessions();
      const riskPostes = successions.filter((s: ISuccession) => {
        const scores = s.ReadinessScores ? JSON.parse(s.ReadinessScores) : {};
        return Object.values(scores).every((score: any) => score < 60);
      });
      
      return {
        totalPostesKey: successions.length,
        atRisk: riskPostes.length,
        readyForTransition: successions.length - riskPostes.length,
      };
    } catch (error: unknown) {
      console.error('Erreur getSuccessionPipeline:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }
}


