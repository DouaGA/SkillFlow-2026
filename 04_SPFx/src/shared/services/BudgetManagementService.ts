/**
 * BudgetManagementService - Gère les budgets et allocations pour les formations
 * Listes SharePoint: 
 *   - ListeBudgedManagers (budget global par manager)
 *   - AllocationBudgetManagers (allocation détaillée par formation)
 *   - HistoriqueAllocations (archive)
 */

import { PnPService } from './PnPService';

export type Quartier = 'Q3' | 'Q4';
export type DecisionRisque = 'Aucun' | 'Faible' | 'Moyen' | 'Élevé';

// ═══════════════════════════════════════════════════════════════════════════════
// INTERFACES - ListeBudgeManagers
// ═══════════════════════════════════════════════════════════════════════════════

export interface IBudgeManager {
  Id?: number;
  Title: string;  // Nom du Manager
  ManagerId: number;  // Person lookup
  BudgetQ3: number;  // Currency
  BudgetQ4: number;  // Currency
  BudgetUtiliseQ3: number;  // Calculé
  BudgetUtiliseQ4: number;  // Calculé
  BudgetRestantQ3?: number;  // Formula: BudgetQ3 - BudgetUtiliseQ3
  BudgetRestantQ4?: number;  // Formula: BudgetQ4 - BudgetUtiliseQ4
  DateCreation: string;  // DateTime
}

// ═══════════════════════════════════════════════════════════════════════════════
// INTERFACES - AllocationBudgetManagers
// ═══════════════════════════════════════════════════════════════════════════════

export interface IAllocationBudget {
  Id?: number;
  Title: string;  // "Allocation - [Manager] - Q[3/4]"
  Manager: number;  // Person lookup
  Quartier: Quartier;
  DemandeFormationId?: number;  // Lookup vers DemandesFormation
  FormationNom: string;
  BudgetAlloue: number;  // Currency
  Justification: string;
  PredictionRisque: DecisionRisque;
  DecisionRH: 'Approuver' | 'Réduire' | 'Refuser';
  DateAllocation: string;  // DateTime
  ManagerEmail?: string;
}

// ═══════════════════════════════════════════════════════════════════════════════
// INTERFACES - HistoriqueAllocations
// ═══════════════════════════════════════════════════════════════════════════════

export interface IHistoriqueAllocation {
  Id?: number;
  Title: string;  // "Historique - [Manager] - [Quartier]"
  Manager: number;
  Quartier: Quartier;
  DemandesFormationId?: number;
  FormationNom: string;
  BudgetInitial: number;
  BudgetFinal: number;
  StatusFinal: 'Approuvé' | 'Refusé' | 'Partiellement Approuvé';
  DateArchivage: string;
}

// ═══════════════════════════════════════════════════════════════════════════════
// CLASS - BudgetManagementService
// ═══════════════════════════════════════════════════════════════════════════════

export class BudgetManagementService {
  private static readonly BUDGET_LIST = 'ListeBudgedManagers';
  private static readonly ALLOCATION_LIST = 'AllocationBudgetManagers';
  private static readonly HISTORIQUE_LIST = 'HistoriqueAllocations';

  // ──────────────────────────────────────────────────────────
  // INITIALISATION LISTES
  // ──────────────────────────────────────────────────────────

  /**
   * Initialise les listes de budget
   */
  public static async initializeLists(): Promise<void> {
    try {
      console.log('🔄 Initializing Budget Management Lists...');

      // Créer ListeBudgedManagers
      await this.createBudgeManagersList();

      // Créer AllocationBudgetManagers
      await this.createAllocationBudgetList();

      // Créer HistoriqueAllocations
      await this.createHistoriqueList();

      console.log('✅ Budget Management Lists initialized');
    } catch (error) {
      console.error('❌ Error initializing budget lists:', error);
      throw error;
    }
  }

  private static async createBudgeManagersList(): Promise<void> {
    try {
      const listName = this.BUDGET_LIST;

      // Vérifier si liste existe déjà
      const exists = await PnPService.listExists(listName);
      if (exists) {
        console.log(`✅ Liste ${listName} existe déjà`);
        return;
      }

      // Créer liste
      await PnPService.createListIfNotExists(
        listName,
        'Budgets globaux alloués aux managers par trimestre'
      );

      // Ajouter colonnes
      const fields = [
        { name: 'ManagerId', type: 'number', required: true },
        { name: 'BudgetQ3', type: 'currency', required: true },
        { name: 'BudgetQ4', type: 'currency', required: true },
        { name: 'BudgetUtiliseQ3', type: 'currency', default: 0 },
        { name: 'BudgetUtiliseQ4', type: 'currency', default: 0 },
        { name: 'BudgetRestantQ3', type: 'currency' },  // Formula
        { name: 'BudgetRestantQ4', type: 'currency' },  // Formula
        { name: 'DateCreation', type: 'datetime', default: 'NOW()' },
      ];

      for (const field of fields) {
        await PnPService.addFieldToList(listName, field.name, field.type as any, field.required ?? false);
      }

      console.log(`✅ Liste ${listName} créée avec succès`);
    } catch (error) {
      console.error(`❌ Error creating ${this.BUDGET_LIST}:`, error);
      throw error;
    }
  }

  private static async createAllocationBudgetList(): Promise<void> {
    try {
      const listName = this.ALLOCATION_LIST;

      // Vérifier existence
      const exists = await PnPService.listExists(listName);
      if (exists) {
        console.log(`✅ Liste ${listName} existe déjà`);
        return;
      }

      // Créer liste
      await PnPService.createListIfNotExists(
        listName,
        'Allocations détaillées de budget par formation et manager'
      );

      // Ajouter colonnes
      const fields = [
        { name: 'Manager', type: 'number', required: true },
        { name: 'Quartier', type: 'choice', choices: ['Q3', 'Q4'], required: true },
        { name: 'DemandeFormationId', type: 'number' },
        { name: 'FormationNom', type: 'text', required: true },
        { name: 'BudgetAlloue', type: 'currency', required: true },
        { name: 'Justification', type: 'text' },
        { name: 'PredictionRisque', type: 'choice', choices: ['Aucun', 'Faible', 'Moyen', 'Élevé'], default: 'Aucun' },
        { name: 'DecisionRH', type: 'choice', choices: ['Approuver', 'Réduire', 'Refuser'], required: true },
        { name: 'DateAllocation', type: 'datetime', default: 'NOW()' },
        { name: 'ManagerEmail', type: 'text' },
      ];

      for (const field of fields) {
        await PnPService.addFieldToList(listName, field.name, field.type as any, field.required ?? false);
      }

      console.log(`✅ Liste ${listName} créée avec succès`);
    } catch (error) {
      console.error(`❌ Error creating ${this.ALLOCATION_LIST}:`, error);
      throw error;
    }
  }

  private static async createHistoriqueList(): Promise<void> {
    try {
      const listName = this.HISTORIQUE_LIST;

      // Vérifier existence
      const exists = await PnPService.listExists(listName);
      if (exists) {
        console.log(`✅ Liste ${listName} existe déjà`);
        return;
      }

      // Créer liste
      await PnPService.createListIfNotExists(
        listName,
        'Archive des allocations de budget'
      );

      // Ajouter colonnes
      const fields = [
        { name: 'Manager', type: 'number', required: true },
        { name: 'Quartier', type: 'choice', choices: ['Q3', 'Q4'], required: true },
        { name: 'DemandesFormationId', type: 'number' },
        { name: 'FormationNom', type: 'text', required: true },
        { name: 'BudgetInitial', type: 'currency', required: true },
        { name: 'BudgetFinal', type: 'currency', required: true },
        { name: 'StatusFinal', type: 'choice', choices: ['Approuvé', 'Refusé', 'Partiellement Approuvé'], required: true },
        { name: 'DateArchivage', type: 'datetime', default: 'NOW()' },
      ];

      for (const field of fields) {
        await PnPService.addFieldToList(listName, field.name, field.type as any, field.required ?? false);
      }

      console.log(`✅ Liste ${listName} créée avec succès`);
    } catch (error) {
      console.error(`❌ Error creating ${this.HISTORIQUE_LIST}:`, error);
      throw error;
    }
  }

  // ──────────────────────────────────────────────────────────
  // GESTION DES BUDGETS MANAGERS
  // ──────────────────────────────────────────────────────────

  /**
   * Obtient ou crée le budget pour un manager
   */
  public static async getBudgeManager(managerId: number, managerName: string): Promise<IBudgeManager> {
    try {
      const items = await PnPService.queryList(this.BUDGET_LIST, {
        filter: `ManagerId eq ${managerId}`
      });

      if (items && items.length > 0) {
        return this.mapBudgeManager(items[0]);
      }

      // Créer nouveau budget
      return this.createBudgeManager(managerId, managerName);
    } catch (error) {
      console.error('❌ Error getting budget manager:', error);
      throw error;
    }
  }

  /**
   * Crée un nouveau budget manager
   */
  public static async createBudgeManager(
    managerId: number,
    managerName: string,
    budgetQ3: number = 0,
    budgetQ4: number = 0
  ): Promise<IBudgeManager> {
    try {
      const item = await PnPService.createListItem(this.BUDGET_LIST, {
        Title: `Budget - ${managerName}`,
        ManagerId: managerId,
        BudgetQ3: budgetQ3,
        BudgetQ4: budgetQ4,
        BudgetUtiliseQ3: 0,
        BudgetUtiliseQ4: 0,
        DateCreation: new Date().toISOString(),
      });

      return this.mapBudgeManager(item);
    } catch (error) {
      console.error('❌ Error creating budget manager:', error);
      throw error;
    }
  }

  /**
   * Répartit le budget par formation
   */
  public static async allocateBudget(
    allocation: IAllocationBudget
  ): Promise<IAllocationBudget> {
    try {
      // Vérifier que le budget dépasse pas le montant disponible
      const budgeManager = await this.getBudgeManagerById(allocation.Manager);
      const budgetRestant = allocation.Quartier === 'Q3'
        ? budgeManager.BudgetRestantQ3 ?? (budgeManager.BudgetQ3 - budgeManager.BudgetUtiliseQ3)
        : budgeManager.BudgetRestantQ4 ?? (budgeManager.BudgetQ4 - budgeManager.BudgetUtiliseQ4);

      if (allocation.BudgetAlloue > budgetRestant) {
        throw new Error(`Budget insuffisant. Restant: ${budgetRestant}, Demandé: ${allocation.BudgetAlloue}`);
      }

      // Créer allocation
      const item = await PnPService.createListItem(this.ALLOCATION_LIST, {
        Title: `Allocation - Manager ${allocation.Manager} - ${allocation.Quartier}`,
        Manager: allocation.Manager,
        Quartier: allocation.Quartier,
        DemandeFormationId: allocation.DemandeFormationId,
        FormationNom: allocation.FormationNom,
        BudgetAlloue: allocation.BudgetAlloue,
        Justification: allocation.Justification,
        PredictionRisque: allocation.PredictionRisque,
        DecisionRH: allocation.DecisionRH,
        DateAllocation: new Date().toISOString(),
        ManagerEmail: allocation.ManagerEmail,
      });

      return this.mapAllocationBudget(item);
    } catch (error) {
      console.error('❌ Error allocating budget:', error);
      throw error;
    }
  }

  /**
   * Récupère toutes les allocations d'un manager
   */
  public static async getAllocationsByManager(managerId: number, quartier?: Quartier): Promise<IAllocationBudget[]> {
    try {
      let filter = `Manager eq ${managerId}`;
      if (quartier) {
        filter += ` and Quartier eq '${quartier}'`;
      }

      const items = await PnPService.queryList(this.ALLOCATION_LIST, { filter });
      return items.map((item: any) => this.mapAllocationBudget(item));
    } catch (error) {
      console.error('❌ Error getting allocations by manager:', error);
      return [];
    }
  }

  /**
   * Archive une allocation dans l'historique
   */
  public static async archiveAllocation(
    allocation: IAllocationBudget,
    statusFinal: 'Approuvé' | 'Refusé' | 'Partiellement Approuvé'
  ): Promise<IHistoriqueAllocation> {
    try {
      const historique = await PnPService.createListItem(this.HISTORIQUE_LIST, {
        Title: `Historique - Manager ${allocation.Manager} - ${allocation.Quartier}`,
        Manager: allocation.Manager,
        Quartier: allocation.Quartier,
        DemandesFormationId: allocation.DemandeFormationId,
        FormationNom: allocation.FormationNom,
        BudgetInitial: allocation.BudgetAlloue,
        BudgetFinal: allocation.DecisionRH === 'Approuver' ? allocation.BudgetAlloue : 0,
        StatusFinal: statusFinal,
        DateArchivage: new Date().toISOString(),
      });

      return this.mapHistoriqueAllocation(historique);
    } catch (error) {
      console.error('❌ Error archiving allocation:', error);
      throw error;
    }
  }

  // ──────────────────────────────────────────────────────────
  // MAPPING
  // ──────────────────────────────────────────────────────────

  private static mapBudgeManager(item: any): IBudgeManager {
    return {
      Id: item.Id,
      Title: item.Title,
      ManagerId: item.ManagerId,
      BudgetQ3: item.BudgetQ3 ?? 0,
      BudgetQ4: item.BudgetQ4 ?? 0,
      BudgetUtiliseQ3: item.BudgetUtiliseQ3 ?? 0,
      BudgetUtiliseQ4: item.BudgetUtiliseQ4 ?? 0,
      BudgetRestantQ3: (item.BudgetQ3 ?? 0) - (item.BudgetUtiliseQ3 ?? 0),
      BudgetRestantQ4: (item.BudgetQ4 ?? 0) - (item.BudgetUtiliseQ4 ?? 0),
      DateCreation: item.DateCreation,
    };
  }

  private static mapAllocationBudget(item: any): IAllocationBudget {
    return {
      Id: item.Id,
      Title: item.Title,
      Manager: item.Manager,
      Quartier: item.Quartier,
      DemandeFormationId: item.DemandeFormationId,
      FormationNom: item.FormationNom,
      BudgetAlloue: item.BudgetAlloue ?? 0,
      Justification: item.Justification,
      PredictionRisque: item.PredictionRisque ?? 'Aucun',
      DecisionRH: item.DecisionRH,
      DateAllocation: item.DateAllocation,
      ManagerEmail: item.ManagerEmail,
    };
  }

  private static mapHistoriqueAllocation(item: any): IHistoriqueAllocation {
    return {
      Id: item.Id,
      Title: item.Title,
      Manager: item.Manager,
      Quartier: item.Quartier,
      DemandesFormationId: item.DemandesFormationId,
      FormationNom: item.FormationNom,
      BudgetInitial: item.BudgetInitial ?? 0,
      BudgetFinal: item.BudgetFinal ?? 0,
      StatusFinal: item.StatusFinal,
      DateArchivage: item.DateArchivage,
    };
  }

  /**
   * Calcule le niveau de risque basé sur l'historique du manager
   */
  public static async calculateRiskLevel(managerId: number): Promise<DecisionRisque> {
    try {
      const historique = await PnPService.queryList(this.HISTORIQUE_LIST, {
        filter: `Manager eq ${managerId}`,
        top: 20
      });

      if (!historique || historique.length === 0) {
        return 'Aucun'; // Pas assez de données pour évaluer le risque
      }

      // Calculer le ratio moyen (BudgetFinal / BudgetInitial)
      // Un ratio faible (beaucoup de refus/réductions) indique un risque élevé de dépassement ou de mauvaises estimations
      let totalInitial = 0;
      let totalFinal = 0;
      
      historique.forEach((h: any) => {
        totalInitial += h.BudgetInitial || 0;
        totalFinal += h.BudgetFinal || h.BudgetInitial || 0;
      });

      if (totalInitial === 0) return 'Aucun';

      const ratio = totalFinal / totalInitial;

      if (ratio > 1.1) return 'Élevé';     // Demande systématiquement trop
      if (ratio > 0.95) return 'Moyen';    // Demande proche du réel
      if (ratio > 0.8) return 'Faible';    // Bonne estimation
      return 'Aucun';
    } catch (error) {
      console.error('❌ Error calculating risk level:', error);
      return 'Aucun';
    }
  }

  private static async getBudgeManagerById(managerId: number): Promise<IBudgeManager> {
    try {
      const items = await PnPService.queryList(this.BUDGET_LIST, {
        filter: `ManagerId eq ${managerId}`
      });

      if (items.length === 0) {
        throw new Error(`No budget found for manager ${managerId}`);
      }

      return this.mapBudgeManager(items[0]);
    } catch (error) {
      console.error('❌ Error getting budget by ID:', error);
      throw error;
    }
  }
}
