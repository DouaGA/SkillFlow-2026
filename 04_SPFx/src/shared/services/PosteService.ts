// ═══════════════════════════════════════════════════════════════════════════════
// PosteService.ts - Gestion des postes de travail
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface IPoste {
  Id?: number;
  Title: string;
  Description?: string;
  DepartmentId?: number;
  Niveau?: 'Junior' | 'Confirmé' | 'Senior' | 'Lead' | 'Expert' | 'Manager';
  SkillsRequis?: string;
  Salaire?: string;
  DateCreation?: string;
  statut?: 'Propose' | 'Valide' | 'Rejete' | 'Archive';
  Actif?: boolean;
}

export class PosteService {
  private static readonly LIST_NAME = 'PostesTravail';

  public static async initializeList(): Promise<void> {
    try {
      // Create the list if it doesn't exist
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Gestion des postes de travail et fiches de poste');

      // Add all required fields
      const fieldsToAdd = [
        { name: 'Description', type: 'multiline' },
        { name: 'DepartmentId', type: 'number' },
        { name: 'Niveau', type: 'choice', options: ['Junior', 'Confirmé', 'Senior', 'Lead', 'Expert', 'Manager'] },
        { name: 'SkillsRequis', type: 'multiline' },
        { name: 'Salaire', type: 'text' },
        { name: 'DateCreation', type: 'datetime' },
        { name: 'statut', type: 'choice', options: ['Propose', 'Valide', 'Rejete', 'Archive'] },
        { name: 'Actif', type: 'boolean' }
      ];

      for (const field of fieldsToAdd) {
        await PnPService.addFieldToList(
          this.LIST_NAME,
          field.name,
          field.type as any,
          false,
          (field as any).options
        );
      }

      console.log('✅ PostesTravail list initialized with all fields');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async getAllPostes(): Promise<IPoste[]> {
    try {
      const items = await PnPService.getListItems(this.LIST_NAME);
      return items.map(item => this.mapToDTO(item));
    } catch (error: unknown) {
      console.error('Erreur getAllPostes:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  private static mapToDTO(item: any): IPoste {
    return {
      Id: item.Id,
      Title: item.Title || '',
      Description: item.Description || '',
      DepartmentId: item.DepartmentId || 0,
      Niveau: item.Niveau as any,
      SkillsRequis: item.SkillsRequis || '',
      Salaire: item.Salaire || '',
      DateCreation: item.DateCreation || item.Created,
      statut: item.statut || 'Propose',
      Actif: item.Actif === true
    };
  }

  public static async getPosteById(id: number): Promise<IPoste | null> {
    try {
      const item = await PnPService.getListItem(this.LIST_NAME, id);
      return item ? this.mapToDTO(item) : null;
    } catch (error: unknown) {
      console.error('Erreur getPosteById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getPostesByDepartment(deptId: number): Promise<IPoste[]> {
    try {
      const items = await PnPService.queryList(this.LIST_NAME, {filter: `DepartmentId eq ${deptId}`});
      return items.map(item => this.mapToDTO(item));
    } catch (error: unknown) {
      console.error('Erreur getPostesByDepartment:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getPosteByTitle(titre: string): Promise<IPoste | null> {
    try {
      const items = await PnPService.queryList(this.LIST_NAME, {filter: `Title eq '${titre}'`});
      return items.length > 0 ? this.mapToDTO(items[0]) : null;
    } catch (error: unknown) {
      console.error('Erreur getPosteByTitle:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async createPoste(poste: IPoste): Promise<any> {
    try {
      poste.DateCreation = new Date().toISOString();
      const result = await PnPService.createListItem('PostesTravail', poste);
      // result contains the created item data including Id
      if (result && result.Id) {
        console.log(`✅ Poste created with ID: ${result.Id}`);
        return result;
      } else {
        console.warn('⚠️ Poste created but returned object:', result);
        return result;
      }
    } catch (error: unknown) {
      console.error('Erreur createPoste:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updatePoste(id: number, poste: IPoste): Promise<any> {
    try {
      return await PnPService.updateListItem(this.LIST_NAME, id, poste);
    } catch (error: unknown) {
      console.error('Erreur updatePoste:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deletePoste(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deletePoste:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }
}


