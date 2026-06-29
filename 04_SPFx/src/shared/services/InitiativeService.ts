import { PnPService } from './PnPService';

export interface IInitiative {
  Id?: number;
  Title: string;
  Description?: string;
  CompetenceCible: string;
  NiveauCible: number;
  ManagerId: number;
  Statut: 'Brouillon' | 'Active' | 'Terminee';
  ParticipantsIds: string; // Comma-separated IDs
  DateCreation?: string;
  DateFin?: string;
}

export class InitiativeService {
  private static readonly LIST_NAME = 'InitiativesFormation';

  public static async getAllByManager(managerId: number): Promise<IInitiative[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `ManagerId eq ${managerId}`,
        orderBy: 'DateCreation',
        ascending: false
      });
      return items.map(this.mapToDTO);
    } catch (error) {
      console.error('❌ Error getting initiatives:', error);
      return [];
    }
  }

  public static async createInitiative(data: IInitiative): Promise<IInitiative | null> {
    try {
      const payload: any = {
        Title: data.Title,
        Description: data.Description,
        CompetenceCible: data.CompetenceCible,
        NiveauCible: data.NiveauCible,
        ManagerId: data.ManagerId,
        Statut: data.Statut || 'Brouillon',
        ParticipantsIds: data.ParticipantsIds,
        DateCreation: new Date().toISOString()
      };
      const result = await PnPService.createListItem(this.LIST_NAME, payload);
      return this.mapToDTO(result);
    } catch (error) {
      console.error('❌ Error creating initiative:', error);
      return null;
    }
  }

  public static async updateStatut(id: number, statut: 'Brouillon' | 'Active' | 'Terminee'): Promise<boolean> {
    try {
      await PnPService.updateListItem(this.LIST_NAME, id, { Statut: statut });
      return true;
    } catch (error) {
      console.error('❌ Error updating initiative status:', error);
      return false;
    }
  }

  private static mapToDTO(item: any): IInitiative {
    return {
      Id: item.Id,
      Title: item.Title || '',
      Description: item.Description || '',
      CompetenceCible: item.CompetenceCible || '',
      NiveauCible: item.NiveauCible || 0,
      ManagerId: item.ManagerId || 0,
      Statut: item.Statut || 'Brouillon',
      ParticipantsIds: item.ParticipantsIds || '',
      DateCreation: item.DateCreation || item.Created,
      DateFin: item.DateFin
    };
  }
}
