// ═══════════════════════════════════════════════════════════════════════════════
// NonConformiteService.ts - Gestion des non-conformités
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface INonConformite {
  Id?: number;
  Formation: string;
  Description: string;
  Severity?: string;
  ActionsCorrectives?: string;
  DateDetection?: string;
  DateResolution?: string;
  ResponsableCorrection?: string;
  Statut?: string;
}

export class NonConformiteService {
  private static readonly LIST_NAME = 'NonConformites';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Non-conformity management');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  public static async getAllNonConformites(): Promise<INonConformite[]> {
    try {
      return await PnPService.getListItems(this.LIST_NAME);
    } catch (error: unknown) {
      console.error('Erreur getAllNonConformites:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getNonConformiteById(id: number): Promise<INonConformite | null> {
    try {
      return await PnPService.getListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur getNonConformiteById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getNonConformitesByFormation(formationId: string): Promise<INonConformite[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `Formation eq '${formationId}'`});
    } catch (error: unknown) {
      console.error('Erreur getNonConformitesByFormation:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getNonConformitesByStatut(statut: string): Promise<INonConformite[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `Statut eq '${statut}'`});
    } catch (error: unknown) {
      console.error('Erreur getNonConformitesByStatut:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async createNonConformite(nonConformite: INonConformite): Promise<any> {
    try {
      nonConformite.DateDetection = new Date().toISOString();
      nonConformite.Statut = 'New';
      return await PnPService.createListItem(this.LIST_NAME, nonConformite);
    } catch (error: unknown) {
      console.error('Erreur createNonConformite:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updateNonConformite(id: number, nonConformite: INonConformite): Promise<any> {
    try {
      return await PnPService.updateListItem(this.LIST_NAME, id, nonConformite);
    } catch (error: unknown) {
      console.error('Erreur updateNonConformite:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async resolveNonConformite(id: number, actionsCorrectives: string): Promise<void> {
    try {
      const nc = await this.getNonConformiteById(id);
      if (nc) {
        nc.Statut = 'InProgress';
        nc.ActionsCorrectives = actionsCorrectives;
        await this.updateNonConformite(id, nc);
      }
    } catch (error: unknown) {
      console.error('Erreur resolveNonConformite:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async closeNonConformite(id: number): Promise<void> {
    try {
      const nc = await this.getNonConformiteById(id);
      if (nc) {
        nc.Statut = 'Resolved';
        nc.DateResolution = new Date().toISOString();
        await this.updateNonConformite(id, nc);
      }
    } catch (error: unknown) {
      console.error('Erreur closeNonConformite:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deleteNonConformite(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deleteNonConformite:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async getNonConformiteStats(): Promise<any> {
    try {
      const items = await this.getAllNonConformites();
      const bySeverity = {
        Critique: items.filter((i: INonConformite) => i.Severity === 'Critique').length,
        Haute: items.filter((i: INonConformite) => i.Severity === 'Haute').length,
        Moyenne: items.filter((i: INonConformite) => i.Severity === 'Moyenne').length,
        Basse: items.filter((i: INonConformite) => i.Severity === 'Basse').length,
      };
      
      return {
        total: items.length,
        bySeverity,
        pending: items.filter((i: INonConformite) => i.Statut !== 'Resolved').length,
        resolved: items.filter((i: INonConformite) => i.Statut === 'Resolved').length,
      };
    } catch (error: unknown) {
      console.error('Erreur getNonConformiteStats:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }
}

