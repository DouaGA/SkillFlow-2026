/**
 * FormateursService - CRUD pour la liste Formateurs (d6e62663-332d-4daf-8fb2-05ef160287b9)
 * Champs clés: Title, Email, Specialites, Role
 */

import { PnPService } from './PnPService';

export interface IFormateur {
  Id?: number;
  Title: string;
  Email: string;
  Specialites?: string;
  Role?: string;
  // Standard SP fields
  Created?: string;
  Modified?: string;
}

export class FormateursService {
  private static readonly LIST_NAME = 'Formateurs';

  /**
   * Initialise la liste Formateurs si nécessaire
   */
  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(
        this.LIST_NAME,
        'Répertoire des formateurs et experts pédagogiques'
      );

      // Champs spécifiques (si pas déjà créés)
      const fieldsToAdd = [
        { name: 'Email', type: 'text' },
        { name: 'Specialites', type: 'choice', options: ['Développement', 'Management', 'SharePoint', 'Azure', 'IA', 'Polyvalent'] },
        { name: 'Role', type: 'choice', options: ['Formateur interne', 'Consultant externe', 'Expert certifié', 'Lead formateur'] }
      ];

      for (const field of fieldsToAdd) {
        await PnPService.addFieldToList(this.LIST_NAME, field.name, field.type as any, false);
      }

      console.log('✅ Formateurs list initialized');
    } catch (error) {
      console.error('❌ Error initializing Formateurs list:', error);
    }
  }

  /**
   * Récupère tous les formateurs
   */
  public static async getAll(): Promise<IFormateur[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        orderBy: 'Title',
        ascending: true
      });

      return items.map((item: any) => ({
        Id: item.Id,
        Title: item.Title || '',
        Email: item.Email || '',
        Specialites: item.Specialites || '',
        Role: item.Role || ''
      }));
    } catch (error) {
      console.error('❌ Error getting formateurs:', error);
      return [];
    }
  }

  /**
   * Récupère un formateur par ID
   */
  public static async getById(id: number): Promise<IFormateur | null> {
    try {
      const item = await PnPService.getListItem<any>(this.LIST_NAME, id);
      if (!item) return null;

      return {
        Id: item.Id,
        Title: item.Title || '',
        Email: item.Email || '',
        Specialites: item.Specialites || '',
        Role: item.Role || ''
      };
    } catch (error) {
      console.error(`❌ Error getting formateur ${id}:`, error);
      return null;
    }
  }

  /**
   * Crée un nouveau formateur
   */
  public static async create(formateur: Omit<IFormateur, 'Id'>): Promise<IFormateur | null> {
    try {
      const itemData = {
        Title: formateur.Title,
        Email: formateur.Email,
        Specialites: formateur.Specialites,
        Role: formateur.Role
      };

      const result = await PnPService.createListItem<any>(this.LIST_NAME, itemData);
      if (!result) return null;

      return {
        Id: result.Id,
        Title: result.Title,
        Email: result.Email,
        Specialites: result.Specialites,
        Role: result.Role
      };
    } catch (error) {
      console.error('❌ Error creating formateur:', error);
      return null;
    }
  }

  /**
   * Met à jour un formateur
   */
  public static async update(id: number, formateur: Partial<IFormateur>): Promise<boolean> {
    try {
      const updateData: any = {};
      if (formateur.Title !== undefined) updateData.Title = formateur.Title;
      if (formateur.Email !== undefined) updateData.Email = formateur.Email;
      if (formateur.Specialites !== undefined) updateData.Specialites = formateur.Specialites;
      if (formateur.Role !== undefined) updateData.Role = formateur.Role;

      await PnPService.updateListItem(this.LIST_NAME, id, updateData);
      return true;
    } catch (error) {
      console.error(`❌ Error updating formateur ${id}:`, error);
      return false;
    }
  }

  /**
   * Supprime un formateur
   */
  public static async delete(id: number): Promise<boolean> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
      return true;
    } catch (error) {
      console.error(`❌ Error deleting formateur ${id}:`, error);
      return false;
    }
  }

  /**
   * Recherche de formateurs
   */
  public static async search(query: string): Promise<IFormateur[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `substringof('${query}', Title) or substringof('${query}', Email)`,
        orderBy: 'Title',
        ascending: true
      });

      return items.map((item: any) => ({
        Id: item.Id,
        Title: item.Title || '',
        Email: item.Email || '',
        Specialites: item.Specialites || '',
        Role: item.Role || ''
      }));
    } catch (error) {
      console.error('❌ Error searching formateurs:', error);
      return [];
    }
  }
}
