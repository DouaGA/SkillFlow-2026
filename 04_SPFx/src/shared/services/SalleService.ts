// ═══════════════════════════════════════════════════════════════════════════════
// SalleService.ts - Gestion des salles de formation
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface ISalle {
  Id?: number;
  Title: string;
  Lieu: string;
  Capacite: number;
  Equipements?: string[];
  Disponibilite?: string;
  ContactResponsable?: string;
  Actif?: boolean;
}

export class SalleService {
  private static readonly LIST_NAME = 'SallesFormation';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Training rooms management');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  public static async getAllSalles(): Promise<ISalle[]> {
    try {
      return await PnPService.getListItems('SallesFormation');
    } catch (error: unknown) {
      console.error('Erreur getAllSalles:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getSalleById(id: number): Promise<ISalle | null> {
    try {
      return await PnPService.getListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur getSalleById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getSallesByCapacity(minCapacity: number): Promise<ISalle[]> {
    try {
      const salles = await this.getAllSalles();
      return salles.filter((s: ISalle) => s.Capacite >= minCapacity && s.Actif);
    } catch (error: unknown) {
      console.error('Erreur getSallesByCapacity:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getSalleByLieu(lieu: string): Promise<ISalle | null> {
    try {
      const items = await PnPService.queryList(this.LIST_NAME, {filter: `Lieu eq '${lieu}'`});
      return items.length > 0 ? items[0] : null;
    } catch (error: unknown) {
      console.error('Erreur getSalleByLieu:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async createSalle(salle: ISalle): Promise<any> {
    try {
      salle.Actif = true;
      return await PnPService.createListItem('SallesFormation', salle);
    } catch (error: unknown) {
      console.error('Erreur createSalle:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updateSalle(id: number, salle: ISalle): Promise<any> {
    try {
      return await PnPService.updateListItem(this.LIST_NAME, id, salle);
    } catch (error: unknown) {
      console.error('Erreur updateSalle:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async archiveSalle(id: number): Promise<void> {
    try {
      const salle = await this.getSalleById(id);
      if (salle) {
        salle.Actif = false;
        await this.updateSalle(id, salle);
      }
    } catch (error: unknown) {
      console.error('Erreur archiveSalle:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deleteSalle(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deleteSalle:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async getSalleStats(): Promise<any> {
    try {
      const salles = await this.getAllSalles();
      return {
        totalSalles: salles.length,
        sallesActives: salles.filter((s: ISalle) => s.Actif).length,
        capaciteTotaleMoyenne: salles.length > 0 ? (salles.reduce((sum: number, s: ISalle) => sum + s.Capacite, 0) / salles.length).toFixed(0) : 0,
        capaciteTotale: salles.reduce((sum: number, s: ISalle) => sum + s.Capacite, 0),
      };
    } catch (error: unknown) {
      console.error('Erreur getSalleStats:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }
}


