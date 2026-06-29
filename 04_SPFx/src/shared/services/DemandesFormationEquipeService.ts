/**
 * DemandesFormationEquipeService.ts - Gestion des demandes de formation pour les équipes
 * List SharePoint: "DemandesFormationEquipe"
 * 
 * Permet aux managers de demander des formations pour construire leur équipe
 * Exemples: "1 formateur Python + 1 formateur React pour le projet X"
 * 
 * Les admins peuvent accepter ou rejeter ces demandes
 */

import { PnPService } from './PnPService';
import { formatDateForSharePoint } from './SessionService';

// ═══════════════════════════════════════════════════════════════════════════════
// ENUMS & TYPES
// ═══════════════════════════════════════════════════════════════════════════════

export type StatutDemande = 'en attente' | 'accept' | 'rejet';

// ═══════════════════════════════════════════════════════════════════════════════
// INTERFACES
// ═══════════════════════════════════════════════════════════════════════════════

/**
 * Interface pour une demande de formation d'équipe
 * Utilisée par les managers pour demander des formations de compétences
 */
export interface IDemandeFormationEquipe {
  Id?: number;
  Title: string;  // "Besoins Python + React - Projet X"
  ManagerId?: number;  // Person - Manager qui fait la demande
  Manager?: string;  // Email ou nom
  EquipeId?: number;  // Lookup vers Equipes
  EquipeName?: string;
  ProjetNom: string;  // "Projet Innovation 2026"
  CompetencesRequises: string;  // "Python (OOP), React (Hooks), API REST" - multi-line text
  FormationsRequises?: string;  // Description des formations (ex: "PY-ADV, REACT-INT")
  NombreFormateurs: number;  // Nombre de formateurs needed
  DetailsFormateurs?: string;  // "1x Python Advanced + 1x React Intermediate"
  DureeEstimee?: number;  // En jours
  BudgetEstime?: number;  // Montant estimé
  DateDemande: string;  // DateTime ISO
  Statut: StatutDemande;  // Pending, Accepted, Rejected
  DateTraitement?: string;  // DateTime ISO - when admin processed
  TraitePar?: string;  // Admin who processed
  RaisonRejet?: string;  // If Rejected
  Justification?: string;  // Manager's justification
  Priorite?: 'Basse' | 'Moyenne' | 'Haute' | 'Critique';
  Tags?: string;  // Tags for categorization
}

/**
 * Interface pour la réponse d'un admin sur une demande
 */
export interface IReponseAdmin {
  Id: number;
  Statut: 'Accepted' | 'Rejected';
  Raison?: string;
  DateTraitement: string;
}

// ═══════════════════════════════════════════════════════════════════════════════
// SERVICE CLASS
// ═══════════════════════════════════════════════════════════════════════════════

export class DemandesFormationEquipeService {
  private static readonly LIST_NAME = 'DemandesFormationEquipe';

  /**
   * Initialise la list SharePoint si elle n'existe pas
   */
  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(
        this.LIST_NAME,
        'Demandes de formation pour les équipes - Managers demandent les compétences nécessaires'
      );
      console.log('✅ DemandesFormationEquipe list initialized');
    } catch (error) {
      console.error('❌ Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  // ═══════════════════════════════════════════════════════════════════════════════
  // CREATE - Créer une nouvelle demande
  // ═══════════════════════════════════════════════════════════════════════════════

  /**
   * Crée une nouvelle demande de formation d'équipe
   */
  public static async createDemande(data: IDemandeFormationEquipe): Promise<number> {
    try {
      const payload = {
        Title: data.Title || `Besoins ${data.ProjetNom}`,
        ManagerId: data.ManagerId,
        EquipeId: data.EquipeId,
        ProjetNom: data.ProjetNom,
        CompetencesRequises: data.CompetencesRequises,
        FormationsRequises: data.FormationsRequises,
        NombreFormateurs: data.NombreFormateurs || 1,
        DetailsFormateurs: data.DetailsFormateurs,
        DureeEstimee: data.DureeEstimee,
        BudgetEstime: data.BudgetEstime,
        DateDemande: formatDateForSharePoint(new Date().toISOString()),
        Statut: 'en attente',
        Justification: data.Justification,
        Priorite: data.Priorite || 'Moyenne',
        Tags: data.Tags
      };

      const result = await PnPService.createListItem(this.LIST_NAME, payload);
      console.log('✅ Demande FormationEquipe créée:', result.Id);
      return result.Id;
    } catch (error) {
      console.error('❌ Erreur createDemande:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  // ═══════════════════════════════════════════════════════════════════════════════
  // READ - Récupérer les demandes
  // ═══════════════════════════════════════════════════════════════════════════════

  /**
   * Récupère toutes les demandes de formation d'équipe
   */
  public static async getAllDemandes(): Promise<IDemandeFormationEquipe[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        orderBy: 'DateDemande',
        ascending: false
      });
      return items.map(item => this.mapToDTO(item));
    } catch (error) {
      console.error('❌ Erreur getAllDemandes:', error);
      return [];
    }
  }

  /**
   * Récupère une demande par son ID
   */
  public static async getDemandById(id: number): Promise<IDemandeFormationEquipe | null> {
    try {
      const item = await PnPService.getListItem(this.LIST_NAME, id);
      return item ? this.mapToDTO(item) : null;
    } catch (error) {
      console.error('❌ Erreur getDemandById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  /**
   * Récupère les demandes d'un manager spécifique
   */
  public static async getDemandsByManager(managerId: number): Promise<IDemandeFormationEquipe[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `ManagerId eq ${managerId}`,
        orderBy: 'DateDemande',
        ascending: false
      });
      return items.map(item => this.mapToDTO(item));
    } catch (error) {
      console.error('❌ Erreur getDemandsByManager:', error);
      return [];
    }
  }

  /**
   * Récupère les demandes d'une équipe
   */
  public static async getDemandsByEquipe(equipeId: number): Promise<IDemandeFormationEquipe[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `EquipeId eq ${equipeId}`,
        orderBy: 'DateDemande',
        ascending: false
      });
      return items.map(item => this.mapToDTO(item));
    } catch (error) {
      console.error('❌ Erreur getDemandsByEquipe:', error);
      return [];
    }
  }

  /**
   * Récupère les demandes par statut
   */
  public static async getDemandsByStatut(statut: StatutDemande): Promise<IDemandeFormationEquipe[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `Statut eq '${statut}'`,
        orderBy: 'DateDemande',
        ascending: false
      });
      return items.map(item => this.mapToDTO(item));
    } catch (error) {
      console.error('❌ Erreur getDemandsByStatut:', error);
      return [];
    }
  }

  /**
   * Récupère les demandes pending (en attente) */
  public static async getPendingDemandes(): Promise<IDemandeFormationEquipe[]> {
    return this.getDemandsByStatut('en attente');
  }

  /** * Récupère les demandes acceptées */
  public static async getAcceptedDemandes(): Promise<IDemandeFormationEquipe[]> {
    return this.getDemandsByStatut('accept');
  }

  /**
   * Récupère les demandes rejetées
   */
  public static async getRejectedDemandes(): Promise<IDemandeFormationEquipe[]> {
    return this.getDemandsByStatut('rejet');
  }

  // ═══════════════════════════════════════════════════════════════════════════════
  // UPDATE - Mettre à jour une demande
  // ═══════════════════════════════════════════════════════════════════════════════

  /**
   * Met à jour une demande de formation d'équipe
   */
  public static async updateDemande(id: number, data: Partial<IDemandeFormationEquipe>): Promise<void> {
    try {
      const payload: any = {};
      
      if (data.Title) payload.Title = data.Title;
      if (data.EquipeId) payload.EquipeId = data.EquipeId;
      if (data.ProjetNom) payload.ProjetNom = data.ProjetNom;
      if (data.CompetencesRequises) payload.CompetencesRequises = data.CompetencesRequises;
      if (data.FormationsRequises) payload.FormationsRequises = data.FormationsRequises;
      if (data.NombreFormateurs !== undefined) payload.NombreFormateurs = data.NombreFormateurs;
      if (data.DetailsFormateurs) payload.DetailsFormateurs = data.DetailsFormateurs;
      if (data.DureeEstimee !== undefined) payload.DureeEstimee = data.DureeEstimee;
      if (data.BudgetEstime !== undefined) payload.BudgetEstime = data.BudgetEstime;
      if (data.Justification) payload.Justification = data.Justification;
      if (data.Priorite) payload.Priorite = data.Priorite;
      if (data.Tags) payload.Tags = data.Tags;

      await PnPService.updateListItem(this.LIST_NAME, id, payload);
      console.log('✅ Demande mise à jour:', id);
    } catch (error) {
      console.error('❌ Erreur updateDemande:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  /**
   * Admin accepte une demande de formation d'équipe
   */
  public static async acceptDemande(id: number, adminId?: number, notes?: string): Promise<void> {
    try {
      const now = formatDateForSharePoint(new Date().toISOString());
      await PnPService.updateListItem(this.LIST_NAME, id, {
        Statut: 'accept',
        DateTraitement: now,
        TraitePar: adminId ? `${adminId}` : undefined
      });
      console.log('✅ Demande acceptée:', id);
    } catch (error) {
      console.error('❌ Erreur acceptDemande:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  /**
   * Admin rejette une demande de formation d'équipe
   */
  public static async rejectDemande(id: number, raison: string, adminId?: number): Promise<void> {
    try {
      const now = formatDateForSharePoint(new Date().toISOString());
      await PnPService.updateListItem(this.LIST_NAME, id, {
        Statut: 'rejet',
        DateTraitement: now,
        RaisonRejet: raison,
        TraitePar: adminId ? `${adminId}` : undefined
      });
      console.log('✅ Demande rejetée:', id);
    } catch (error) {
      console.error('❌ Erreur rejectDemande:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  // ═══════════════════════════════════════════════════════════════════════════════
  // DELETE - Supprimer une demande
  // ═══════════════════════════════════════════════════════════════════════════════

  /**
   * Supprime une demande (généralement si encore Pending)
   */
  public static async deleteDemande(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
      console.log('✅ Demande supprimée:', id);
    } catch (error) {
      console.error('❌ Erreur deleteDemande:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  // ═══════════════════════════════════════════════════════════════════════════════
  // UTILITIES
  // ═══════════════════════════════════════════════════════════════════════════════

  /**
   * Mappe un item SharePoint au DTO
   */
  private static mapToDTO(item: any): IDemandeFormationEquipe {
    return {
      Id: item.Id,
      Title: item.Title || `Besoins ${item.ProjetNom}`,
      ManagerId: item.ManagerId,
      EquipeId: item.EquipeId,
      EquipeName: item.EquipeName,
      ProjetNom: item.ProjetNom || '',
      CompetencesRequises: item.CompetencesRequises || '',
      FormationsRequises: item.FormationsRequises,
      NombreFormateurs: item.NombreFormateurs || 1,
      DetailsFormateurs: item.DetailsFormateurs,
      DureeEstimee: item.DureeEstimee,
      BudgetEstime: item.BudgetEstime,
      DateDemande: item.DateDemande || formatDateForSharePoint(new Date().toISOString()),
      Statut: (item.Statut || 'en attente') as StatutDemande,
      DateTraitement: item.DateTraitement,
      TraitePar: item.TraitePar,
      RaisonRejet: item.RaisonRejet,
      Justification: item.Justification,
      Priorite: item.Priorite,
      Tags: item.Tags
    };
  }

  /**
   * Obtient le statut en français
   */
  public static getStatutLabel(statut: StatutDemande): string {
    switch (statut) {
      case 'en attente': return 'En attente';
      case 'accept': return 'Acceptée';
      case 'rejet': return 'Rejetée';
      default: return statut;
    }
  }

  /**
   * Obtient la couleur du statut
   */

  public static getStatutColor(statut: StatutDemande): string {
    switch (statut) {
      case 'en attente': return '#FFA500';   // Orange
      case 'accept': return '#4CAF50';      // Green
      case 'rejet': return '#F44336';       // Red
      default: return '#666666';            // Gray
    }
  }

  // ═══════════════════════════════════════════════════════════════════════════════
  // SHORTCUTS - Aliases pour simplifier l'utilisation
  // ═══════════════════════════════════════════════════════════════════════════════

  /**
   * Shortcut: create (même que createDemande)
   */

  public static async create(data: IDemandeFormationEquipe): Promise<number> {
    return this.createDemande(data);
  }

  /**
   * Shortcut: update (même que updateDemande)
   */
  
  public static async update(id: number, data: Partial<IDemandeFormationEquipe>): Promise<void> {
    return this.updateDemande(id, data);
  }

  /**
   * Shortcut: delete (même que deleteDemande)
   */
  public static async delete(id: number): Promise<void> {
    return this.deleteDemande(id);
  }

  /**
   * Shortcut: getByManager (même que getDemandsByManager)
   */
  public static async getByManager(managerId: number): Promise<IDemandeFormationEquipe[]> {
    return this.getDemandsByManager(managerId);
  }
}
