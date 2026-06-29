// ═══════════════════════════════════════════════════════════════════════════════
// FactureService.ts - Gestion des factures fournisseurs
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface IFacture {
  Id?: number;
  Title: string;
  Sessions?: string;
  DateFacturation?: string;
  DatePaiement?: string;
  Statut?: string;
  Justificatif?: string;
}

export class FactureService {
  private static readonly LIST_NAME = 'FacturesFournisseurs';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Supplier invoices management');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }



  public static async getAllFactures(): Promise<IFacture[]> {
    try {
      return await PnPService.getListItems('FacturesFournisseurs');
    } catch (error: unknown) {
      console.error('Erreur getAllFactures:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getFactureById(id: number): Promise<IFacture | null> {
    try {
      return await PnPService.getListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur getFactureById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getFacturesByStatut(statut: string): Promise<IFacture[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `Statut eq '${statut}'`});
    } catch (error: unknown) {
      console.error('Erreur getFacturesByStatut:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getFacturesByFournisseur(fournisseur: string): Promise<IFacture[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `Fournisseur eq '${fournisseur}'`});
    } catch (error: unknown) {
      console.error('Erreur getFacturesByFournisseur:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async createFacture(facture: IFacture): Promise<any> {
    try {
      facture.DateFacturation = facture.DateFacturation || new Date().toISOString();
      facture.Statut = facture.Statut || 'Submitted';
      return await PnPService.createListItem('FacturesFournisseurs', facture);
    } catch (error: unknown) {
      console.error('Erreur createFacture:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updateFacture(id: number, facture: IFacture): Promise<any> {
    try {
      return await PnPService.updateListItem(this.LIST_NAME, id, facture);
    } catch (error: unknown) {
      console.error('Erreur updateFacture:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async validateFacture(id: number): Promise<void> {
    try {
      const facture = await this.getFactureById(id);
      if (facture) {
        facture.Statut = 'Validee';
        await this.updateFacture(id, facture);
      }
    } catch (error: unknown) {
      console.error('Erreur validateFacture:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async payFacture(id: number): Promise<void> {
    try {
      const facture = await this.getFactureById(id);
      if (facture) {
        facture.Statut = 'Payee';
        facture.DatePaiement = new Date().toISOString();
        await this.updateFacture(id, facture);
      }
    } catch (error: unknown) {
      console.error('Erreur payFacture:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deleteFacture(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deleteFacture:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async getFactureStats(): Promise<any> {
    try {
      const factures = await this.getAllFactures();
      const facturePending = factures.filter((f: IFacture) => f.Statut !== 'Payee').length;
      
      return {
        totalFactures: factures.length,
        facturePending,
        facturePayees: factures.filter((f: IFacture) => f.Statut === 'Payee').length,
        factureValidees: factures.filter((f: IFacture) => f.Statut === 'Validee').length,
      };
    } catch (error: unknown) {
      console.error('Erreur getFactureStats:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }
}


