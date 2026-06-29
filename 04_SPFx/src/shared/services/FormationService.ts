/**
 * FormationService - Gère les formations (CRUD)
 * Listes SharePoint: CatalogueFormations
 */

import { PnPService } from './PnPService';

export type StatutFormation = 'en attente' | 'accept' | 'rejet' | 'Proposee' | 'Validee_RH' | 'Validee_Admin' | 'Rejetee';

export interface IFormation {
  Id?: number;
  Title: string;
  Code: string;
  Description: string;
  Domaine: string;
  DureeJours: number;
  Niveau: string;
  Prix: number;
  PlacesDisponibles: number;
  Actif: boolean;
  Prerequis?: string;
  Objectifs?: string;
  Programme?: string;
  Statut?: StatutFormation;
  MotifRejet?: string;
}

export class FormationService {
  private static readonly LIST_NAME = 'CatalogueFormations';

  /**
   * Initialise la liste des formations si elle n'existe pas
   */
  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(
        this.LIST_NAME,
        'Catalogue des formations proposées'
      );

      // Ajouter les colonnes
      const fieldsToAdd = [
        { name: 'Code', type: 'text' },
        { name: 'Domaine', type: 'choice' },
        { name: 'Description', type: 'text' },
        { name: 'DureeJours', type: 'number' },
        { name: 'Niveau', type: 'choice' },
        { name: 'Prix', type: 'number' },
        { name: 'PlacesDisponibles', type: 'number' },
        { name: 'Actif', type: 'boolean' },
        { name: 'Prerequis', type: 'text' },
        { name: 'Objectifs', type: 'text' },
        { name: 'Programme', type: 'text' },
        { name: 'statut', type: 'choice', options: ['collect', 'accept', 'valid', 'refuse'] },
        { name: 'MotifRejet', type: 'multiline' }
      ];

      for (const field of fieldsToAdd) {
        await PnPService.addFieldToList(
          this.LIST_NAME,
          field.name,
          field.type,
          false
        );
      }
    } catch (error) {
      console.error('❌ Error initializing Formations list:', error);
      throw error;
    }
  }

  /**
   * Récupère toutes les formations
   */
  public static async getAll(filterActive: boolean = true): Promise<IFormation[]> {
    try {
      // On récupère tout sans filtre OData restrictif pour éviter les problèmes 
      // de colonnes Boolean nullables sur SharePoint (Actif eq true peut échouer si null)
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        orderBy: 'Title'
      });
      
      const allFormations = items.map(item => this.mapToIFormation(item));
      
      if (filterActive) {
        // Filtrage résilient côté client (on garde tout sauf si explicitement faux)
        return allFormations.filter(f => f.Actif !== false);
      }
      
      return allFormations;
    } catch (error) {
      console.error('❌ Error getting all formations:', error);
      return [];
    }
  }

  private static mapToIFormation(item: any): IFormation {
    return {
      Id: item.Id,
      Title: item.Title || '',
      Code: item.Code || '',
      Description: item.Description || '',
      Domaine: item.Domaine || '',
      DureeJours: item.DureeJours || 0,
      Niveau: item.Niveau || '',
      Prix: item.Prix || 0,
      PlacesDisponibles: item.PlacesDisponibles || 0,
      Actif: item.Actif !== false,
      Prerequis: item.Prerequis || '',
      Objectifs: item.Objectifs || '',
      Programme: item.Programme || '',
      // Read both internal field names from SharePoint (statut lowercase = internal name, Statut0 = display name internal)
      // If none defined, return null - do NOT default to 'accept' as that would pollute old records
      Statut: item.statut || item.Statut0 || item.Statut || null,
      MotifRejet: item.MotifRejet || ''
    };
  }

  /**
   * Récupère une formation par ID
   */
  public static async getById(formationId: number): Promise<IFormation | null> {
    if (!formationId || formationId <= 0) return null;
    try {
      const item = await PnPService.getListItem<any>(this.LIST_NAME, formationId);
      return item ? this.mapToIFormation(item) : null;
    } catch (error) {
      console.error(`❌ Error getting formation ${formationId}:`, error);
      return null;
    }
  }

  /**
   * Récupère les formations par domaine
   */
  public static async getByDomaine(domaine: string): Promise<IFormation[]> {
    try {
      const all = await this.getAll(true);
      return all.filter(f => f.Domaine === domaine);
    } catch (error) {
      console.error(`❌ Error getting formations by domaine:`, error);
      return [];
    }
  }

  /**
   * Récupère les formations par niveau
   */
  public static async getByNiveau(niveau: string): Promise<IFormation[]> {
    try {
      const all = await this.getAll(true);
      return all.filter(f => f.Niveau === niveau);
    } catch (error) {
      console.error(`❌ Error getting formations by niveau:`, error);
      return [];
    }
  }

  /**
   * Crée une nouvelle formation
   */
  public static async create(formation: IFormation): Promise<IFormation | null> {
    try {
      const itemData = {
        Title: formation.Title,
        Code: formation.Code,
        Description: formation.Description,
        Domaine: formation.Domaine,
        DureeJours: formation.DureeJours,
        Niveau: formation.Niveau,
        Prix: formation.Prix,
        PlacesDisponibles: formation.PlacesDisponibles,
        Actif: formation.Actif !== undefined ? formation.Actif : true,
        Prerequis: formation.Prerequis,
        Objectifs: formation.Objectifs,
        Programme: formation.Programme
      };

      const result = await PnPService.createListItem<IFormation>(
        this.LIST_NAME,
        itemData
      );

      console.log(`✅ Formation "${formation.Title}" créée avec succès`);
      return result;
    } catch (error) {
      console.error('❌ Error creating formation:', error);
      throw error;
    }
  }

  /**
   * Met à jour une formation
   */
  public static async update(formationId: number, formation: Partial<IFormation>): Promise<boolean> {
    try {
      const itemData: any = {};

      // Mapper seulement les champs fournis
      if (formation.Title) itemData.Title = formation.Title;
      if (formation.Code) itemData.Code = formation.Code;
      if (formation.Description) itemData.Description = formation.Description;
      if (formation.Domaine) itemData.Domaine = formation.Domaine;
      if (formation.DureeJours) itemData.DureeJours = formation.DureeJours;
      if (formation.Niveau) itemData.Niveau = formation.Niveau;
      if (formation.Prix) itemData.Prix = formation.Prix;
      if (formation.PlacesDisponibles) itemData.PlacesDisponibles = formation.PlacesDisponibles;
      if (formation.Actif !== undefined) itemData.Actif = formation.Actif;
      if (formation.Prerequis) itemData.Prerequis = formation.Prerequis;
      if (formation.Objectifs) itemData.Objectifs = formation.Objectifs;
      if (formation.Programme) itemData.Programme = formation.Programme;
      if (formation.Statut) {
        itemData.statut = formation.Statut; // InternalName: statut
        itemData.Statut0 = formation.Statut; // InternalName: Statut0 (PascalCase Title "Statut")
      }

      await PnPService.updateListItem(this.LIST_NAME, formationId, itemData);
      return true;
    } catch (error) {
      console.error(`❌ Error updating formation ${formationId}:`, error);
      throw error;
    }
  }

  /**
   * Supprime une formation
   */
  public static async delete(formationId: number): Promise<boolean> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, formationId);
      return true;
    } catch (error) {
      console.error(`❌ Error deleting formation ${formationId}:`, error);
      throw error;
    }
  }

  /**
   * Désactive une formation (soft delete)
   */
  public static async deactivate(formationId: number): Promise<boolean> {
    try {
      await PnPService.updateListItem(this.LIST_NAME, formationId, { Actif: false });
      console.log(`✅ Formation ${formationId} désactivée`);
      return true;
    } catch (error) {
      console.error(`❌ Error deactivating formation:`, error);
      throw error;
    }
  }

  /**
   * Récupère les statistiques des formations
   */
  public static async getStats(): Promise<{
    totalFormations: number;
    domainesCount: Record<string, number>;
    niveauxCount: Record<string, number>;
    budgetTotal: number;
  }> {
    try {
      const formations = await this.getAll(false);
      
      const stats: {
        totalFormations: number;
        domainesCount: Record<string, number>;
        niveauxCount: Record<string, number>;
        budgetTotal: number;
      } = {
        totalFormations: formations.length,
        domainesCount: {} as Record<string, number>,
        niveauxCount: {} as Record<string, number>,
        budgetTotal: 0
      };

      formations.forEach((f: any) => {
        // Compter par domaine
        if (f.Domaine) {
          stats.domainesCount[f.Domaine] = (stats.domainesCount[f.Domaine] || 0) + 1;
        }
        // Compter par niveau
        if (f.Niveau) {
          stats.niveauxCount[f.Niveau] = (stats.niveauxCount[f.Niveau] || 0) + 1;
        }
        // Calculer le budget total
        stats.budgetTotal += f.Prix || 0;
      });

      return stats;
    } catch (error) {
      console.error('❌ Error getting formations stats:', error);
      return {
        totalFormations: 0,
        domainesCount: {},
        niveauxCount: {},
        budgetTotal: 0
      };
    }
  }

  /**
   * Approuve une proposition au niveau RH
   */
  public static async approvePropositionRH(id: number): Promise<void> {
    await PnPService.updateListItem(this.LIST_NAME, id, { 
      statut: 'accept', 
      Statut0: 'accept',
      Actif: true
    });
  }

  /**
   * Retire/Supprime une proposition (Annulation par le Manager)
   */
  public static async deleteProposal(id: number): Promise<void> {
    await PnPService.updateListItem(this.LIST_NAME, id, { 
      statut: 'supprime', 
      Statut0: 'supprime',
      Actif: false 
    });
  }

  /**
   * Approuve une proposition au niveau Admin (Validation Finale)
   */
  public static async approvePropositionAdmin(id: number): Promise<void> {
    await PnPService.updateListItem(this.LIST_NAME, id, { 
      statut: 'accept', 
      Statut0: 'accept',
      Actif: true 
    });
  }

  /**
   * Rejette une proposition avec un motif de refus obligatoire
   */
  public static async rejectProposition(id: number, motifRejet: string): Promise<void> {
    await PnPService.updateListItem(this.LIST_NAME, id, { 
      statut: 'refuse', 
      Statut0: 'refuse',
      Actif: false,
      MotifRejet: motifRejet
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════════
  // STATUT FILTERING METHODS - Pour le système d'approbation des demandes d'équipe
  // ═══════════════════════════════════════════════════════════════════════════════

  /**
   * Récupère les formations par statut
   */
  public static async getFormationsByStatut(statut: StatutFormation): Promise<IFormation[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `statut eq '${statut}'`,
        orderBy: 'Title'
      });
      return items.map(item => this.mapToIFormation(item));
    } catch (error) {
      console.error(`❌ Error getting formations by statut ${statut}:`, error);
      return [];
    }
  }

  /**
   * Récupère les formations en attente d'approbation admin
   */
  public static async getPendingFormations(): Promise<IFormation[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: "statut eq 'collect'",
        orderBy: 'Title'
      });
      return items.map(item => this.mapToIFormation(item));
    } catch (error) {
      console.error('❌ Error getting pending formations:', error);
      return [];
    }
  }

  /**
   * Récupère les formations acceptées (visibles aux employés et RH)
   */
  public static async getAcceptedFormations(): Promise<IFormation[]> {
    try {
      const all = await this.getAll(false);
      // A formation is in the official catalogue if Actif is true.
      // This correctly includes old formations (no status set) AND new ones explicitly approved.
      // It excludes: refuse, supprime, or anything with Actif=false
      return all.filter(f => 
        f.Actif === true && 
        (f.Statut as any) !== 'refuse' && 
        (f.Statut as any) !== 'supprime' &&
        (f.Statut as any) !== 'collect'
      );
    } catch (error) {
      console.error('❌ Error getting accepted formations:', error);
      return [];
    }
  }

  /**
   * Récupère les propositions managers (soumises via le formulaire Manager)
   * Ce sont explicit ement les éléments avec statut 'collect', 'valid', ou 'refuse'
   */
  public static async getManagerProposals(): Promise<IFormation[]> {
    try {
      const all = await this.getAll(false);
      return all.filter(f => 
        (f.Statut as any) === 'collect' || 
        (f.Statut as any) === 'valid' || 
        (f.Statut as any) === 'refuse'
      );
    } catch (error) {
      console.error('❌ Error getting manager proposals:', error);
      return [];
    }
  }

  /**
   * Récupère les formations rejetées (archivées)
   */
  public static async getRejectedFormations(): Promise<IFormation[]> {
    try {
      const all = await this.getAll(false);
      return all.filter(f => (f.Statut as any) === 'rejet' || (f.Statut as any) === 'refuse');
    } catch (error) {
      console.error('❌ Error getting rejected formations:', error);
      return [];
    }
  }

  /**
   * Admin accepte une formation demandée par un manager
   */
  public static async acceptFormation(id: number): Promise<void> {
    try {
      await PnPService.updateListItem(this.LIST_NAME, id, {
        statut: 'accept',
        Statut0: 'accept',
        Actif: true
      });
      console.log(`✅ Formation ${id} acceptée`);
    } catch (error) {
      console.error(`❌ Error accepting formation:`, error);
      throw error;
    }
  }

  /**
   * Admin rejette une formation demandée par un manager
   */
  public static async rejectFormation(id: number): Promise<void> {
    try {
      await PnPService.updateListItem(this.LIST_NAME, id, {
        statut: 'refuse',
        Statut0: 'refuse',
        Actif: false
      });
      console.log(`✅ Formation ${id} rejetée`);
    } catch (error) {
      console.error(`❌ Error rejecting formation:`, error);
      throw error;
    }
  }

  /**
   * Crée une nouvelle formation avec statut "Pending"
   * (Proposée par un manager via BesoinsFormationEquipe)
   */
  public static async createPendingFormation(formation: IFormation): Promise<IFormation | null> {
    try {
      const itemData = {
        Title: formation.Title,
        Code: formation.Code || '',
        Description: formation.Description,
        Domaine: formation.Domaine,
        DureeJours: formation.DureeJours,
        Niveau: formation.Niveau || 'Intermédiaire',
        Prix: formation.Prix,
        PlacesDisponibles: formation.PlacesDisponibles || 0,
        Actif: false,
        Prerequis: formation.Prerequis,
        Objectifs: formation.Objectifs,
        Programme: formation.Programme,
        statut: 'collect',  // En attente d'approbation admin (collect in schema)
        Statut0: 'collect'
      };

      const result = await PnPService.createListItem<IFormation>(
        this.LIST_NAME,
        itemData
      );

      console.log(`✅ Formation "${formation.Title}" créée en attente d'approbation`);
      return result;
    } catch (error) {
      console.error('❌ Error creating pending formation:', error);
      throw error;
    }
  }
}

