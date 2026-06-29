/**
 * DemandeService - Gère les demandes de formation (workflow d'approbation)
 * Liste SharePoint: demandeformation
 */

import { PnPService } from './PnPService';
import { BudgetService } from './BudgetService';
import { IntegrationService, AuditAction, AuditSystem } from './IntegrationService';
import { safeParseDate, formatDateForSharePoint } from './SessionService';

export type DemandeStatut = 'Soumise' | 'Approuvee_Manager' | 'Approuvee_RH' | 'Rejetee' | 'Acceptee' | 'Annulee';

export interface IDemande {
  Id?: number;
  Title: string; // Titre
  FormationTitre?: string;
  DateSouhaitee?: string;
  Justification?: string;
  Status: DemandeStatut;
  ManagerEmail?: string;
  ManagerNom?: string;
  Departement?: string;
  EmployeId?: number;
  FormationId?: number;
  ManagerId?: number;
  // Champs additionnels possibles
  DateSoumission?: string;
  BudgetDemande?: number;
  CommentaireManager?: string;
  CommentaireRH?: string;
  DateApprobationManager?: string;
  DateApprobationRH?: string;
  EmployeNom?: string;
  EmployeEmail?: string;
  Priorite?: string;
  Projet?: string;
  RejectionReason?: string;
  RejectionDate?: string;
  ApprovedBy?: string;
}

export class DemandeService {
  private static readonly LIST_NAME = 'DemandesFormation';
  private static cachedFields: string[] | null = null;

  /**
   * Récupère dynamiquement les colonnes de la liste pour éviter les erreurs 400 (OData)
   */
  private static async getFields(): Promise<string[]> {
    if (this.cachedFields) return this.cachedFields;
    try {
      this.cachedFields = await PnPService.getListFields(this.LIST_NAME);
      console.log(`[DemandeService] 📋 Colonnes détectées : ${this.cachedFields.join(', ')}`);
      return this.cachedFields;
    } catch {
      return [];
    }
  }

  /**
   * Construit un payload qui ne contient QUE les colonnes existantes dans SharePoint
   */
  private static async buildSmartPayload(demande: Partial<IDemande>): Promise<any> {
    const fields = await this.getFields();
    const data: any = {};

    const tryAdd = (internalName: string, value: any) => {
      // Si la liste des champs est vide (erreur API), on tente quand même d'envoyer
      if (fields.length === 0 || fields.some(f => f.toLowerCase() === internalName.toLowerCase())) {
        data[internalName] = value;
      }
    };

    // 1. Champs de base
    if (demande.Title) tryAdd('Title', demande.Title);
    if (demande.FormationTitre) tryAdd('FormationTitre', demande.FormationTitre);
    if (demande.Justification)  tryAdd('Justification', demande.Justification);
    if (demande.ManagerEmail)   tryAdd('ManagerEmail', demande.ManagerEmail);
    if (demande.ManagerNom)     tryAdd('ManagerNom', demande.ManagerNom);
    if (demande.Departement)    tryAdd('Departement', demande.Departement);
    if (demande.EmployeEmail)   tryAdd('EmployeEmail', demande.EmployeEmail);
    if (demande.EmployeNom)     tryAdd('EmployeNom', demande.EmployeNom);
    if (demande.Priorite)       tryAdd('Priorite', demande.Priorite);

    // 2. Dates
    if (demande.DateSouhaitee)  tryAdd('DateSouhaitee', formatDateForSharePoint(demande.DateSouhaitee));
    if (demande.DateSoumission) tryAdd('DateSoumission', formatDateForSharePoint(demande.DateSoumission));

    // 3. Lookups & IDs (Standardized for SharePoint REST)
    // IMPORTANT: Sending the ID with the 'Id' suffix is the most robust way.
    // We avoid sending multiple names for the same property to prevent OData 400 errors.
    
    if (demande.FormationId && demande.FormationId > 0) {
      if (fields.some(f => f.toLowerCase() === 'formationlookup')) {
        tryAdd('FormationLookupId', demande.FormationId);
      } else {
        tryAdd('FormationId', demande.FormationId);
      }
    }
    
    if (demande.EmployeId && demande.EmployeId > 0) {
      if (fields.some(f => f.toLowerCase() === 'employelookup')) {
        tryAdd('EmployeLookupId', demande.EmployeId);
      } else {
        tryAdd('EmployeId', demande.EmployeId);
      }
    }
    
    if (demande.ManagerId && demande.ManagerId > 0) {
      if (fields.some(f => f.toLowerCase() === 'managerlookup')) {
        tryAdd('ManagerLookupId', demande.ManagerId);
      } else {
        tryAdd('ManagerId', demande.ManagerId);
      }
    }

    // 4. Statut
    if (demande.Status) {
      const spStatus = this.mapStatusToSP(demande.Status);
      tryAdd('Statut', spStatus);
      tryAdd('Status', spStatus);
      tryAdd('StatusApp', spStatus);
    }

    // 5. Commentaires & Approbation
    if (demande.CommentaireManager) tryAdd('ManagerComment', demande.CommentaireManager);
    if (demande.CommentaireRH)      tryAdd('RHComment', demande.CommentaireRH);
    if (demande.DateApprobationManager) tryAdd('ManagerApprovalDate', formatDateForSharePoint(demande.DateApprobationManager));
    if (demande.DateApprobationRH)  tryAdd('RHApprovalDate', formatDateForSharePoint(demande.DateApprobationRH));
    if (demande.ApprovedBy)         tryAdd('ApprovedBy', demande.ApprovedBy);
    if (demande.RejectionReason)    tryAdd('RejectionReason', demande.RejectionReason);
    if (demande.RejectionDate)      tryAdd('RejectionDate', formatDateForSharePoint(demande.RejectionDate));

    return data;
  }

  private static safeString(val: any): string {
    if (!val) return '';
    try {
      return String(val).trim();
    } catch {
      return '';
    }
  }

  private static safeNumber(val: any): number {
    if (!val) return 0;
    const n = Number(val);
    return isNaN(n) ? 0 : n;
  }

  /**
   * Initialise la liste des demandes avec Lookups natifs (Expert Edition)
   */
  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(
        this.LIST_NAME,
        'Demandes de formation avec workflow d\'approbation'
      );

      // 1. Colonnes standards
      const fieldsToAdd = [
        { name: 'FormationTitre', type: 'text' },
        { name: 'EmployeNom', type: 'text' },
        { name: 'EmployeEmail', type: 'text' },
        { name: 'ManagerNom', type: 'text' },
        { name: 'ManagerEmail', type: 'text' },
        { name: 'DateSoumission', type: 'datetime' },
        { name: 'DateSouhaitee', type: 'datetime' },
        { name: 'Justification', type: 'multiline' },
        { name: 'BudgetDemande', type: 'number' },
        { name: 'Statut', type: 'choice', options: ['Soumise', 'En attente Manager', 'En attente RH', 'Validée RH', 'Refusée', 'Annulée'] },
        { name: 'StatusApp', type: 'text' }, // Champ technique de secours
        { name: 'ManagerComment', type: 'multiline' },
        { name: 'ManagerApprovalDate', type: 'datetime' },
        { name: 'RHComment', type: 'multiline' },
        { name: 'RHApprovalDate', type: 'datetime' },
        { name: 'RejectionReason', type: 'multiline' },
        { name: 'RejectionDate', type: 'datetime' },
        { name: 'ApprovedBy', type: 'text' },
        { name: 'Priorite', type: 'choice', options: ['Basse', 'Normale', 'Haute', 'Critique'] },
        { name: 'Projet', type: 'text' }
      ];

      for (const field of fieldsToAdd) {
        await PnPService.addFieldToList(this.LIST_NAME, field.name, field.type as any, false, (field as any).options);
      }

      // 2. Colonnes LOOKUP (Expert)
      await PnPService.addLookupFieldToList(this.LIST_NAME, 'FormationLookup', 'CatalogueFormations', 'Title');
      await PnPService.addLookupFieldToList(this.LIST_NAME, 'EmployeLookup', 'Employes', 'Title');
      await PnPService.addLookupFieldToList(this.LIST_NAME, 'ManagerLookup', 'Employes', 'Title');

      console.log('✅ Demandes list initialized (Expert Lookup Edition)');
    } catch (error) {
      console.error('❌ Error initializing demandes list:', error);
      throw error;
    }
  }

  // ────────────── MAPPING DTO ──────────────

  public static STATUT_SOUMISE = 'Soumise';
  public static STATUT_WAITING_MANAGER = 'En attente Manager';
  public static STATUT_WAITING_RH = 'En attente RH';
  public static STATUT_VALIDEE_RH = 'Validée RH';
  public static STATUT_REFUSEE = 'Refusée';
  public static STATUT_ANNULEE = 'Annulée';

  private static mapStatusToSP(status: string): string {
    switch (status) {
      case 'Soumise': return this.STATUT_SOUMISE; // Reste 'Soumise' initialement
      case 'Approuvee_Manager': return this.STATUT_WAITING_RH; 
      case 'Approuvee_RH':
      case 'Acceptee': return this.STATUT_VALIDEE_RH;
      case 'Rejetee': return this.STATUT_REFUSEE;
      case 'Annulee': return this.STATUT_ANNULEE;
      default: return status || this.STATUT_SOUMISE;
    }
  }

  private static mapStatusToApp(spStatus: string): DemandeStatut {
    if (!spStatus) return 'Soumise';

    const s = String(spStatus).toLowerCase().trim();

    // ── ORDRE CRITIQUE : du plus spécifique au plus général ──

    // 1. Annulée
    if (/annul[eé]e|cancelled|canceled/i.test(s)) {
      return 'Annulee';
    }

    // 2. Refusée / Rejetée
    if (/refus[eé]e|rejet[eé]e|refused|rejected/i.test(s)) {
      return 'Rejetee';
    }

    // 3. Validée RH / Approuvée RH = approbation finale
    if (/valid[eé]e\s*rh/i.test(s) || /approuv[eé]e\s*rh/i.test(s) || /accept[eé]e/i.test(s) || s === 'approved' || s.includes('rh valide')) {
      return 'Acceptee';
    }

    // 4. En attente RH / Approuvée manager = manager a validé, RH doit valider
    if (/en\s*attente\s*rh/i.test(s) || /approuv[eé]e\s*manager/i.test(s) || /vers\s*rh/i.test(s)) {
      return 'Approuvee_Manager';
    }

    // 5. Soumise / En attente manager = soumis, en attente du manager
    if (/soumis[e]?|submitted|en\s*attente\s*manager|demande\s*en\s*attente|en\s*attente/i.test(s)) {
      return 'Soumise';
    }

    console.warn(`[DemandeService] Unknown SP status: "${spStatus}" - defaulting to Soumise`);
    return 'Soumise';
  }

  private static mapToIDemande(item: any): IDemande {
    if (!item || typeof item !== 'object') {
      return { Id: 0, Title: '', Status: 'Soumise', Priorite: 'Normale' };
    }

    // Lire le bon champ statut - 'Statut' est le champ Choice principal
    // 'StatusApp' est conservé comme secours si 'Statut' n'est pas renseigné
    const rawStatut = item?.Statut ?? item?.StatusApp ?? item?.Status ?? '';
    const mappedStatus = this.mapStatusToApp(this.safeString(rawStatut));

    return {
      Id: this.safeNumber(item?.Id),
      Title: this.safeString(item?.Title),
      FormationTitre: this.safeString(item?.FormationTitre ?? item?.Formation ?? item?.FormationTitle),
      DateSouhaitee: safeParseDate(item?.DateSouhaitee ?? item?.DateDebut) || '',
      Justification: this.safeString(item?.Justification ?? item?.Commentaires),
      Status: mappedStatus,
      ManagerEmail: this.safeString(item?.ManagerEmail),
      ManagerNom: this.safeString(item?.ManagerNom),
      Departement: this.safeString(item?.Departement),
      EmployeId: this.safeNumber(item?.EmployeIdId ?? item?.EmployeId ?? item?.EmployeLookupId ?? item?.EmployeLookup?.Id),
      FormationId: this.safeNumber(item?.FormationIdId ?? item?.FormationId ?? item?.FormationLookupId ?? item?.FormationLookup?.Id),
      DateSoumission: safeParseDate(item?.DateSoumission ?? item?.Created) || '',
      // Prise en compte de multiples variations de noms de colonnes pour le budget
      BudgetDemande: this.safeNumber(item?.BudgetDemande ?? item?.BudgetDemande0 ?? item?.CoutFormation ?? item?.PrixFormation),
      CommentaireManager: this.safeString(item?.ManagerComment ?? item?.ManagerCommentaire ?? item?.CommentaireManager),
      CommentaireRH: this.safeString(item?.RHComment ?? item?.RHCommentaire ?? item?.CommentaireRH),
      DateApprobationManager: safeParseDate(item?.ManagerApprovalDate) || '',
      DateApprobationRH: safeParseDate(item?.RHApprovalDate) || '',
      EmployeNom: this.safeString(item?.EmployeNom ?? item?.EmployeNom0 ?? item?.EmployeLookup?.Title),
      // Prise en compte de multiples variations pour l'email
      EmployeEmail: this.safeString(item?.EmployeEmail ?? item?.EmployeEmail0 ?? item?.Author?.Email),
      ManagerId: this.safeNumber(item?.ManagerIdId ?? item?.ManagerId ?? item?.ManagerLookupId ?? item?.ManagerLookup?.Id),
      Priorite: this.safeString(item?.Priorite) || 'Normale',
      Projet: this.safeString(item?.Projet ?? item?.Projet0),
      RejectionReason: this.safeString(item?.RejectionReason || item?.MotifRefus),
      RejectionDate: safeParseDate(item?.RejectionDate) || '',
      ApprovedBy: this.safeString(item?.ApprovedBy)
    };
  }


  // ────────────── DEMANDES CRUD ──────────────

  /**
   * Soumet une nouvelle demande de formation
   */
  public static async submitDemande(demande: Omit<IDemande, 'Id' | 'Status'>): Promise<IDemande | null> {
    try {
      console.log(`[DemandeService] 🚀 Soumission nouvelle demande : ${demande.Title}`);
      
      const itemData = await this.buildSmartPayload({
        ...demande,
        Status: 'Soumise'
      });

      console.log('[DemandeService] 📤 Submitting payload:', JSON.stringify(itemData));

      const result = await PnPService.createListItem<any>(this.LIST_NAME, itemData);

      if (result) {
        const mapped = this.mapToIDemande(result);

        // ✅ DÉCLENCHER LE FLUX D'APPROBATION AUTOMATIQUEMENT
        try {
          const { ApprobationService } = require('./ApprobationService');
          await ApprobationService.creerApprobation({
            Title: `Approbation: ${mapped.FormationTitre || mapped.Title}`,
            DemandeFormationId: mapped.Id!,
            FormationId: mapped.FormationId || 0,
            FormationTitre: mapped.FormationTitre || mapped.Title,
            EmployeId: mapped.EmployeId || 0,
            EmployeNom: mapped.EmployeNom || 'Employé',
            EmployeEmail: mapped.EmployeEmail || '',
            ManagerId: mapped.ManagerId,
            ManagerNom: mapped.ManagerNom,
            BudgetDemande: mapped.BudgetDemande || 0,
            Priorite: (mapped.Priorite as any) || 'Normale',
            Domaine: mapped.Departement || 'Général',
            Projet: mapped.Projet || 'Interne'
          });
          console.log('🚀 [DemandeService] Approbation workflow triggered');
        } catch (fluxError) {
          console.warn('⚠️ [DemandeService] Failed to trigger approbation workflow:', fluxError);
          // Non-bloquant pour la création de la demande
        }

        return mapped;
      }

      return null;
    } catch (error) {
      console.error('❌ Error submitting demande:', error);
      throw error;
    }
  }

  /**
   * Met à jour une demande existante
   */
  public static async updateDemande(demandeId: number, demande: Partial<IDemande>): Promise<boolean> {
    try {
      const payload = await this.buildSmartPayload(demande);
      await this.safeUpdateListItem(demandeId, payload);
      return true;
    } catch (error) {
      console.error(`❌ Error updating demande ${demandeId}:`, error);
      throw error;
    }
  }

  /**
   * Récupère une demande par ID
   */
  public static async getDemandeById(demandeId: number): Promise<IDemande | null> {
    try {
      const item = await PnPService.getListItem<any>(this.LIST_NAME, demandeId);
      return item ? this.mapToIDemande(item) : null;
    } catch (error) {
      console.error(`❌ Error getting demande ${demandeId}:`, error);
      return null;
    }
  }

  /**
   * Récupère toutes les demandes d'un département
   */
  public static async getDemandesByDepartement(departement: string): Promise<IDemande[]> {
    try {
      console.log(`🔍 [DemandeService] Fetching demandes for departement: ${departement}`);
      const safeDept = departement.replace(/'/g, "''");
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `Departement eq '${safeDept}'`,
        orderBy: 'Id' // Or DateDebut/DateSoumission
      });
      return items.map(item => this.mapToIDemande(item)).sort((a, b) => (b.Id || 0) - (a.Id || 0));
    } catch (error) {
      console.error(`❌ Error getting demandes for departement ${departement}:`, error);
      return [];
    }
  }

  /**
   * Désactivé - la logique 24h est gérée côté client uniquement
   * Ne PAS modifier le statut automatiquement car cela corrompt les données
   */
  public static async promoteAgedDemandes(): Promise<number> {
    // DÉSACTIVÉ - ne plus changer le statut automatiquement
    // La fenêtre 24h est gérée par isWithin24Hours() dans le UI uniquement
    console.log('[DemandeService] promoteAgedDemandes: DISABLED - 24h logic is client-side only');
    return 0;
  }

  /**
   * Annule une demande (uniquement si elle est encore au stade 'Soumise' - moins de 24h)
   */
  public static async cancelDemande(demandeId: number): Promise<{ success: boolean; message: string }> {
    try {
      const demande = await this.getDemandeById(demandeId);
      if (!demande) return { success: false, message: 'Demande non trouvée' };
      
      if (demande.Status !== 'Soumise') {
        return { 
          success: false, 
          message: 'Délai de 24h dépassé : la demande est déjà en cours de traitement par le manager.' 
        };
      }
      
      // Mettre à jour Statut et StatusApp pour assurer la propagation et l'affichage direct
      await this.safeUpdateListItem(demandeId, {
        Statut: this.STATUT_ANNULEE,
        StatusApp: this.STATUT_ANNULEE
      });
      
      // Tenter de supprimer l'approbation associée si elle est toujours en attente manager
      try {
        const { ApprobationService } = await import('./ApprobationService');
        const allApps = await ApprobationService.getAll();
        const linkedApp = allApps.find(a => a.DemandeFormationId === demandeId);
        if (linkedApp && linkedApp.Id) {
          await ApprobationService.delete(linkedApp.Id);
          console.log(`✅ [DemandeService] Approbation #${linkedApp.Id} associée supprimée suite à l'annulation`);
        }
      } catch (appError) {
        console.warn(`⚠️ [DemandeService] Impossible de nettoyer l'approbation de la demande #${demandeId}:`, appError);
      }
      
      return { success: true, message: 'Demande annulée avec succès' };
    } catch (error) {
      console.error('❌ Error cancelling demande:', error);
      return { success: false, message: 'Erreur lors de l\'annulation' };
    }
  }

  /**
   * Supprime définitivement une demande de formation de SharePoint ainsi que son approbation associée
   */
  public static async deleteDemande(demandeId: number): Promise<{ success: boolean; message: string }> {
    try {
      // 1. Supprimer la demande de la liste principale
      await PnPService.deleteListItem(this.LIST_NAME, demandeId);
      console.log(`✅ [DemandeService] Demande #${demandeId} supprimée de SharePoint`);
      
      // 2. Tenter de supprimer l'approbation associée
      try {
        const { ApprobationService } = await import('./ApprobationService');
        const allApps = await ApprobationService.getAll();
        const linkedApp = allApps.find(a => a.DemandeFormationId === demandeId);
        if (linkedApp && linkedApp.Id) {
          await ApprobationService.delete(linkedApp.Id);
          console.log(`✅ [DemandeService] Approbation #${linkedApp.Id} associée supprimée de SharePoint`);
        }
      } catch (appError) {
        console.warn(`⚠️ [DemandeService] Impossible de supprimer l'approbation associée à la demande #${demandeId}:`, appError);
      }
      
      return { success: true, message: 'Demande supprimée définitivement avec succès' };
    } catch (error) {
      console.error(`❌ [DemandeService] Error deleting demande ${demandeId}:`, error);
      return { success: false, message: 'Erreur lors de la suppression' };
    }
  }

  /**
   * Récupère TOUTES les demandes (Employee Portal affiche tout)
   * La liste DemandesFormation n'a pas de colonne EmployeEmail distincte
   */
  public static async getDemandesByEmploye(employeId: number, employeEmail?: string): Promise<IDemande[]> {
    console.log(`📥 [DemandeService] Loading demandes for employe: ${employeId} (${employeEmail || 'no email'})`);

    try {
      // On tente de récupérer tout et on filtre en mémoire pour une robustesse maximale
      // Cela évite les erreurs 400 OData si les colonnes EmployeLookupId ou EmployeId manquent ou sont mal nommées
      const items = await PnPService.queryList<any>(this.LIST_NAME, { top: 5000 });
      
      const userEmailLower = (employeEmail || '').toLowerCase().trim();
      
      const mapped = items.map((item: any) => this.mapToIDemande(item));
      
      const filtered = mapped.filter(d => {
        // 1. Match par ID (Lookup ou Number)
        if (employeId && employeId > 0 && d.EmployeId === employeId) return true;
        
        // 2. Match par Email
        if (userEmailLower && (d.EmployeEmail || '').toLowerCase().trim() === userEmailLower) return true;
        
        return false;
      });

      console.log(`✅ [DemandeService] Filtered ${filtered.length} items for employe ${employeId} from ${items.length} total`);
      return filtered.sort((a, b) => (b.Id || 0) - (a.Id || 0));

    } catch (error) {
      console.error(`❌ [DemandeService] Error loading or filtering demandes:`, error);
      return [];
    }
  }


  // ────────────── WORKFLOW MANAGER ──────────────

  /**
   * Récupère les demandes en attente d'approbation du Manager
   */
  public static async getDemandesPendingManager(managerId?: number): Promise<IDemande[]> {
    try {
      // Filtre OData sur la colonne Statut (choice) avec les vraies valeurs SP
      let items: any[] = [];
      try {
        const filter = `Statut eq '${this.STATUT_SOUMISE}'`;
        items = await PnPService.queryList<any>(this.LIST_NAME, { filter });
      } catch {
        // Fallback: récupérer tout et filtrer côté client
        console.warn('[DemandeService] OData filter failed for pending manager, fetching all items...');
        items = await PnPService.queryList<any>(this.LIST_NAME, {});
      }

      const mapped = items.map(item => this.mapToIDemande(item));

      // Filtrage client-side (Soumise)
      let filtered = mapped.filter(d =>
        d.Status === 'Soumise'
      );

      // Filtrer par manager si spécifié
      if (managerId) {
        filtered = filtered.filter(d => d.ManagerId === managerId);
      }

      console.log(`[DemandeService] Pending manager demandes: ${filtered.length}`);
      return filtered;
    } catch (error) {
      console.error('❌ Error getting pending manager demandes:', error);
      return [];
    }
  }

  /**
   * Récupère les demandes en attente d'approbation du Manager de plus de X heures
   */
  public static async getDemandesPendingManagerAged(managerId?: number, hours: number = 24): Promise<IDemande[]> {
    try {
      const allPending = await this.getDemandesPendingManager(managerId);
      const now = new Date();

      const aged = allPending.filter(d => {
        if (!d.DateSoumission) return false;
        const submitDate = new Date(d.DateSoumission);
        const diffMs = now.getTime() - submitDate.getTime();
        const diffHours = diffMs / (1000 * 60 * 60);
        return diffHours >= hours;
      });

      console.log(`[DemandeService] Found ${aged.length} demandes aged > ${hours}h`);
      return aged;
    } catch (error) {
      console.error('❌ Error getting aged pending manager demandes:', error);
      return [];
    }
  }

  /** Helper pour sécuriser la mise à jour (contourne les erreurs 400 si la valeur Choice 'Statut' est refusée par SP) */
  private static async safeUpdateListItem(demandeId: number, updatePayload: any): Promise<any> {
    try {
      // Synchronisation systématique entre le Choice 'Statut' et le Text 'StatusApp'
      if (updatePayload.Statut && !updatePayload.StatusApp) {
        updatePayload.StatusApp = updatePayload.Statut;
      }
      return await PnPService.updateListItemAndVerify(this.LIST_NAME, demandeId, updatePayload);
    } catch (e) {
      console.warn(`⚠️ [DemandeService] Erreur lors de la mise à jour de ${demandeId}. Tentative de fallback...`);
      
      // Si l'erreur vient du champ 'Statut' (Choice), on tente d'utiliser 'StatusApp' (Text)
      if (updatePayload.Statut) {
        const fallbackPayload = { ...updatePayload };
        const statusValue = fallbackPayload.Statut;
        
        // On essaie de sauvegarder dans 'StatusApp' technique au lieu de 'Statut' Choice
        fallbackPayload.StatusApp = statusValue;
        delete fallbackPayload.Statut;
        
        try {
          return await PnPService.updateListItemAndVerify(this.LIST_NAME, demandeId, fallbackPayload);
        } catch (e2) {
          console.error(`❌ [DemandeService] Fallback échoué aussi pour ${demandeId}`);
          throw e2;
        }
      }
      throw e;
    }
  }

  /**
   * Approuve une demande au niveau Manager
   */
  public static async approveDemandeManager(
    demandeId: number,
    managerId: number,
    commentaire?: string
  ): Promise<boolean> {
    try {
      const updatePayload: any = {
        Statut: this.STATUT_WAITING_RH,
        ManagerComment: commentaire || 'Approuvée par le manager',
        ManagerApprovalDate: new Date().toISOString().split('.')[0] + 'Z'
      };

      console.log(`[DemandeService] Approving demande ${demandeId} with payload:`, JSON.stringify(updatePayload));
      await this.safeUpdateListItem(demandeId, updatePayload);
      console.log(`✅ Demande ${demandeId} approuvée par le manager (Statut SP mis à jour)`);

      // 📋 AUDIT LOG: Approbation Manager
      void IntegrationService.logTransaction(
        AuditAction.DEMANDE_APPROVED, AuditSystem.SHAREPOINT, 'Success',
        { details: `Demande #${demandeId} approuvée par Manager #${managerId}`, nbEmployes: 1 }
      );

      // 🔄 Sync avec la liste Approbations
      try {
        const { ApprobationService } = await import('./ApprobationService');
        const allApps = await ApprobationService.getAll();
        const linkedApp = allApps.find(a => a.DemandeFormationId === demandeId);
        if (linkedApp && linkedApp.Id) {
           await ApprobationService.approuverManager(linkedApp.Id, commentaire);
           console.log(`✅ Flux Approbation synchronisé pour Manager (ID: ${linkedApp.Id})`);
        }
      } catch (syncErr) {
        console.warn(`⚠️ Bug sync Approbations (non bloquant):`, syncErr);
      }

      return true;
    } catch (error) {
      console.error('❌ Error approving demande at manager level:', error);
      throw error;
    }
  }

  /**
   * Rejette une demande au niveau Manager
   */
  public static async rejectDemandeManager(
    demandeId: number,
    managerId: number,
    raison: string
  ): Promise<boolean> {
    try {
      const updatePayload: any = {
        Statut: this.STATUT_REFUSEE,
        ManagerComment: raison,
        RejectionDate: new Date().toISOString().split('.')[0] + 'Z'
      };

      console.log(`[DemandeService] Rejecting demande at manager level ${demandeId} with payload:`, JSON.stringify(updatePayload));
      await this.safeUpdateListItem(demandeId, updatePayload);
      console.log(`✅ Demande ${demandeId} rejetée par le manager`);

      // 📋 AUDIT LOG: Rejet Manager
      void IntegrationService.logTransaction(
        AuditAction.DEMANDE_REJECTED, AuditSystem.SHAREPOINT, 'Success',
        { details: `Demande #${demandeId} rejetée par Manager #${managerId}: ${raison.substring(0, 100)}`, nbEmployes: 1 }
      );

      // 🔄 Sync avec la liste Approbations
      try {
        const { ApprobationService } = await import('./ApprobationService');
        const allApps = await ApprobationService.getAll();
        const linkedApp = allApps.find(a => a.DemandeFormationId === demandeId);
        if (linkedApp && linkedApp.Id) {
           await ApprobationService.rejeterManager(linkedApp.Id, raison);
           console.log(`✅ Flux Approbation synchronisé (Rejet Manager ID: ${linkedApp.Id})`);
        }
      } catch (syncErr) {
        console.warn(`⚠️ Bug sync Approbations (non bloquant):`, syncErr);
      }

      return true;
    } catch (error) {
      console.error('❌ Error rejecting demande at manager level:', error);
      throw error;
    }
  }

  // ────────────── WORKFLOW RH ──────────────

  /**
   * Récupère les demandes en attente d'approbation RH
   */
  public static async getDemandesPendingRH(): Promise<IDemande[]> {
    try {
      let items: any[] = [];
      try {
        // Filtre OData sur Statut (colonne choice principale)
        const spStatus = this.STATUT_WAITING_RH;
        items = await PnPService.queryList<any>(this.LIST_NAME, {
          filter: `Statut eq '${spStatus}'`
        });
      } catch {
        // Fallback: récupérer toutes les demandes et filtrer côté client
        console.warn('[DemandeService] OData filter failed for pending RH, fetching all items...');
        items = await PnPService.queryList<any>(this.LIST_NAME, {});
      }

      const mapped = items.map(item => this.mapToIDemande(item));

      // Filtrage côté client: uniquement les demandes "Approuvée manager" en attente RH
      const filtered = mapped.filter(d => d.Status === 'Approuvee_Manager');

      console.log(`[DemandeService] Pending RH demandes: ${filtered.length}`);
      return filtered;
    } catch (error) {
      console.error('❌ Error getting pending RH demandes:', error);
      return [];
    }
  }

  /**
   * Approuve une demande au niveau RH avec vérification budgétaire
   */
  public static async approveDemandeRH(
    demandeId: number,
    rhUserId: number,
    commentaire?: string
  ): Promise<{ success: boolean; message: string; budgetIssue?: boolean }> {
    try {
      // 1. Récupérer la demande pour connaître le département et le budget demandé
      const demande = await this.getDemandeById(demandeId);
      if (!demande) {
        throw new Error(`Demande ${demandeId} non trouvée`);
      }

      // 2. Vérifier le budget du département
      const budgetAmount = demande.BudgetDemande || 0;
      const deptName = demande.Departement || 'Inconnu';

      const budgetCheck = await BudgetService.canApproveBudget(deptName, budgetAmount);

      if (!budgetCheck.canApprove) {
        const remaining = budgetCheck.remaining || 0;
        const msg = `❌ Budget insuffisant pour le département "${deptName}". Demandé: ${budgetAmount} DT, Disponible: ${remaining} DT`;
        console.warn(msg);
        return {
          success: false,
          message: msg,
          budgetIssue: true
        };
      }

      const updatePayload: any = {
        Statut: this.STATUT_VALIDEE_RH,
        RHComment: commentaire || 'Approuvée par la RH',
        RHApprovalDate: new Date().toISOString()
      };

      console.log(`[DemandeService] Approving demande ${demandeId} with payload:`, JSON.stringify(updatePayload));

      const updatedItem = await this.safeUpdateListItem(demandeId, updatePayload);
      console.log(`[DemandeService] Demande ${demandeId} successfully updated:`, updatedItem);

      // 4. Mettre à jour le budget du département
      if (budgetAmount > 0) {
        await BudgetService.updateSpentBudget(deptName, budgetAmount);
      }

      // 5. Inscription automatique à toute session active/planifiée de cette formation
      try {
        if (demande.FormationId && demande.EmployeId) {
          const { SessionService } = await import('./SessionService');
          const sessions = await SessionService.getSessionsByFormation(Number(demande.FormationId));
          const activeSessions = sessions.filter(s => {
            const status = (s.Statut || '').toLowerCase().trim();
            return status !== 'annulée' && status !== 'terminée' && status !== 'refusée' && status !== 'proposed' && status !== 'rejected';
          });
          
          for (const s of activeSessions) {
            if (s.Id) {
              await SessionService.enrollParticipant(
                s.Id,
                demande.EmployeId,
                demande.EmployeNom || 'Employé',
                demande.EmployeEmail || ''
              );
              console.log(`✅ [DemandeService] Auto-enrolled employee ${demande.EmployeNom} to existing active session ${s.Id}`);
            }
          }
        }
      } catch (enrollErr) {
        console.warn(`⚠️ [DemandeService] Failed to auto-enroll employee after RH approval:`, enrollErr);
      }

      // 🔄 Sync avec la liste Approbations
      try {
        const { ApprobationService } = await import('./ApprobationService');
        const allApps = await ApprobationService.getAll();
        const linkedApp = allApps.find(a => a.DemandeFormationId === demandeId);
        if (linkedApp && linkedApp.Id) {
           // Forcer l'approbation via le service Approbation (passe à Admin ou Terminé)
           const rhName = rhUserId.toString(); 
           await ApprobationService.approuverRH(linkedApp.Id, rhName, commentaire);
           console.log(`✅ Flux Approbation synchronisé pour RH (ID: ${linkedApp.Id})`);
        }
      } catch (syncErr) {
        console.warn(`⚠️ Bug sync Approbations RH (non bloquant):`, syncErr);
      }

      console.log(`✅ Demande ${demandeId} approuvée par la RH (Budget: ${budgetAmount} DT)`);

      // 📋 AUDIT LOG: Approbation RH avec impact budgétaire
      void IntegrationService.logTransaction(
        AuditAction.DEMANDE_APPROVED, AuditSystem.SHAREPOINT, 'Success',
        { details: `Demande #${demandeId} validée RH. Budget: ${budgetAmount} DT (${deptName})`, nbEmployes: 1 }
      );

      return {
        success: true,
        message: `Demande approuvée. Budget: ${budgetAmount} DT déduit de "${deptName}"`
      };
    } catch (error) {
      const msg = `❌ Erreur lors de l'approbation de la demande RH: ${error instanceof Error ? error.message : String(error)}`;
      console.error(msg, error);
      return { success: false, message: msg };
    }
  }

  /**
   * Rejette une demande au niveau RH
   */
  public static async rejectDemandeRH(
    demandeId: number,
    rhUserId: number,
    raison: string
  ): Promise<boolean> {
    try {
      const updatePayload: any = {
        Statut: this.STATUT_REFUSEE,
        RHComment: raison,
        RejectionDate: new Date().toISOString().split('.')[0] + 'Z'
      };

      console.log(`[DemandeService] Rejecting demande ${demandeId} with payload:`, JSON.stringify(updatePayload));
      const rejectedItem = await this.safeUpdateListItem(demandeId, updatePayload);
      console.log(`[DemandeService] Demande ${demandeId} successfully rejected:`, rejectedItem);

      // 🔄 Sync avec la liste Approbations
      try {
        const { ApprobationService } = await import('./ApprobationService');
        const allApps = await ApprobationService.getAll();
        const linkedApp = allApps.find(a => a.DemandeFormationId === demandeId);
        if (linkedApp && linkedApp.Id) {
           const rhName = rhUserId.toString();
           await ApprobationService.rejeterRH(linkedApp.Id, rhName, raison);
           console.log(`✅ Flux Approbation synchronisé (Rejet RH ID: ${linkedApp.Id})`);
        }
      } catch (syncErr) {
        console.warn(`⚠️ Bug sync Approbations RH (non bloquant):`, syncErr);
      }

      console.log(`✅ Demande ${demandeId} rejetée par la RH`);

      // 📋 AUDIT LOG: Rejet RH
      void IntegrationService.logTransaction(
        AuditAction.DEMANDE_REJECTED, AuditSystem.SHAREPOINT, 'Success',
        { details: `Demande #${demandeId} rejetée par RH #${rhUserId}: ${raison.substring(0, 100)}`, nbEmployes: 1 }
      );
      return true;
    } catch (error) {
      console.error('❌ Error rejecting demande at RH level:', error);
      throw error;
    }
  }

  // ────────────── QUERIES ET STATISTIQUES ──────────────

  /**
   * Récupère les demandes approuvées
   */
  public static async getApprovedDemandes(): Promise<IDemande[]> {
    try {
      const spStatus = this.mapStatusToSP('Acceptee');
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `Statut eq '${spStatus}'`
      });
      return items.map(item => this.mapToIDemande(item));
    } catch (error) {
      console.error('❌ Error getting approved demandes:', error);
      return [];
    }
  }

  /**
   * Récupère les demandes rejetées
   */
  public static async getRejectedDemandes(): Promise<IDemande[]> {
    try {
      const spStatus = this.mapStatusToSP('Rejetee');
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `Statut eq '${spStatus}'`
      });
      return items.map(item => this.mapToIDemande(item));
    } catch (error) {
      console.error('❌ Error getting rejected demandes:', error);
      return [];
    }
  }

  /**
   * Statistiques des demandes
   */
  public static async getDemandStats(): Promise<{
    totalDemandes: number;
    soumises: number;
    approbation_manager: number;
    approbation_rh: number;
    acceptees: number;
    rejetees: number;
    budgetTotal: number;
  }> {
    try {
      const allDemandes = await PnPService.queryList<IDemande>(this.LIST_NAME, {});

      const stats = {
        totalDemandes: allDemandes.length,
        soumises: 0,
        approbation_manager: 0,
        approbation_rh: 0,
        acceptees: 0,
        rejetees: 0,
        budgetTotal: 0
      };

      allDemandes.forEach((d: any) => {
        const appStatus = this.mapStatusToApp(d.Statut || d.Status);
        switch (appStatus) {
          case 'Soumise':
            stats.soumises++;
            break;
          case 'Approuvee_Manager':
            stats.approbation_manager++;
            break;
          case 'Approuvee_RH':
            stats.approbation_rh++;
            break;
          case 'Acceptee':
            stats.acceptees++;
            break;
          case 'Rejetee':
            stats.rejetees++;
            break;
        }
        stats.budgetTotal += d.BudgetDemande || 0;
      });

      return stats;
    } catch (error) {
      console.error('❌ Error getting demande stats:', error);
      return {
        totalDemandes: 0,
        soumises: 0,
        approbation_manager: 0,
        approbation_rh: 0,
        acceptees: 0,
        rejetees: 0,
        budgetTotal: 0
      };
    }
  }

  /**
   * Récupère toutes les demandes
   */
  public static async getAllDemandes(): Promise<IDemande[]> {
    try {
      console.log(`🔍 [DemandeService] Loading from list '${this.LIST_NAME}'...`);

      // Vérifie que la liste existe
      const listExists = await PnPService.listExists(this.LIST_NAME);
      if (!listExists) {
        console.warn(`⚠️ [DemandeService] List '${this.LIST_NAME}' does not exist yet. Creating it...`);
        // Try to create it
        await PnPService.createListIfNotExists(this.LIST_NAME, 'Demandes de formation');
        console.log(`✨ [DemandeService] List '${this.LIST_NAME}' created. Will return empty initially.`);
        return [];
      }

      // Charge les items en développant les colonnes Lookup pour récupérer les noms
      let items: any[] = [];
      try {
        items = await PnPService.queryList<any>(this.LIST_NAME, {
          select: ['*', 'EmployeLookup/Id', 'EmployeLookup/Title', 'FormationLookup/Id', 'FormationLookup/Title', 'ManagerLookup/Id', 'ManagerLookup/Title'],
          expand: ['EmployeLookup', 'FormationLookup', 'ManagerLookup']
        });
      } catch (err) {
        console.warn('⚠️ [DemandeService] Failed to load lookup expansions, falling back to simple query:', err);
        items = await PnPService.queryList<any>(this.LIST_NAME, {});
      }
      console.log(`✅ [DemandeService] Successfully loaded ${items?.length || 0} items from ${this.LIST_NAME}`);

      if (!items || items.length === 0) {
        console.log(`📭 [DemandeService] No items in list ${this.LIST_NAME}`);
        return [];
      }

      const mapped = items.map(item => this.mapToIDemande(item)).sort((a, b) => (b.Id || 0) - (a.Id || 0));
      console.log(`📊 [DemandeService] Mapped ${mapped.length} demandes successfully`);
      return mapped;
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : String(error);
      console.error(`❌ [DemandeService] Error getting all demandes: ${errorMsg}`, error);
      console.error('Stack:', error instanceof Error ? error.stack : 'N/A');
      return [];
    }
  }

  /**
   * Alias pour getAll() - Récupère toutes les demandes
   */
  public static async getAll(): Promise<IDemande[]> {
    return this.getAllDemandes();
  }
}

