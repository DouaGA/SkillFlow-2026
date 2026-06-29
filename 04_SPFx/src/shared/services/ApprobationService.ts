import { PnPService } from './PnPService';
import { formatDateForSharePoint } from './SessionService';

export type ApprobationEtape = 'Manager' | 'RH' | 'Admin' | 'Employe';
export type ApprobationStatut = 'EnAttente' | 'Approuvee' | 'Rejetee' | 'Modifiee';

export interface IApprobation {
  Id?: number;
  Title: string; // Titre descriptif
  DemandeFormationId: number;
  FormationId: number;
  FormationTitre: string;
  EmployeId: number;
  EmployeNom: string;
  EmployeEmail: string;
  ManagerId?: number;
  ManagerNom?: string;
  ManagerEmail?: string;
  RHId?: number;
  RHNom?: string;
  AdminId?: number;
  AdminNom?: string;
  // Étape courante
  EtapeCourante: ApprobationEtape; // Manager → RH/Admin → Employé
  Statut: ApprobationStatut;
  // Timestamps
  DateCreation: string;
  DateModification: string;
  DateApprobationManager?: string;
  DateApprobationRH?: string;
  DateApprobationAdmin?: string;
  DateNotificationEmploye?: string;
  // Commentaires
  CommentaireManager?: string;
  CommentaireRH?: string;
  CommentaireAdmin?: string;
  CommentaireEmploye?: string;
  // Justification de l'employé (source: DemandesFormation.Justification)
  Justification?: string;
  // Budget & Priorité
  BudgetDemande: number;
  BudgetApprouve?: number;
  Priorite: 'Basse' | 'Normale' | 'Haute' | 'Critique';
  Domaine: string;
  Projet?: string; // Pour filtrage au Manager
  SourceList?: 'Approbations' | 'DemandesFormation'; // Meta-data pour consolidé
  InitiativeId?: number; // Lien vers InitiativeFormation
}

export interface IApprobationStats {
  totalAttente: number;
  totalapprouvees: number;
  totalrejetees: number;
  parEtape: {
    manager: number;
    rh: number;
    admin: number;
    employe: number;
  };
  parPriorite: {
    basse: number;
    normale: number;
    haute: number;
    critique: number;
  };
}

export class ApprobationService {
  private static readonly LIST_NAME = 'Approbations';

  /**
   * Initialise la liste des approbations
   */
  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(
        this.LIST_NAME,
        'Flux d\'approbation Manager → RH/Admin → Employé'
      );

      const fieldsToAdd = [
        { name: 'FormationTitre', type: 'text' },
        { name: 'EmployeNom', type: 'text' },
        { name: 'EmployeEmail', type: 'text' },
        { name: 'ManagerNom', type: 'text' },
        { name: 'RHNom', type: 'text' },
        { name: 'AdminNom', type: 'text' },
        { name: 'EtapeCourante', type: 'choice', options: ['Manager', 'RH', 'Admin', 'Employe'] },
        { name: 'Statut', type: 'choice', options: ['EnAttente', 'Approuvee', 'Rejetee', 'Modifiee'] },
        { name: 'DateCreation', type: 'datetime' },
        { name: 'DateModification', type: 'datetime' },
        { name: 'DateApprobationManager', type: 'datetime' },
        { name: 'DateApprobationRH', type: 'datetime' },
        { name: 'DateApprobationAdmin', type: 'datetime' },
        { name: 'DateNotificationEmploye', type: 'datetime' },
        { name: 'CommentaireManager', type: 'multiline' },
        { name: 'CommentaireRH', type: 'multiline' },
        { name: 'CommentaireAdmin', type: 'multiline' },
        { name: 'CommentaireEmploye', type: 'multiline' },
        { name: 'BudgetDemande', type: 'number' },
        { name: 'BudgetApprouve', type: 'number' },
        { name: 'Priorite', type: 'choice', options: ['Basse', 'Normale', 'Haute', 'Critique'] },
        { name: 'Domaine', type: 'text' },
        { name: 'Projet', type: 'text' },
        { name: 'ManagerEmail', type: 'text' }
      ];

      for (const field of fieldsToAdd) {
        await PnPService.addFieldToList(this.LIST_NAME, field.name, field.type as any, false, (field as any).options);
      }

      // expert relation
      await PnPService.addLookupFieldToList(this.LIST_NAME, 'DemandeLookup', 'DemandesFormation', 'Title');
      await PnPService.addLookupFieldToList(this.LIST_NAME, 'FormationLookup', 'CatalogueFormations', 'Title');
      await PnPService.addLookupFieldToList(this.LIST_NAME, 'EmployeLookup', 'Employes', 'Title');
      await PnPService.addLookupFieldToList(this.LIST_NAME, 'ManagerLookup', 'Employes', 'Title');


      console.log('✅ Approbations list initialized (Expert Lookup Edition)');
    } catch (error) {
      console.error('❌ Error initializing Approbations list:', error);
      throw error;
    }
  }

  // ────────────── MAPPING DTO ──────────────

  private static mapToIApprobation(item: any): IApprobation {
    return {
      Id: item.Id,
      Title: item.Title || '',
      DemandeFormationId: item.DemandeLookupId || item.DemandeLookup?.Id || item.DemandeFormationId || 0,
      FormationId: item.FormationLookupId || item.FormationLookup?.Id || item.FormationId || 0,
      FormationTitre: item.FormationTitre || item.FormationLookup?.Title || '',
      EmployeId: item.EmployeLookupId || item.EmployeLookup?.Id || item.EmployeId || 0,
      EmployeNom: item.EmployeNom || item.EmployeLookup?.Title || '',
      EmployeEmail: item.EmployeEmail || '',
      ManagerId: item.ManagerLookupId || item.ManagerLookup?.Id || item.ManagerId,
      // ...
      ManagerNom: item.ManagerNom || item.ManagerLookup?.Title || '',
      RHId: item.RHId,
      RHNom: item.RHNom || '',
      AdminId: item.AdminId,
      AdminNom: item.AdminNom || '',
      EtapeCourante: (item.EtapeCourante || 'Manager') as ApprobationEtape,
      Statut: (item.Statut || item.Status || item.Statut0 || 'EnAttente') as ApprobationStatut,
      DateCreation: item.DateCreation || item.Created || formatDateForSharePoint(new Date().toISOString()) || '',
      DateModification: item.DateModification || item.Modified || formatDateForSharePoint(new Date().toISOString()) || '',
      DateApprobationManager: item.DateApprobationManager || '',
      DateApprobationRH: item.DateApprobationRH || '',
      DateApprobationAdmin: item.DateApprobationAdmin || '',
      DateNotificationEmploye: item.DateNotificationEmploye || '',
      CommentaireManager: item.CommentaireManager || '',
      CommentaireRH: item.CommentaireRH || '',
      CommentaireAdmin: item.CommentaireAdmin || '',
      CommentaireEmploye: item.CommentaireEmploye || '',
      BudgetDemande: item.BudgetDemande || 0,
      BudgetApprouve: item.BudgetApprouve,
      Priorite: (item.Priorite || 'Normale') as any,
      Domaine: item.Domaine || '',
      Projet: item.Projet || '',
      InitiativeId: item.InitiativeId
    };
  }

  private static cachedFields: string[] | null = null;

  /**
   * Récupère dynamiquement les colonnes de la liste pour éviter les erreurs 400 (OData)
   */
  private static async getFields(): Promise<string[]> {
    if (this.cachedFields) return this.cachedFields;
    try {
      this.cachedFields = await PnPService.getListFields(this.LIST_NAME);
      console.log(`[ApprobationService] 📋 Colonnes détectées : ${this.cachedFields.join(', ')}`);
      return this.cachedFields;
    } catch {
      return [];
    }
  }

  /**
   * Construit un payload qui ne contient QUE les colonnes existantes dans SharePoint
   */
  private static async buildSmartPayload(approbation: Partial<IApprobation>): Promise<any> {
    const fields = await this.getFields();
    const data: any = {};

    const tryAdd = (internalName: string, value: any) => {
      if (fields.length === 0 || fields.some(f => f.toLowerCase() === internalName.toLowerCase())) {
        data[internalName] = value;
      }
    };

    if (approbation.Title) tryAdd('Title', approbation.Title);
    if (approbation.DemandeFormationId !== undefined) tryAdd('DemandeFormationId', approbation.DemandeFormationId);
    if (approbation.FormationId !== undefined) tryAdd('FormationId', approbation.FormationId);
    if (approbation.FormationTitre) tryAdd('FormationTitre', approbation.FormationTitre);
    if (approbation.EmployeNom) tryAdd('EmployeNom', approbation.EmployeNom);
    if (approbation.EmployeEmail) tryAdd('EmployeEmail', approbation.EmployeEmail);
    if (approbation.ManagerNom) tryAdd('ManagerNom', approbation.ManagerNom);
    if (approbation.ManagerEmail) tryAdd('ManagerEmail', approbation.ManagerEmail);
    if (approbation.RHNom) tryAdd('RHNom', approbation.RHNom);
    if (approbation.AdminNom) tryAdd('AdminNom', approbation.AdminNom);
    if (approbation.EtapeCourante) tryAdd('EtapeCourante', approbation.EtapeCourante);

    // Gérer les variations de Statut/Status
    if (approbation.Statut) {
      if (fields.some(f => f.toLowerCase() === 'status')) {
        tryAdd('Status', approbation.Statut);
      } else if (fields.some(f => f.toLowerCase() === 'statut0')) {
        tryAdd('Statut0', approbation.Statut);
      }
      tryAdd('Statut', approbation.Statut);
    }

    if (approbation.DateCreation) tryAdd('DateCreation', approbation.DateCreation);
    if (approbation.DateModification) tryAdd('DateModification', approbation.DateModification);
    if (approbation.DateApprobationManager) tryAdd('DateApprobationManager', approbation.DateApprobationManager);
    if (approbation.DateApprobationRH) tryAdd('DateApprobationRH', approbation.DateApprobationRH);
    if (approbation.DateApprobationAdmin) tryAdd('DateApprobationAdmin', approbation.DateApprobationAdmin);
    if (approbation.DateNotificationEmploye) tryAdd('DateNotificationEmploye', approbation.DateNotificationEmploye);

    if (approbation.CommentaireManager) tryAdd('CommentaireManager', approbation.CommentaireManager);
    if (approbation.CommentaireRH) tryAdd('CommentaireRH', approbation.CommentaireRH);
    if (approbation.CommentaireAdmin) tryAdd('CommentaireAdmin', approbation.CommentaireAdmin);
    if (approbation.CommentaireEmploye) tryAdd('CommentaireEmploye', approbation.CommentaireEmploye);
    if (approbation.Justification) tryAdd('Justification', approbation.Justification);

    if (approbation.BudgetDemande !== undefined) tryAdd('BudgetDemande', approbation.BudgetDemande);
    if (approbation.BudgetApprouve !== undefined) tryAdd('BudgetApprouve', approbation.BudgetApprouve);
    if (approbation.Priorite) tryAdd('Priorite', approbation.Priorite);
    if (approbation.Domaine) tryAdd('Domaine', approbation.Domaine);
    if (approbation.Projet) tryAdd('Projet', approbation.Projet);
    if (approbation.SourceList) tryAdd('SourceList', approbation.SourceList);

    // Lookups
    if (approbation.EmployeId) tryAdd('EmployeLookupId', approbation.EmployeId);
    if (approbation.ManagerId) tryAdd('ManagerLookupId', approbation.ManagerId);
    if (approbation.RHId) tryAdd('RHLookupId', approbation.RHId);
    if (approbation.AdminId) tryAdd('AdminLookupId', approbation.AdminId);

    return data;
  }

  // ────────────── CRUD OPERATIONS ──────────────

  /**
   * Crée une nouvelle approbation (initialisée à l'étape Manager)
   */
  public static async creerApprobation(
    approbation: Omit<IApprobation, 'Id' | 'EtapeCourante' | 'Statut' | 'DateCreation' | 'DateModification'>,
    etapeInitiale: ApprobationEtape = 'Manager'
  ): Promise<IApprobation | null> {
    try {
      const nowStr = formatDateForSharePoint(new Date().toISOString());
      const now = nowStr || '';
      const itemData = await this.buildSmartPayload({
        ...approbation,
        EtapeCourante: etapeInitiale,
        Statut: 'EnAttente',
        DateCreation: now,
        DateModification: now
      });

      const result = await PnPService.createListItem<any>(this.LIST_NAME, itemData);
      return result ? this.mapToIApprobation(result) : null;
    } catch (error) {
      console.error('❌ Error creating approbation:', error);
      throw error;
    }
  }

  /**
   * Propose une formation à un collaborateur (crée l'entrée dans Demandes + Flux Approbation)
   */
  public static async proposerFormation(donnees: any): Promise<boolean> {
    try {
      const now = formatDateForSharePoint(new Date().toISOString());

      const demande = await PnPService.createListItem<any>('DemandesFormation', {
        Title: donnees.Title,
        FormationTitre: donnees.FormationTitre,
        EmployeId: donnees.EmployeId,
        EmployeLookupId: donnees.EmployeId, // Expert Lookup
        FormationLookupId: donnees.FormationId, // Expert Lookup
        EmployeNom: donnees.EmployeNom,
        EmployeEmail: donnees.EmployeEmail,
        ManagerId: donnees.ManagerId,
        ManagerLookupId: donnees.ManagerId, // Expert Lookup
        ManagerNom: donnees.ManagerNom,
        Justification: donnees.Justification,
        DateSoumission: now,
        Statut: 'En attente RH'
      });

      const demandeId = demande?.Id;
      if (!demandeId) {
        console.error('❌ No ID in demande:', demande);
        throw new Error('Failed to create request');
      }

      await this.creerApprobation({
        Title: `[INSCRIPTION] ${donnees.EmployeNom} - ${donnees.FormationTitre}`,
        DemandeFormationId: demandeId,
        FormationId: donnees.FormationId || 0,
        FormationTitre: donnees.FormationTitre,
        EmployeId: donnees.EmployeId,
        EmployeNom: donnees.EmployeNom,
        EmployeEmail: donnees.EmployeEmail,
        ManagerId: donnees.ManagerId,
        ManagerNom: donnees.ManagerNom,
        BudgetDemande: donnees.BudgetDemande || 0,
        Priorite: donnees.Priorite || 'Normale',
        Domaine: donnees.Domaine || 'Général',
        Projet: 'Inscription',
        CommentaireManager: donnees.Justification
      }, 'RH');

      return true;
    } catch (error) {
      console.error('❌ Error proposing formation:', error);
      return false;
    }
  }

  /**
   * Propose la création d'un nouveau module au catalogue
   */
  public static async proposerNouveauModule(moduleData: any, managerId: number, managerNom: string, managerEmail?: string): Promise<boolean> {
    try {
      // 1. Créer le module comme "Proposé" et Inactif
      const formationPayload = {
        Title: moduleData.Title,
        Code: moduleData.Code || `MOD-${Math.floor(Math.random() * 9000) + 1000}`,
        Description: moduleData.Description,
        Domaine: moduleData.Domaine,
        DureeJours: moduleData.DureeJours,
        Niveau: moduleData.Niveau,
        Prix: moduleData.Prix || 0,
        PlacesDisponibles: moduleData.PlacesDisponibles || 20,
        Actif: false,
        statut: 'collect' // Use 'collect' so it shows up as a Proposal for RH
      };

      const result = await PnPService.createListItem('CatalogueFormations', formationPayload);

      // PnPService.createListItem returns result.data which contains Id
      const moduleId = result?.Id || result?.ID;

      if (!moduleId) {
        console.error('❌ No ID in result. Full result object:', result);
        throw new Error('Failed to create module - no ID returned');
      }

      console.log(`✅ Formation/Module created with ID: ${moduleId}`);

      // 2. Créer l'approbation
      await this.creerApprobation({
        Title: `[NOUVEAU MODULE] ${moduleData.Title}`,
        DemandeFormationId: 0,
        FormationId: moduleId,
        FormationTitre: moduleData.Title,
        EmployeId: managerId, // Le manager est le demandeur ici
        EmployeNom: managerNom,
        EmployeEmail: '',
        ManagerId: managerId,
        ManagerNom: managerNom,
        ManagerEmail: managerEmail,
        BudgetDemande: moduleData.Prix || 0,
        Priorite: 'Normale',
        Domaine: moduleData.Domaine || 'Général',
        Projet: 'Module',
        CommentaireManager: moduleData.Description
      }, 'RH');

      console.log(`✅ New module proposed: ${moduleData.Title} (ID: ${moduleId})`);
      return true;
    } catch (error) {
      console.error('❌ Error proposing new module:', error);
      return false;
    }
  }

  /**
   * Propose la création d'un nouveau Poste de Travail
   */
  public static async proposerNouveauPoste(posteData: any, managerId: number, managerNom: string, managerEmail?: string): Promise<boolean> {
    try {
      // 1. Créer le poste (Inactif/Proposé)
      const { PosteService } = await import('./PosteService');
      const result = await PosteService.createPoste({
        ...posteData,
        Actif: false,
        statut: 'Propose',
        DateCreation: formatDateForSharePoint(new Date().toISOString()) || ''
      });

      const posteId = result?.Id;

      if (!posteId) {
        console.error('❌ No ID in result:', result);
        throw new Error('Failed to create poste - no ID returned');
      }

      // 2. Créer l'approbation - Link FormationId to the newly created poste.Id
      await this.creerApprobation({
        Title: `[NOUVEAU POSTE] ${posteData.Title}`,
        DemandeFormationId: 0,
        FormationId: posteId, // Link to the newly created poste ID
        FormationTitre: `Poste: ${posteData.Title}`,
        EmployeId: managerId,
        EmployeNom: managerNom,
        EmployeEmail: '',
        ManagerId: managerId,
        ManagerNom: managerNom,
        ManagerEmail: managerEmail,
        BudgetDemande: 0,
        Priorite: 'Normale',
        Domaine: 'RH / Structure',
        Projet: 'Poste', // Marker for job position
        CommentaireManager: posteData.Description
      }, 'RH');

      console.log(`✅ New poste proposed: ${posteData.Title} (ID: ${posteId})`);
      return true;
    } catch (error) {
      console.error('❌ Error proposing new poste:', error);
      return false;
    }
  }

  /**
   * Récupère toutes les approbations
   */
  public static async getAll(): Promise<IApprobation[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        orderBy: 'DateCreation',
        ascending: false
      });
      return items.map(item => this.mapToIApprobation(item));
    } catch (error) {
      console.error('❌ Error getting all approbations:', error);
      return [];
    }
  }

  /**
   * Récupère une approbation par ID
   */
  public static async getById(approbationId: number): Promise<IApprobation | null> {
    try {
      const item = await PnPService.getListItem<any>(
        this.LIST_NAME,
        approbationId,
        ['*', 'EmployeLookup/Title', 'ManagerLookup/Title'],
        ['EmployeLookup', 'ManagerLookup']
      );
      return item ? this.mapToIApprobation(item) : null;
    } catch (error) {
      console.error(`❌ Error getting approbation ${approbationId}:`, error);
      return null;
    }
  }

  /**
   * Récupère les approbations initiées par un manager pour son équipe
   */
  public static async getPropositionsByManager(managerId: number): Promise<IApprobation[]> {
    try {
      if (!managerId) return [];
      console.log(`🔍 [ApprobationService] Getting proposals for ManagerId: ${managerId}`);
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `(ManagerId eq ${managerId} or ManagerLookupId eq ${managerId})`,
        select: ['*', 'EmployeLookup/Title', 'ManagerLookup/Title'],
        expand: ['EmployeLookup', 'ManagerLookup'],
        orderBy: 'DateCreation',
        ascending: false
      });
      return items.map(item => this.mapToIApprobation(item));
    } catch (error) {
      console.error('❌ Error getting propositions by manager:', error);
      return [];
    }
  }

  /**
   * RÉCUPÉRATION UNIFIÉE ET SYNCHRONISÉE
   * Fusionne l'historique et les propositions en cours dans un seul flux
   */
  public static async getUnifiedHistory(managerId: number, managerEmail?: string): Promise<IApprobation[]> {
    try {
      if (!managerId) return [];

      let emailForSearch = managerEmail;
      if (!emailForSearch) {
        try {
          const { EmployeService } = await import('./EmployeService');
          const emp = await EmployeService.getEmployeById(managerId);
          emailForSearch = emp?.Email;
        } catch (e) {
          console.warn('[History] Failed to resolve manager email:', e);
        }
      }

      let spUserId: number | null = null;
      if (emailForSearch) {
        try {
          const spUser = await PnPService.searchUserByEmail(emailForSearch);
          if (spUser) {
            spUserId = spUser.Id;
          }
        } catch (e) {
          console.warn('[History] Failed to search site user by email:', e);
        }
      }

      const fields = await this.getFields();
      const hasManagerEmail = fields.some(f => f.toLowerCase() === 'manageremail');

      const filter = (hasManagerEmail && emailForSearch)
        ? `(ManagerId eq ${managerId} or ManagerLookupId eq ${managerId} or ManagerEmail eq '${emailForSearch}')`
        : `(ManagerId eq ${managerId} or ManagerLookupId eq ${managerId})`;

      // 1. Récupération des sources avec protection contre les listes manquantes (404)
      const [approbations, requests, catalogRequests] = await Promise.all([
        PnPService.queryList<any>(this.LIST_NAME, {
          filter: filter,
          select: ['*', 'EmployeLookup/Title', 'EmployeLookup/Email', 'ManagerLookup/Title'],
          expand: ['EmployeLookup', 'ManagerLookup'],
          orderBy: 'Created',
          ascending: false
        }).catch(err => { console.warn(`[History] ${this.LIST_NAME} query failed:`, err); return []; }),

        PnPService.queryList<any>('DemandesFormation', {
          filter: filter,
          select: ['*', 'EmployeLookup/Title', 'EmployeLookup/Email', 'ManagerLookup/Title'],
          expand: ['EmployeLookup', 'ManagerLookup'],
          orderBy: 'Modified',
          ascending: false
        }).catch(err => { console.warn('[History] DemandesFormation query failed:', err); return []; }),

        PnPService.queryList<any>('CatalogueFormations', {
          filter: spUserId ? `AuthorId eq ${spUserId}` : undefined,
          orderBy: 'Created',
          ascending: false
        }).catch(err => { console.warn('[History] CatalogueFormations query failed:', err); return []; })
      ]);

      // 2. Mapping initial
      const mappedApp = approbations.map(i => ({ ...this.mapToIApprobation(i), SourceList: 'Approbations' }));
      const mappedReq = requests
        .filter((d: any) => {
          const rawStatut = (d.Statut || d.Status || d.StatusApp || "").toLowerCase();
          return !rawStatut.includes('annul');
        })
        .map(d => {
          const rawStatut = (d.Statut || d.Status || d.StatusApp || "").toLowerCase();
          return {
            Id: d.Id,
            Title: d.Title,
            FormationTitre: d.FormationTitre || d.Formation || d.Title,
            EmployeNom: d.EmployeNom || d.EmployeLookup?.Title || d.EmployeId?.Title || 'Employé',
            EmployeEmail: d.EmployeEmail || d.EmployeLookup?.Email || '', // Utilisation de l'email du lookup
            ManagerId: managerId,
            Statut: (rawStatut.includes('rejet') || rawStatut.includes('refus')) ? 'Rejetee' :
              (rawStatut.includes('rh') || rawStatut.includes('accept') || rawStatut.includes('valid')) ? 'Approuvee' : 'EnAttente',
            DateCreation: d.Created || d.DateSoumission,
            DateModification: d.Modified || d.DateSoumission,
            BudgetDemande: d.BudgetDemande || 0,
            SourceList: 'DemandesFormation'
          };
        });


      // Local filtering fallback for catalogue items if spUserId was null (so no server AuthorId filter was applied)
      const filteredCatalogRequests = spUserId
        ? catalogRequests
        : catalogRequests.filter((c: any) => c.Actif === false || c.statut === 'collect' || c.Statut === 'collect');

      const mappedCatalog = filteredCatalogRequests.map(c => {
        const s = String(c.Statut0 || c.statut || c.Statut || "").toLowerCase().trim();
        return {
          Id: c.Id,
          Title: `[CATALOGUE] ${c.Title}`,
          FormationTitre: c.Title,
          EmployeNom: 'Manager (Proposition)',
          EmployeEmail: emailForSearch || '',
          ManagerId: managerId,
          Statut: (s.includes('accept') || s.includes('valid') || s.includes('approuv')) ? 'Approuvee' :
            (s.includes('refus') || s.includes('rejet')) ? 'Rejetee' : 'EnAttente',
          DateCreation: c.Created,
          DateModification: c.Modified || c.Created,
          BudgetDemande: c.Prix || 0,
          Projet: 'Module',
          SourceList: 'CatalogueFormations'
        };
      });

      // 3. SYNCHRONISATION AVEC CATALOGUE
      const { FormationService } = await import('./FormationService');
      const allFormations = await FormationService.getAll(false);

      const unified = [...mappedApp, ...mappedReq as any, ...mappedCatalog as any].map(base => {
        if (base.FormationTitre) {
          const match = allFormations.find(f => {
            const clean = (s: string) => (s || "").toLowerCase().replace(/[^a-z0-9]/g, '');
            const fTitle = clean(f.Title);
            const bTitle = clean(base.FormationTitre);
            return fTitle === bTitle || (fTitle.length > 3 && bTitle.includes(fTitle));
          });

          if (match) {
            // Flexible string matching for status from CatalogueFormations
            const s = String((match as any).Statut0 || (match as any).statut || match.Statut || "").toLowerCase().trim();
            if (s.includes('accept') || s.includes('valid') || s.includes('approuv')) {
              base.Statut = 'Approuvee';
            } else if (s.includes('refus') || s.includes('rejet')) {
              base.Statut = 'Rejetee';
            } else if (s.includes('attente') || s.includes('soumise') || s.includes('collect')) {
              base.Statut = 'EnAttente';
            }
          }
        }
        return base;
      });

      return unified.sort((a, b) => new Date(b.DateModification || b.DateCreation).getTime() - new Date(a.DateModification || a.DateCreation).getTime());
    } catch (error) {
      console.error("❌ Error fetching unified history:", error);
      return [];
    }
  }

  public static async getHistoryByManager(managerId: number): Promise<IApprobation[]> {
    return this.getUnifiedHistory(managerId);
  }

  public static async getActiveProposalsByManager(managerId: number): Promise<IApprobation[]> {
    const all = await this.getUnifiedHistory(managerId);
    return all.filter(a => a.Statut === 'EnAttente');
  }

  /**
   * Récupère les formations VALIDÉES pour l'équipe (Plan de formation)
   */
  public static async getValidatedTeamFormations(managerId?: number): Promise<IApprobation[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `Statut eq 'Approuvee'${managerId ? ' and ManagerId eq ' + managerId : ''}`,
        orderBy: 'DateApprobationAdmin',
        ascending: false
      });
      return items.map(item => this.mapToIApprobation(item));
    } catch (error) {
      console.error('❌ Error getting validated team formations:', error);
      return [];
    }
  }

  /**
   * Récupère les approbations en attente pour le Manager (étape Manager)
   */
  public static async getAttentesManager(managerId?: number): Promise<IApprobation[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `EtapeCourante eq 'Manager' and Statut eq 'EnAttente'`,
        select: ['*', 'EmployeLookup/Title', 'ManagerLookup/Title'],
        expand: ['EmployeLookup', 'ManagerLookup'],
        orderBy: 'Priorite',
        ascending: false
      });
      return items.map(item => ({
        ...this.mapToIApprobation(item),
        SourceList: 'Approbations'
      }));
    } catch (error) {
      console.error('❌ Error getting attentes manager:', error);
      return [];
    }
  }

  /**
   * Récupère TOUTES les tâches du Manager (Approbations + DemandesFormation > 24h)
   */
  public static async getConsolidatedInbox(managerId?: number): Promise<IApprobation[]> {
    try {
      // 1. Récupérer les items de la liste Approbations (déjà dans le flux)
      const approbations = await this.getAttentesManager(managerId);

      // 2. Récupérer les demandes de formation en attente manager
      // Colonne du statut = 'Statut' (field interne), valeurs réelles dans la liste
      let pendingDemandes: any[] = [];
      try {
        // SharePoint OData filter on Choice columns can be tricky.
        pendingDemandes = await PnPService.queryList<any>('DemandesFormation', {
          filter: managerId ? `ManagerId eq ${managerId} or ManagerLookupId eq ${managerId}` : undefined,
          select: ['*', 'EmployeLookup/Title', 'ManagerLookup/Title'],
          expand: ['EmployeLookup', 'ManagerLookup'],
          orderBy: 'Created',
          ascending: false
        });

        const nowMs = new Date().getTime();
        pendingDemandes = pendingDemandes.filter((d: any) => {
          const s = (d.Statut || d.Status || '').toLowerCase();
          const isPending = s.includes('attente manager') || s.includes('soumise') || s === 'en attente';

          if (!isPending) return false;

          // Règle des 24h : le manager ne voit pas les demandes "Soumise" de moins de 24h
          if (s.includes('soumise')) {
            const dateSoumission = d.DateSoumission ? new Date(d.DateSoumission) : new Date(d.Created);
            if (!isNaN(dateSoumission.getTime())) {
              const diffInHours = (nowMs - dateSoumission.getTime()) / (1000 * 60 * 60);
              return diffInHours >= 24;
            }
          }

          return true;
        });
      } catch {
        pendingDemandes = [];
      }

      const now = new Date();
      const demandsAsApprobations: IApprobation[] = pendingDemandes
        .map((d: any) => ({
          Id: d.Id,
          Title: `[EMPLOYÉ] ${d.Title}`,
          DemandeFormationId: d.Id,
          FormationId: d.FormationLookup?.Id || d.FormationId || 0,
          FormationTitre: d.FormationLookup?.Title || d.FormationTitre || d.Formation || d.Title,
          EmployeId: d.EmployeLookup?.Id || d.EmployeId || 0,
          EmployeNom: d.EmployeLookup?.Title || d.EmployeNom || 'Employé',
          EmployeEmail: d.EmployeEmail || '',
          ManagerId: d.ManagerLookup?.Id || d.ManagerId || managerId,
          ManagerNom: d.ManagerLookup?.Title || d.ManagerNom || '',
          EtapeCourante: 'Manager' as any,
          Statut: 'EnAttente' as any,
          DateCreation: d.Created || d.DateSoumission || formatDateForSharePoint(now.toISOString()) || '',
          DateModification: d.Modified || d.DateSoumission || formatDateForSharePoint(now.toISOString()) || '',
          BudgetDemande: d.BudgetDemande || 0,
          Priorite: (d.Priorite || 'Normale') as any,
          Domaine: d.Projet || d.Departement || 'Général',
          Projet: d.Projet || '',
          Justification: d.Justification || '',
          CommentaireManager: '',
          SourceList: 'DemandesFormation' as any
        }));

      // Fusionner les deux listes
      const all = [...approbations, ...demandsAsApprobations];

      // Filtrer pour ne garder que ce qui est à l'étape Manager (sécurité supplémentaire)
      return all.filter(a => a.EtapeCourante === 'Manager').sort((a, b) =>
        new Date(b.DateCreation).getTime() - new Date(a.DateCreation).getTime()
      );
    } catch (error) {
      console.error('❌ Error getting consolidated inbox:', error);
      return [];
    }
  }

  /**
   * Rejette une approbation à l'étape Manager (Consolidé)
   */
  public static async rejeterConsolidé(approbation: IApprobation, commentaire: string): Promise<boolean> {
    try {
      const now = new Date().toISOString().split('.')[0] + 'Z';

      if (approbation.SourceList === 'DemandesFormation') {
        // Mettre à jour la demande originale avec les vrais noms de colonnes
        await PnPService.updateListItem('DemandesFormation', approbation.Id!, {
          Statut: 'Refusée',                  // Consistent with DemandeService.STATUT_REFUSEE
          ManagerComment: commentaire,         // Colonne 'ManagerComment'
          ManagerApprovalDate: now,            // Colonne 'ManagerApprovalDate'
          RejectionReason: commentaire,        // Colonne 'RejectionReason'
          RejectionDate: now                   // Colonne 'RejectionDate'
        });
      } else {
        await this.rejeterManager(approbation.Id!, commentaire);
      }
      return true;
    } catch (error) {
      console.error('❌ Error in rejeterConsolidé:', error);
      throw error;
    }
  }

  /**
   * Récupère les approbations en attente pour le RH (étape RH)
   */
  public static async getAttentesRH(): Promise<IApprobation[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `EtapeCourante eq 'RH' and Statut eq 'EnAttente'`,
        select: ['*', 'EmployeLookup/Title', 'ManagerLookup/Title'],
        expand: ['EmployeLookup', 'ManagerLookup'],
        orderBy: 'DateModification',
        ascending: false
      });
      return items.map(item => this.mapToIApprobation(item));
    } catch (error) {
      console.error('❌ Error getting attentes RH:', error);
      return [];
    }
  }

  /**
   * Récupère les approbations en attente pour l'Admin (étape Admin)
   */
  public static async getAttentesAdmin(): Promise<IApprobation[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `EtapeCourante eq 'Admin' and Statut eq 'EnAttente'`,
        orderBy: 'DateModification',
        ascending: false
      });
      return items.map(item => this.mapToIApprobation(item));
    } catch (error) {
      console.error('❌ Error getting attentes admin:', error);
      return [];
    }
  }

  /**
   * Récupère les approbations en attente pour l'Employé (notification)
   */
  public static async getAttentesEmploye(employeId: number): Promise<IApprobation[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `EmployeId eq ${employeId} and Statut eq 'EnAttente'`,
        orderBy: 'DateCreation',
        ascending: false
      });
      return items.map(item => this.mapToIApprobation(item));
    } catch (error) {
      console.error('❌ Error getting attentes employe:', error);
      return [];
    }
  }

  /**
   * Accepte une approbation à l'étape Manager (Consolidé)
   */
  public static async approuverConsolidé(approbation: IApprobation, adminNom?: string, commentaire?: string, budgetApprouve?: number): Promise<boolean> {
    try {
      const now = formatDateForSharePoint(new Date().toISOString());

      if (approbation.SourceList === 'DemandesFormation') {
        // Déterminer l'étape suivante (Inscription -> RH, Module/Poste -> Admin)
        const estProjetSpecial = approbation.Projet === 'Module' || approbation.Projet === 'Poste';
        const etapeSuivante = estProjetSpecial ? 'Admin' : 'RH';
        const spStatutDemande = estProjetSpecial ? 'En attente Admin' : 'En attente RH';

        // Mettre à jour la demande originale dans DemandesFormation
        await PnPService.updateListItem('DemandesFormation', approbation.Id!, {
          Statut: spStatutDemande,
          ManagerComment: commentaire || 'Approuvée par le manager',
          ManagerApprovalDate: now,
          ApprovedBy: adminNom || 'Manager'
        } as any);

        // Créer l'entrée dans la liste Approbations pour la prochaine étape
        await this.creerApprobation({
          Title: `[MANAGER APPROUVÉ] ${approbation.FormationTitre}`,
          DemandeFormationId: approbation.Id!,
          FormationId: approbation.FormationId,
          FormationTitre: approbation.FormationTitre,
          EmployeId: approbation.EmployeId,
          EmployeNom: approbation.EmployeNom,
          EmployeEmail: approbation.EmployeEmail,
          ManagerId: approbation.ManagerId,
          ManagerNom: approbation.ManagerNom,
          BudgetDemande: approbation.BudgetDemande,
          Priorite: approbation.Priorite,
          Domaine: approbation.Domaine,
          Projet: approbation.Projet,
          CommentaireManager: commentaire,
          BudgetApprouve: budgetApprouve
        }, etapeSuivante);
      } else {
        // Source: liste Approbations — appliquer la progression Manager → Admin
        await this.approuverManager(approbation.Id!, commentaire, budgetApprouve);
      }
      return true;
    } catch (error) {
      console.error('❌ Error in approuverConsolidé:', error);
      throw error;
    }
  }
  public static async approuverManager(approbationId: number, commentaire?: string, budgetApprouve?: number): Promise<IApprobation | null> {
    try {
      const approbation = await this.getById(approbationId);
      if (!approbation || approbation.EtapeCourante !== 'Manager') {
        throw new Error('Approbation not at Manager stage');
      }

      const nowStr = formatDateForSharePoint(new Date().toISOString());
      const now = nowStr || '';

      // LOGIQUE DUAL-WORKFLOW: 
      // Si c'est une demande de formation standard -> RH
      // Si c'est un module/poste -> Admin
      const estProjetSpecial = approbation.Projet === 'Module' || approbation.Projet === 'Poste';
      const etapeSuivante = estProjetSpecial ? 'Admin' : 'RH';

      const updateData = await this.buildSmartPayload({
        ...approbation,
        EtapeCourante: etapeSuivante,
        Statut: 'EnAttente',
        DateApprobationManager: now,
        DateModification: now,
        CommentaireManager: commentaire,
        BudgetApprouve: budgetApprouve
      });

      await PnPService.updateListItem(this.LIST_NAME, approbationId, updateData);

      // 🔄 SYNC CRITIQUE : Mettre à jour DemandesFormation pour que l'employé voit "En attente RH"
      if (approbation.DemandeFormationId && approbation.DemandeFormationId > 0) {
        try {
          const { DemandeService } = await import('./DemandeService');
          await DemandeService.updateDemande(approbation.DemandeFormationId, { Status: 'Approuvee_Manager' });
          console.log(`✅ [approuverManager] DemandesFormation ${approbation.DemandeFormationId} synced to "En attente RH"`);
        } catch (syncErr) {
          console.warn('⚠️ [approuverManager] Sync DemandesFormation failed (non-bloquant):', syncErr);
        }
      }

      return await this.getById(approbationId);
    } catch (error) {
      console.error(`❌ Error approving approbation ${approbationId} by manager:`, error);
      return null;
    }
  }

  /**
   * Rejette une approbation à l'étape Manager
   */
  public static async rejeterManager(approbationId: number, commentaire?: string): Promise<IApprobation | null> {
    try {
      console.log(`🔴 [rejeterManager] STARTING - Approbation ID: ${approbationId}, Comment: ${commentaire}`);

      const approbation = await this.getById(approbationId);
      console.log(`🔴 [rejeterManager] Retrieved approbation:`, approbation);

      if (!approbation || approbation.EtapeCourante !== 'Manager') {
        console.error(`❌ [rejeterManager] Approbation not at Manager stage. EtapeCourante: ${approbation?.EtapeCourante}`);
        throw new Error('Approbation not at Manager stage');
      }

      const now = new Date().toISOString().split('.')[0] + 'Z';
      const updateData = await this.buildSmartPayload({
        ...approbation,
        Statut: 'Rejetee',
        DateApprobationManager: now,
        DateModification: now,
        CommentaireManager: commentaire
      });

      console.log(`🔴 [rejeterManager] Updating Approbation item with:`, updateData);
      await PnPService.updateListItem(this.LIST_NAME, approbationId, updateData);
      console.log(`✅ [rejeterManager] Approbation ${approbationId} updated to Rejetee in Approbations list`);

      // 🔄 Sync with Demande list - IMPORTANT: Mettre à jour le statut de la demande originale
      if (approbation.DemandeFormationId && approbation.DemandeFormationId > 0) {
        console.log(`🔴 [rejeterManager] SYNCING with DemandesFormation - ID: ${approbation.DemandeFormationId}`);
        const { DemandeService } = await import('./DemandeService');
        const syncResult = await DemandeService.updateDemande(approbation.DemandeFormationId, { Status: 'Rejetee' });
        console.log(`✅ [rejeterManager] DemandeFormation ${approbation.DemandeFormationId} sync result: ${syncResult}`);
      } else {
        console.warn(`⚠️  [rejeterManager] No DemandeFormationId to sync. DemandeFormationId: ${approbation.DemandeFormationId}`);
      }

      const updated = await this.getById(approbationId);
      console.log(`✅ [rejeterManager] Final approbation state:`, updated);
      return updated;
    } catch (error) {
      console.error(`❌ Error rejecting approbation ${approbationId} by manager:`, error);
      return null;
    }
  }

  /**
   * Accepte une approbation à l'étape RH (Workflow 1: Demandes de formation)
   */
  public static async approuverRH(approbationId: number, rhNom?: string, commentaire?: string): Promise<IApprobation | null> {
    try {
      console.log(`🟢 [approuverRH] STARTING - Approbation ID: ${approbationId}, RH Nom: ${rhNom}, Comment: ${commentaire}`);

      const approbation = await this.getById(approbationId);
      console.log(`🟢 [approuverRH] Retrieved approbation:`, approbation);

      if (!approbation || approbation.EtapeCourante !== 'RH') {
        console.error(`❌ [approuverRH] Approbation not at RH stage. EtapeCourante: ${approbation?.EtapeCourante}`);
        throw new Error('Approbation not at RH stage');
      }

      const now = formatDateForSharePoint(new Date().toISOString()) || '';

      // Mettre à jour l'approbation vers l'étape finale (notification employé)
      const updateData = await this.buildSmartPayload({
        ...approbation,
        EtapeCourante: 'Employe',
        Statut: 'Approuvee', // RH est le validateur final !
        DateApprobationRH: now,
        DateModification: now,
        CommentaireRH: commentaire,
        RHNom: rhNom || 'RH Validator'
      });

      console.log(`🟢 [approuverRH] Updating Approbation item with:`, updateData);
      await PnPService.updateListItem(this.LIST_NAME, approbationId, updateData);
      console.log(`✅ [approuverRH] Approbation ${approbationId} updated to Approuvee in Approbations list`);

      // --- SYNC WITH DEMANDES LIST & UPDATE SKILLS ---
      try {
        const { DemandeService } = await import('./DemandeService');
        const { FormationService } = await import('./FormationService');
        const { CompetenceService } = await import('./CompetenceService');

        // 1. Sync back to DemandesFormation list
        if (approbation.DemandeFormationId && approbation.DemandeFormationId > 0) {
          console.log(`🟢 [approuverRH] SYNCING with DemandesFormation - ID: ${approbation.DemandeFormationId}`);
          const syncResult = await DemandeService.updateDemande(approbation.DemandeFormationId, { Status: 'Acceptee' });
          console.log(`✅ [approuverRH] DemandeFormation ${approbation.DemandeFormationId} sync result: ${syncResult}`);
        } else {
          console.warn(`⚠️  [approuverRH] No valid DemandeFormationId to sync. Value: ${approbation.DemandeFormationId}`);
        }

        // 3. Gestion des Récompenses Virtuelles (Expert Budget Logic)
        // L'employé gagne 10% du budget de formation en argent virtuel réutilisable
        if (approbation.EmployeId && approbation.BudgetDemande) {
          const rewardAmount = Math.round(approbation.BudgetDemande * 0.1);
          const employe = await PnPService.getListItem('Employes', approbation.EmployeId);
          if (employe) {
            const currentWallet = employe.BudgetRecompense || 0;
            await PnPService.updateListItem('Employes', approbation.EmployeId, {
              BudgetRecompense: currentWallet + rewardAmount
            });
            console.log(`💰 [Expert Logic] Awarded ${rewardAmount} as virtual reward to ${approbation.EmployeNom}`);
          }
        }

        // --- CONSUMPTION OF DEPARTMENT BUDGET ---
        let dept = '';
        if (approbation.EmployeId) {
          try {
            const employeData = await PnPService.getListItem('Employes', approbation.EmployeId);
            dept = employeData ? employeData.Departement : '';
          } catch (e) {
            console.warn('Could not fetch employee department', e);
          }
        }

        if (dept && approbation.BudgetDemande > 0) {
          const { BudgetService } = await import('./BudgetService');
          await BudgetService.updateSpentBudget(dept, approbation.BudgetDemande);
        }

        // 4. Update employee skill level (optional based on formation)
        if (approbation.FormationId && approbation.FormationId > 0) {
          const formation = await FormationService.getById(approbation.FormationId);
          if (formation) {
            const niveauMap: { [key: string]: number } = {
              'Débutant': 1, 'Intermédiaire': 2, 'Avancé': 3, 'Expert': 4, 'Senior': 5
            };
            const level = niveauMap[formation.Niveau] || 2;
            await CompetenceService.updateEmployeeSkillLevel(
              approbation.EmployeId,
              approbation.FormationTitre,
              formation.Domaine || 'Technique',
              level
            );
          }
        }

        // --- AUTOMATIC ACTIVATION OF CATALOGUE ITEMS (Special Projects) ---
        if (approbation.Projet === 'Module') {
          console.log(`🚀 [approuverRH] Activating new module: ${approbation.FormationTitre}`);
          await FormationService.acceptFormation(approbation.FormationId);
        } else if (approbation.Projet === 'Poste') {
          console.log(`🚀 [approuverRH] Activating new job position: ${approbation.FormationTitre}`);
          const { PosteService } = await import('./PosteService');
          await PosteService.updatePoste(approbation.FormationId, { statut: 'Valide', Actif: true } as any);
        }

      } catch (syncErr) {
        console.warn('⚠️ [approuverRH] RH Sync Warning:', syncErr);
      }

      const updated = await this.getById(approbationId);
      console.log(`✅ [approuverRH] Final approbation state:`, updated);
      return updated;
    } catch (error) {
      console.error(`❌ Error approving RH flow ${approbationId}:`, error);
      return null;
    }
  }

  /**
   * Accepte une approbation à l'étape Admin (Workflow 2: Propositions Catalogue)
   */
  public static async approuverAdmin(approbationId: number, adminNom?: string, commentaire?: string): Promise<IApprobation | null> {
    try {
      const approbation = await this.getById(approbationId);
      if (!approbation || approbation.EtapeCourante !== 'Admin') {
        throw new Error('Approbation not at Admin stage');
      }

      const now = new Date().toISOString().split('.')[0] + 'Z';
      const updateData = await this.buildSmartPayload({
        ...approbation,
        EtapeCourante: 'Employe', // Transition to notify the initiator
        Statut: 'Approuvee',
        DateApprobationAdmin: now,
        DateModification: now,
        CommentaireAdmin: commentaire,
        AdminNom: adminNom
      });

      await PnPService.updateListItem(this.LIST_NAME, approbationId, updateData);

      // --- AUTOMATIC ACTIVATION OF CATALOGUE ITEMS ---
      try {
        // CASE 1: NEW CATALOGUE MODULE
        if (approbation.Projet === 'Module') {
          const { FormationService } = await import('./FormationService');
          await FormationService.acceptFormation(approbation.FormationId);
        }
        // CASE 2: NEW JOB POSITION
        else if (approbation.Projet === 'Poste') {
          const { PosteService } = await import('./PosteService');
          await PosteService.updatePoste(approbation.FormationId, { statut: 'Valide', Actif: true } as any);
        }
      } catch (actErr) {
        console.warn('⚠️ [ApprobationService] Admin Activation Warning:', actErr);
      }

      return await this.getById(approbationId);
    } catch (error) {
      console.error(`❌ Error approving Admin flow ${approbationId}:`, error);
      return null;
    }
  }

  /**
   * Rejette une approbation à l'étape RH (Workflow 1)
   */
  public static async rejeterRH(approbationId: number, rhNom?: string, commentaire?: string): Promise<IApprobation | null> {
    try {
      const approbation = await this.getById(approbationId);
      if (!approbation || approbation.EtapeCourante !== 'RH') {
        throw new Error('Approbation not at RH stage');
      }

      const now = new Date().toISOString().split('.')[0] + 'Z';
      const updateData = await this.buildSmartPayload({
        ...approbation,
        Statut: 'Rejetee',
        DateApprobationRH: now,
        DateModification: now,
        CommentaireRH: commentaire,
        RHNom: rhNom
      });

      await PnPService.updateListItem(this.LIST_NAME, approbationId, updateData);

      // Sync with Demande list
      if (approbation.DemandeFormationId) {
        const { DemandeService } = await import('./DemandeService');
        await DemandeService.updateDemande(approbation.DemandeFormationId, { Status: 'Rejetee' });
      }

      return await this.getById(approbationId);
    } catch (error) {
      console.error(`❌ Error rejecting RH flow ${approbationId}:`, error);
      return null;
    }
  }

  /**
   * Rejette une approbation à l'étape Admin (Workflow 2)
   */
  public static async rejeterAdmin(approbationId: number, adminNom?: string, commentaire?: string): Promise<IApprobation | null> {
    try {
      const approbation = await this.getById(approbationId);
      if (!approbation || approbation.EtapeCourante !== 'Admin') {
        throw new Error('Approbation not at Admin stage');
      }

      const now = new Date().toISOString().split('.')[0] + 'Z';
      const updateData = await this.buildSmartPayload({
        ...approbation,
        Statut: 'Rejetee',
        DateApprobationAdmin: now,
        DateModification: now,
        CommentaireAdmin: commentaire,
        AdminNom: adminNom
      });

      await PnPService.updateListItem(this.LIST_NAME, approbationId, updateData);

      // Sink updates on rejection
      try {
        if (approbation.Projet === 'Module') {
          const { FormationService } = await import('./FormationService');
          await FormationService.rejectFormation(approbation.FormationId);
        } else if (approbation.Projet === 'Poste') {
          const { PosteService } = await import('./PosteService');
          await PosteService.updatePoste(approbation.FormationId, { statut: 'Rejete', Actif: false } as any);
        }
      } catch (err) {
        console.warn('⚠️ [ApprobationService] Admin Rejection Sink Error:', err);
      }

      return await this.getById(approbationId);
    } catch (error) {
      console.error(`❌ Error rejecting Admin flow ${approbationId}:`, error);
      return null;
    }
  }


  /**
   * Récupère les statistiques d'approbations
   */
  public static async getStatistics(): Promise<IApprobationStats> {
    try {
      const items = await this.getAll();

      const stats: IApprobationStats = {
        totalAttente: 0,
        totalapprouvees: 0,
        totalrejetees: 0,
        parEtape: {
          manager: 0,
          rh: 0,
          admin: 0,
          employe: 0
        },
        parPriorite: {
          basse: 0,
          normale: 0,
          haute: 0,
          critique: 0
        }
      };

      items.forEach(item => {
        // Statuts globaux
        if (item.Statut === 'EnAttente') stats.totalAttente++;
        if (item.Statut === 'Approuvee') stats.totalapprouvees++;
        if (item.Statut === 'Rejetee') stats.totalrejetees++;

        // Par étape
        if (item.EtapeCourante === 'Manager') stats.parEtape.manager++;
        if (item.EtapeCourante === 'RH') stats.parEtape.rh++;
        if (item.EtapeCourante === 'Admin') stats.parEtape.admin++;
        if (item.EtapeCourante === 'Employe') stats.parEtape.employe++;

        // Par priorité
        if (item.Priorite === 'Basse') stats.parPriorite.basse++;
        if (item.Priorite === 'Normale') stats.parPriorite.normale++;
        if (item.Priorite === 'Haute') stats.parPriorite.haute++;
        if (item.Priorite === 'Critique') stats.parPriorite.critique++;
      });

      return stats;
    } catch (error) {
      console.error('❌ Error getting approbation statistics:', error);
      return {
        totalAttente: 0,
        totalapprouvees: 0,
        totalrejetees: 0,
        parEtape: { manager: 0, rh: 0, admin: 0, employe: 0 },
        parPriorite: { basse: 0, normale: 0, haute: 0, critique: 0 }
      };
    }
  }

  /**
   * Annule une approbation (uniquement possible par le manager initiateur ou admin)
   */
  public static async annulerApprobation(id: number, commentaire: string): Promise<boolean> {
    try {
      const now = new Date().toISOString().split('.')[0] + 'Z';
      const updateData = await this.buildSmartPayload({
        Statut: 'Rejetee',
        EtapeCourante: 'Manager',
        CommentaireManager: `Annulée par le manager : ${commentaire}`,
        DateModification: now
      });
      await PnPService.updateListItem(this.LIST_NAME, id, updateData);
      return true;
    } catch (error) {
      console.error(`❌ Error cancelling approbation ${id}:`, error);
      return false;
    }
  }

  /**
   * Met à jour une proposition (Editer)
   */
  public static async updateApprobation(id: number, data: Partial<IApprobation>): Promise<boolean> {
    try {
      const spData = await this.buildSmartPayload(data);
      spData.DateModification = new Date().toISOString().split('.')[0] + 'Z';
      await PnPService.updateListItem(this.LIST_NAME, id, spData);
      return true;
    } catch (error) {
      console.error(`❌ Error updating approbation ${id}:`, error);
      return false;
    }
  }

  /**
   * Auto-réparation des incohérences de statut entre Approbations et DemandesFormation
   * (Self-healing logic pour garantir l'intégrité des données)
   */
  public static async repairInconsistencies(): Promise<number> {
    try {
      console.log('🛡️ [ApprobationService] Starting status self-repair check...');

      const [approbations, allDemandes] = await Promise.all([
        this.getAll(),
        (await import('./DemandeService')).DemandeService.getAll()
      ]);

      const finishedApps = approbations.filter(a => a.Statut === 'Approuvee' || a.Statut === 'Rejetee');
      let repairCount = 0;

      for (const app of finishedApps) {
        let linkedDemande = null;

        if (app.DemandeFormationId && app.DemandeFormationId > 0) {
          linkedDemande = allDemandes.find(d => d.Id === app.DemandeFormationId);
        }

        // TENTATIVE DE RÉCUPÉRATION D'ORPHELINS (Par titre si ID manquant)
        if (!linkedDemande) {
          // On cherche une demande par Titre: "${Formation} - ${Employe}" matchant l'Approbation
          linkedDemande = allDemandes.find(d => {
            const titleMatch = d.Title && app.Title &&
              (app.Title.includes(d.FormationTitre || '') && app.Title.includes(d.EmployeNom || ''));
            return titleMatch && d.Status === 'Soumise'; // Seulement s'il est encore au premier stade
          });
        }

        if (!linkedDemande) continue;

        const expectedStatus = app.Statut === 'Approuvee' ? 'Acceptee' : 'Rejetee';

        // Si le statut de la demande ne correspond pas à la décision finale de l'approbation
        if (linkedDemande.Status !== expectedStatus) {
          console.warn(`🔄 [Repairing] Correcting status for "${linkedDemande.FormationTitre}" (#${linkedDemande.Id}). Expected: ${expectedStatus}`);
          const { DemandeService } = await import('./DemandeService');
          await DemandeService.updateDemande(linkedDemande.Id!, { Status: expectedStatus as any });
          repairCount++;
        }
      }

      if (repairCount > 0) console.log(`✅ [Self-Healing] Repaired ${repairCount} inconsistencies (including orphans)`);
      return repairCount;
    } catch (error) {
      console.error('❌ [Self-Healing] Error during repair:', error);
      return 0;
    }
  }
  /**
   * Récupère l'approbation associée à une formation spécifique (Utile pour retrouver le manager proposant)
   */
  public static async getApprobationByFormationId(formationId: number): Promise<IApprobation | null> {
    try {
      // Rechercher par FormationId
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        filter: `FormationId eq ${formationId}`
      });
      if (items.length > 0) {
        return this.mapToIApprobation(items[0]);
      }
      return null;
    } catch (error) {
      console.error(`❌ Error fetching approbation for formation ${formationId}:`, error);
      return null;
    }
  }

  /**
   * Supprime une approbation
   */
  public static async delete(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error) {
      console.error(`❌ Error deleting approbation ${id}:`, error);
      throw error;
    }
  }
}
