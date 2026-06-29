// ═══════════════════════════════════════════════════════════════════════════════
// EquipeService.ts - Gestion des équipes
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface IEquipe {
  Id?: number;
  Title: string;
  DepartmentId?: number;
  ManagerId?: number;
  Members?: string;
  BudgetEquipe?: number;
  BudgetConsomme?: number;
  ObjectifsAnnuel?: string;
  Actif?: boolean;
}

export class EquipeService {
  private static readonly LIST_NAME = 'Equipes';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Team management');
      const fields = [
        { name: 'Members', type: 'multiline' },
        { name: 'BudgetEquipe', type: 'number' },
        { name: 'BudgetConsomme', type: 'number' },
        { name: 'ObjectifsAnnuel', type: 'multiline' },
        { name: 'Actif', type: 'boolean' }
      ];
      const existing = await PnPService.getListFields(this.LIST_NAME);
      for (const f of fields) {
        await PnPService.addFieldToList(this.LIST_NAME, f.name, f.type, false, undefined, existing);
      }
      // Add lookups
      await PnPService.addLookupFieldToList(this.LIST_NAME, 'DepartmentId', 'Departements');
      await PnPService.addLookupFieldToList(this.LIST_NAME, 'ManagerId', 'Employes');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  public static async getAllEquipes(): Promise<IEquipe[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        orderBy: 'Title'
      });
      return items.map(this.mapToDTO);
    } catch (error: unknown) {
      console.error('❌ Erreur getEquipes:', error);
      return [];
    }
  }

  private static mapToDTO(item: any): IEquipe {
    return {
      Id: item.Id,
      Title: item.Title || '',
      DepartmentId: (item.DepartmentIdId?.results?.[0]) || item.DepartmentIdId || item.DepartmentId || item.EquipeDeptId || item.DepartementId,
      ManagerId: (item.ManagerIdId?.results?.[0]) || item.ManagerIdId || item.ManagerId || item.EquipeManagerId,
      Members: item.Members || '',
      BudgetEquipe: item.BudgetEquipe || 0,
      BudgetConsomme: item.BudgetConsomme || 0,
      ObjectifsAnnuel: item.ObjectifsAnnuel || '',
      Actif: item.Actif !== false
    };
  }

  public static async getEquipeById(id: number): Promise<IEquipe | null> {
    try {
      const item = await PnPService.getListItem(this.LIST_NAME, id);
      return item ? this.mapToDTO(item) : null;
    } catch (error: unknown) {
      console.error('Erreur getEquipe:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getEquipesByDepartment(deptId: number): Promise<IEquipe[]> {
    try {
      // Pour compatibilité, on interroge les deux champs possibles
      const items = await PnPService.queryList(this.LIST_NAME, {filter: `EquipeDeptId eq ${deptId} or DepartmentIdId eq ${deptId}`});
      return items.map(this.mapToDTO);
    } catch (error: unknown) {
      console.error('Erreur getEquipesByDepartment:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getEquipesByManager(managerId: number, managerEmail?: string): Promise<IEquipe[]> {
    try {
      // Filtre multi-critères pour plus de robustesse
      let filter = `ManagerIdId eq ${managerId} or EquipeManagerId eq ${managerId} or ManagerId/Id eq ${managerId}`;
      if (managerEmail) {
        filter += ` or substringof('${managerEmail}', Members)`; // Fallback si le manager est listé dans les membres
      }
      
      const items = await PnPService.queryList(this.LIST_NAME, { filter });
      return items.map(this.mapToDTO);
    } catch (error: unknown) {
      console.error('Erreur getEquipesByManager:', error instanceof Error ? error.message : String(error));
      // Fallback: Récupérer tout et filtrer côté client si OData échoue
      const all = await this.getAllEquipes();
      return all.filter(e => e.ManagerId === managerId);
    }
  }

  public static async createEquipe(equipe: IEquipe): Promise<any> {
    try {
      const payload = this.sanitizeForSharePoint(equipe);
      return await PnPService.createListItem(this.LIST_NAME, payload);
    } catch (error: unknown) {
      console.error('Erreur createEquipe:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updateEquipe(id: number, equipe: IEquipe): Promise<any> {
    try {
      const payload = this.sanitizeForSharePoint(equipe);
      console.log(`[EquipeService] Updating item ${id} with sanitized payload:`, payload);
      return await PnPService.updateListItem(this.LIST_NAME, id, payload);
    } catch (error: unknown) {
      console.error('Erreur updateEquipe:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  /**
   * Nettoie l'objet avant envoi vers SharePoint pour éviter les erreurs de mapping (ex: 400 Bad Request)
   */
  private static sanitizeForSharePoint(equipe: IEquipe): any {
    const payload: any = {
      Title: equipe.Title
    };

    // Single-value lookup fields use plain numeric IDs with "Id" suffix
    if (equipe.DepartmentId !== undefined) payload.DepartmentIdId = equipe.DepartmentId;
    if (equipe.ManagerId !== undefined) payload.ManagerIdId = equipe.ManagerId;
    // Text field for comma-separated member emails
    if (equipe.Members !== undefined) payload.Members = equipe.Members;
    if (equipe.BudgetEquipe !== undefined) payload.BudgetEquipe = equipe.BudgetEquipe;
    if (equipe.BudgetConsomme !== undefined) payload.BudgetConsomme = equipe.BudgetConsomme;
    if (equipe.ObjectifsAnnuel !== undefined) payload.ObjectifsAnnuel = equipe.ObjectifsAnnuel;
    if (equipe.Actif !== undefined) payload.Actif = equipe.Actif;

    return payload;
  }

  public static async deleteEquipe(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deleteEquipe:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  /**
   * Ajoute un membre à une équipe
   */
  public static async addMemberToEquipe(equipeId: number, memberEmail: string): Promise<boolean> {
    try {
      const equipe = await this.getEquipeById(equipeId);
      if (!equipe) return false;

      let currentMembers = equipe.Members || '';
      const membersList = currentMembers.split(',').map(m => m.trim()).filter(m => m !== '');

      if (!membersList.includes(memberEmail)) {
        membersList.push(memberEmail);
        const newMembers = membersList.join(', ');
        await PnPService.updateListItem(this.LIST_NAME, equipeId, { Members: newMembers });
        console.log(`✅ [EquipeService] Member ${memberEmail} added to team ${equipeId}`);
        return true;
      }

      console.log(`ℹ️ [EquipeService] Member ${memberEmail} already in team ${equipeId}`);
      return true;
    } catch (error) {
      console.error('❌ Error adding member to equipe:', error);
      return false;
    }
  }
}


