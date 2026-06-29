// ═══════════════════════════════════════════════════════════════════════════════
// TarifService.ts - Gestion des tarifs formateurs
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';
import { formatDateForSharePoint } from './SessionService';

export interface ITarif {
  Id?: number;
  Formateur: string;
  TypeFormation: string;
  TarifJournee?: number;
  TarifHeure?: number;
  TarifEnLigne?: number;
  EffetifDu?: string;
  EffectifAu?: string;
  Actif?: boolean;
}

export class TarifService {
  private static readonly LIST_NAME = 'TarifsFormateurs';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Trainer pricing management');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  public static async getAllTarifs(): Promise<ITarif[]> {
    try {
      return await PnPService.getListItems('TarifsFormateurs');
    } catch (error: unknown) {
      console.error('Erreur getAllTarifs:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getTarifById(id: number): Promise<ITarif | null> {
    try {
      return await PnPService.getListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur getTarifById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getTarifsByFormateur(formateurId: string): Promise<ITarif[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `Formateur eq '${formateurId}'`});
    } catch (error: unknown) {
      console.error('Erreur getTarifsByFormateur:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getTarifForFormation(formateurId: string, typeFormation: string): Promise<ITarif | null> {
    try {
      const items = await PnPService.queryList(this.LIST_NAME, 
        {filter: `Formateur eq '${formateurId}' AND TypeFormation eq '${typeFormation}' AND Actif eq 'Oui'`});
      return items.length > 0 ? items[0] : null;
    } catch (error: unknown) {
      console.error('Erreur getTarifForFormation:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async createTarif(tarif: ITarif): Promise<any> {
    try {
      tarif.EffetifDu = tarif.EffetifDu || formatDateForSharePoint(new Date().toISOString()) || '';
      tarif.Actif = true;
      return await PnPService.createListItem('TarifsFormateurs', tarif);
    } catch (error: unknown) {
      console.error('Erreur createTarif:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updateTarif(id: number, tarif: ITarif): Promise<any> {
    try {
      return await PnPService.updateListItem(this.LIST_NAME, id, tarif);
    } catch (error: unknown) {
      console.error('Erreur updateTarif:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async archiveTarif(id: number): Promise<void> {
    try {
      const tarif = await this.getTarifById(id);
      if (tarif) {
        tarif.Actif = false;
        tarif.EffectifAu = formatDateForSharePoint(new Date().toISOString()) || '';
        await this.updateTarif(id, tarif);
      }
    } catch (error: unknown) {
      console.error('Erreur archiveTarif:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deleteTarif(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deleteTarif:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }
}


