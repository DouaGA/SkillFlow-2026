/**
 * PnPService - Service centralisé pour SPFx + PnP JS v4.x
 * Structure optimisée pour SPFx 1.20.0
 */

import { WebPartContext } from '@microsoft/sp-webpart-base';
import { spfi, SPFI, SPFx } from '@pnp/sp';
import '@pnp/sp/webs';
import '@pnp/sp/lists';
import '@pnp/sp/items';
import '@pnp/sp/fields';
import '@pnp/sp/site-users/web';
import '@pnp/sp/site-groups/web';
import '@pnp/sp/profiles';
import '@pnp/sp/files';
import '@pnp/sp/folders';

interface IPnPServiceConfig {
  enableDebug?: boolean;
  timeout?: number;
  retryAttempts?: number;
}

export class PnPService {
  private static sp: SPFI | null = null;
  private static initializationState: 'none' | 'initializing' | 'done' = 'none';
  private static initPromise: Promise<void> | null = null;
  private static config: IPnPServiceConfig = {
    enableDebug: true,
    timeout: 30000,
    retryAttempts: 3
  };

  /**
   * Initialise PnP avec le contexte SPFx
   */
  public static async init(ctx: WebPartContext, config?: Partial<IPnPServiceConfig>): Promise<void> {
    if (this.initializationState === 'done' && this.sp) {
      this.log('⚠️ PnPService déjà initialisé');
      return;
    }

    // Eviter les doubles initialisations en cours
    if (this.initializationState === 'initializing') {
      this.log('⏳ Initialisation déjà en cours, attente du résultat...');
      return this.initPromise!;
    }

    this.initializationState = 'initializing';
    this.initPromise = (async () => {
      // Fail-safe: si l'init prend plus de 8 secondes, on considère qu'on est en mode "dégradé"
      const timeoutPromise = new Promise((resolve, reject) =>
        setTimeout(() => reject(new Error('PnPService initialization timeout (8s)')), 8000)
      );

      try {
        if (config) {
          this.config = { ...this.config, ...config };
        }
        await Promise.race([
          this.performInit(ctx),
          timeoutPromise
        ]);
        this.initializationState = 'done';
        console.log('[PnPService] ✅ Initialization completed (Strong)');
      } catch (error: any) {
        console.error('❌ [PnPService] Fatal initialization error:', error.message || error);
        this.initializationState = 'none'; // Reset state on fatal failure
      }
    })();

    return this.initPromise;
  }

  private static async performInit(ctx: WebPartContext): Promise<void> {
    if (!ctx) throw new Error('Contexte SPFx manquant');

    try {
      const siteUrl = ctx.pageContext.web.absoluteUrl;
      const isLocal = siteUrl.indexOf('localhost') > -1 || siteUrl.indexOf('temp/workbench') > -1;

      if (isLocal) {
        console.log('[PnPService] 🏠 Local Workbench - Using hardcoded SkillFlow URL');
        // Ensure absolute URL with trailing slash if needed
        const hardcodedUrl = 'https://yml6b.sharepoint.com/sites/SkillFlow';
        this.sp = spfi(hardcodedUrl).using(SPFx(ctx));
      } else {
        console.log('[PnPService] 🌐 Real SharePoint Site - Using context URL:', siteUrl);
        this.sp = spfi(siteUrl).using(SPFx(ctx));
      }

      if (!this.sp) throw new Error('Failed to create SPFI instance');
      console.log('[PnPService] 🚀 SPFI instance created successfully');
    } catch (err) {
      console.error('[PnPService] ❌ performInit failed:', err);
      throw err;
    }
  }

  public static async getCurrentUser(): Promise<any> {
    await this.validateInitialized('getCurrentUser');
    const sp = this.sp;
    if (!sp) throw new Error('SP instance missing');
    return await sp.web.currentUser();
  }

  public static async searchUserByEmail(email: string): Promise<any> {
    try {
      await this.validateInitialized('searchUserByEmail');
      return await this.sp!.web.siteUsers.getByEmail(email)();
    } catch (error) {
      return null;
    }
  }

  public static async getListItems(
    listTitle: string,
    select?: string[],
    filter?: string,
    top?: number
  ): Promise<any[]> {
    await this.validateInitialized('getListItems');
    let query = this.sp!.web.lists.getByTitle(listTitle).items;

    if (select && select.length > 0) query = query.select(...select);
    if (filter) query = query.filter(filter);
    if (top) query = query.top(top);

    return await query();
  }

  public static async getListItemById(listTitle: string, itemId: number, select?: string[], expand?: string[]): Promise<any> {
    if (!itemId || itemId <= 0) {
      console.warn(`⚠️ [PnPService] getListItemById called with invalid ID: ${itemId} for list ${listTitle}. Returning null.`);
      return null;
    }
    await this.validateInitialized('getListItemById');
    let query = this.sp!.web.lists.getByTitle(listTitle).items.getById(itemId);
    if (select && select.length > 0) query = query.select(...select);
    if (expand && expand.length > 0) query = query.expand(...expand);
    return await query();
  }

  /**
   * Alias pour getListItemById (rétrocompatibilité)
   */
  public static async getListItem<T = any>(listTitle: string, itemId: number, select?: string[], expand?: string[]): Promise<T> {
    return await this.getListItemById(listTitle, itemId, select, expand);
  }

  public static async queryList<T = any>(
    listTitle: string,
    options: {
      select?: string[];
      expand?: string[];
      filter?: string;
      orderBy?: string;
      ascending?: boolean;
      top?: number;
      skip?: number;
    }
  ): Promise<T[]> {
    try {
      await this.validateInitialized('queryList');

      this.log(`📍 [queryList] Querying "${listTitle}": ${options.filter ? 'filter=' + options.filter : 'all items'}`);

      // Verify list exists before querying
      const exists = await this.listExists(listTitle);
      if (!exists) {
        this.log(`⚠️ [queryList] List "${listTitle}" does not exist. Returning empty array.`);
        return [];
      }

      let query = this.sp!.web.lists.getByTitle(listTitle).items;

      if (options.select) query = query.select(...options.select);
      if (options.expand) query = query.expand(...options.expand);
      if (options.filter) query = query.filter(options.filter);
      if (options.orderBy) query = query.orderBy(options.orderBy, options.ascending !== false);
      if (options.top) query = query.top(options.top);
      if (options.skip) query = query.skip(options.skip);

      const results = await query();
      this.log(`✅ [queryList] "${listTitle}" returned ${results?.length || 0} items`);
      return results || [];
    } catch (error: any) {
      if (error && error.data && error.data["odata.error"]) {
        const odataError = error.data["odata.error"];
        this.logError(`❌ [queryList] OData Error in "${listTitle}": ${odataError.message.value}`, odataError);
      } else {
        this.logError(`❌ Error querying list "${listTitle}"`, error);
      }
      throw error;
    }
  }

  public static async createListItem<T = any>(listTitle: string, itemData: any): Promise<T> {
    try {
      await this.validateInitialized('createListItem');
      const sp = this.sp;

      if (!sp) {
        throw new Error(`Instance PnP non disponible pour la création dans "${listTitle}". Veuillez rafraîchir la page.`);
      }

      console.log(`[PnPService] 📤 Creating item in "${listTitle}":`, JSON.stringify(itemData, null, 2));

      // Accès sécurisé
      const result = await sp.web.lists.getByTitle(listTitle).items.add(itemData);
      return (result.data || result) as T;
    } catch (error: any) {
      if (error && error.data && error.data["odata.error"]) {
        const odataError = error.data["odata.error"];
        const message = odataError.message ? odataError.message.value : "Unknown OData error";
        console.error(`❌ [PnPService] createListItem OData ERROR in "${listTitle}":`, message, odataError);
      } else {
        this.logError(`❌ Error creating item in list "${listTitle}"`, error);
      }
      throw error;
    }
  }

  public static async updateListItem(listTitle: string, itemId: number, itemData: any): Promise<void> {
    try {
      await this.validateInitialized('updateListItem');
      await this.sp!.web.lists.getByTitle(listTitle).items.getById(itemId).update(itemData);
    } catch (error) {
      this.logError(`❌ Error updating item ${itemId} in list "${listTitle}"`, error);
      throw error;
    }
  }

  /**
   * Mise à jour avec vérification - retourne les données après la mise à jour
   */
  public static async updateListItemAndVerify<T = any>(listTitle: string, itemId: number, itemData: any): Promise<T> {
    try {
      await this.validateInitialized('updateListItemAndVerify');
      console.log(`[PnPService] Updating item ${itemId} in list "${listTitle}"`, itemData);
      await this.sp!.web.lists.getByTitle(listTitle).items.getById(itemId).update(itemData);

      // Vérifier que les données ont été mises à jour en les relisant
      const updated = await this.sp!.web.lists.getByTitle(listTitle).items.getById(itemId)();
      console.log(`[PnPService] Item ${itemId} verified:`, updated);
      return updated as T;
    } catch (error) {
      this.logError(`❌ Error updating/verifying item ${itemId} in list "${listTitle}"`, error);
      throw error;
    }
  }

  public static async deleteListItem(listTitle: string, itemId: number): Promise<void> {
    try {
      await this.validateInitialized('deleteListItem');
      await this.sp!.web.lists.getByTitle(listTitle).items.getById(itemId).delete();
    } catch (error) {
      this.logError(`❌ Error deleting item ${itemId} in list "${listTitle}"`, error);
      throw error;
    }
  }

  public static async listExists(listTitle: string): Promise<boolean> {
    try {
      await this.validateInitialized('listExists');
      await this.sp!.web.lists.getByTitle(listTitle).select('Title')();
      return true;
    } catch {
      return false;
    }
  }

  public static async getListItemCount(listTitle: string): Promise<number> {
    await this.validateInitialized('getListItemCount');
    const items = await this.sp!.web.lists.getByTitle(listTitle).items.select('Id').top(1)();
    return items.length;
  }

  // ==========================================
  // NOUVELLES FONCTIONS GESTION DES UTILISATEURS
  // ==========================================

  /**
   * Vérifie si l'utilisateur courant est dans le groupe des "Propriétaires de SkillFlow" (Admins)
   */
  public static async checkUserIsAdmin(): Promise<boolean> {
    await this.validateInitialized('checkUserIsAdmin');
    try {
      const currentUser = await this.sp!.web.currentUser();
      const groups = await this.sp!.web.siteUsers.getById(currentUser.Id).groups();
      return groups.some((g: any) => g.Title === "Propriétaires de SkillFlow" || g.Title.toLowerCase().includes("owner") || g.Title.toLowerCase().includes("propriétaire"));
    } catch (error) {
      this.logError(`❌ Error verifying admin role`, error);
      return false;
    }
  }

  /**
   * Retourne la liste des groupes SharePoint du site
   */
  public static async getSiteGroups(): Promise<any[]> {
    await this.validateInitialized('getSiteGroups');
    try {
      // Filtrer les groupes pertinents
      const groups = await this.sp!.web.siteGroups();
      return groups;
    } catch (error) {
      this.logError(`❌ Error fetching site groups`, error);
      return [];
    }
  }

  /**
   * Retourne les membres d'un groupe spécifique
   */
  public static async getUsersByGroup(groupId: number): Promise<any[]> {
    await this.validateInitialized('getUsersByGroup');
    try {
      const users = await this.sp!.web.siteGroups.getById(groupId).users();
      return users;
    } catch (error) {
      this.logError(`❌ Error fetching users for group ${groupId}`, error);
      return [];
    }
  }

  /**
   * Recherche des utilisateurs par nom ou email (Search Center)
   */
  public static async searchSiteUsers(searchTerm: string): Promise<any[]> {
    await this.validateInitialized('searchSiteUsers');
    try {
      // Recherche basique dans les siteUsers (Dans un vrai cas on utilise sp.search)
      let query = this.sp!.web.siteUsers;
      if (searchTerm) {
        query = query.filter(`substringof('${searchTerm}', Title) or substringof('${searchTerm}', Email)`);
      }
      const users = await query();
      return users;
    } catch (error) {
      this.logError(`❌ Error searching for site users: ${searchTerm}`, error);
      return [];
    }
  }

  /**
   * Ajoute un utilisateur à un groupe
   */
  public static async addUserToGroup(userLoginName: string, groupId: number): Promise<void> {
    await this.validateInitialized('addUserToGroup');
    try {
      await this.sp!.web.siteGroups.getById(groupId).users.add(userLoginName);
      this.log(`✅ User ${userLoginName} added to group ${groupId}`);
    } catch (error) {
      this.logError(`❌ Error adding user to group ${groupId}`, error);
      throw error;
    }
  }

  /**
   * Supprime un utilisateur d'un groupe
   */
  public static async removeUserFromGroup(userId: number, groupId: number): Promise<void> {
    await this.validateInitialized('removeUserFromGroup');
    try {
      await this.sp!.web.siteGroups.getById(groupId).users.removeById(userId);
      this.log(`✅ User ${userId} removed from group ${groupId}`);
    } catch (error) {
      this.logError(`❌ Error removing user ${userId} from group ${groupId}`, error);
      throw error;
    }
  }

  public static async createListIfNotExists(
    listTitle: string,
    description: string = '',
    baseTemplate: number = 100
  ): Promise<void> {
    if (await this.listExists(listTitle)) return;
    await this.sp!.web.lists.add(listTitle, description, baseTemplate);
  }

  /**
   * Récupère les noms internes de tous les champs d'une liste (Batch check)
   */
  public static async getListFields(listTitle: string): Promise<string[]> {
    await this.validateInitialized('getListFields');
    try {
      const fields = await this.sp!.web.lists.getByTitle(listTitle).fields.select('InternalName')();
      return fields.map(f => f.InternalName);
    } catch (error) {
      console.warn(`⚠️ Erreur lors de la récupération des champs de "${listTitle}":`, error);
      return [];
    }
  }

  public static async addFieldToList(
    listTitle: string,
    fieldName: string,
    fieldType: 'text' | 'number' | 'datetime' | 'boolean' | 'choice' | 'multiline' | string,
    required: boolean = false,
    options?: string[],
    existingFields?: string[] // Optionnel: pour éviter un appel réseau si on a déjà la liste
  ): Promise<void> {
    await this.validateInitialized('addFieldToList');
    const list = this.sp!.web.lists.getByTitle(listTitle);

    // Si on a les champs existants, on vérifie localement (insensible à la casse)
    if (existingFields) {
      const fieldExists = existingFields.some(f => f.toLowerCase() === fieldName.toLowerCase());
      if (fieldExists) return;
    }

    // Sinon on tente de vérifier via API (fallback)
    if (!existingFields) {
      try {
        await list.fields.getByInternalNameOrTitle(fieldName)();
        return;
      } catch { }
    }

    console.log(`➕ [PnPService] Adding field ${fieldName} (${fieldType}) to ${listTitle}`);

    try {
      // Small pause to prevent 500/Concurrency errors on SharePoint Online
      await new Promise(resolve => setTimeout(resolve, 150));

      switch (fieldType) {
        case 'text': await list.fields.addText(fieldName, { Required: required }); break;
        case 'number': await list.fields.addNumber(fieldName, { Required: required }); break;
        case 'datetime': await list.fields.addDateTime(fieldName, { Required: required }); break;
        case 'boolean': await list.fields.addBoolean(fieldName); break;
        case 'choice': await list.fields.addChoice(fieldName, { Required: required, Choices: options && options.length > 0 ? options : ['Default'] }); break;
        case 'multiline': await list.fields.addMultilineText(fieldName, { Required: required }); break;
        case 'image':
        case 'thumbnail':
          await list.fields.createFieldAsXml(
            `<Field Type="Thumbnail" Name="${fieldName}" DisplayName="${fieldName}" />`
          );
          break;
        default:
          await list.fields.addText(fieldName, { Required: required });
          break;
      }
    } catch (error: any) {
      const errorMsg = error?.data?.['odata.error']?.message?.value || error?.message || "";
      if (error?.status === 409 || errorMsg.includes('already exists') || errorMsg.includes('Conflict') || errorMsg.includes('Exception from HRESULT: 0x8007047E')) {
        console.warn(`[PnPService] Field "${fieldName}" already exists or transient SP error in "${listTitle}" (ignoring)`);
      } else {
        console.error(`[PnPService] Error adding field "${fieldName}" to "${listTitle}":`, error);
        // We don't throw here to allow other fields to be created
      }
    }
  }

  /**
   * Ajoute un champ Lookup (rechercher) vers une autre liste
   */
  public static async addLookupFieldToList(
    listTitle: string,
    fieldName: string,
    lookupListTitle: string,
    lookupFieldName: string = 'Title',
    required: boolean = false
  ): Promise<void> {
    await this.validateInitialized('addLookupFieldToList');
    const list = this.sp!.web.lists.getByTitle(listTitle);

    try {
      await list.fields.getByInternalNameOrTitle(fieldName)();
      return;
    } catch { }

    try {
      // Small pause
      await new Promise(resolve => setTimeout(resolve, 300));

      const targetList = await this.sp!.web.lists.getByTitle(lookupListTitle).select('Id')();
      await list.fields.addLookup(fieldName, {
        LookupListId: targetList.Id,
        LookupFieldName: lookupFieldName,
        Required: required
      });
      console.log(`➕ [PnPService] Added Lookup field ${fieldName} (to ${lookupListTitle}) to ${listTitle}`);
    } catch (error: any) {
      const errorMsg = error?.data?.['odata.error']?.message?.value || error?.message || "";
      if (error?.status === 409 || errorMsg.includes('already exists')) {
        console.warn(`[PnPService] Lookup field "${fieldName}" already exists in "${listTitle}" (ignoring 409)`);
      } else {
        console.error(`❌ [PnPService] Error adding lookup field ${fieldName}:`, error);
        // We don't throw here to allow other steps to continue
      }
    }
  }

  // ==========================================
  // FILE UPLOAD - Certificats PDF
  // ==========================================

  /**
   * Upload un fichier dans une bibliothèque de documents SharePoint
   * @param libraryName - Nom de la bibliothèque (ex: 'CertificatsPDF')
   * @param fileName - Nom du fichier (ex: 'CERT-2026-001.pdf')
   * @param fileContent - Contenu du fichier (ArrayBuffer ou Blob)
   * @param folderPath - Sous-dossier optionnel (ex: '2026/Avril')
   * @returns URL du fichier uploadé
   */
  public static async uploadFileToLibrary(
    libraryName: string,
    fileName: string,
    fileContent: ArrayBuffer,
    folderPath?: string
  ): Promise<string> {
    await this.validateInitialized('uploadFileToLibrary');
    try {
      // Obtenir le chemin relatif au serveur de la bibliothèque
      const rootFolderInfo = await this.sp!.web.lists.getByTitle(libraryName).rootFolder.select('ServerRelativeUrl')();
      const rootFolderUrl = rootFolderInfo.ServerRelativeUrl;

      // Construire le chemin complet du dossier cible
      const targetFolderUrl = folderPath
        ? `${rootFolderUrl}/${folderPath}`
        : rootFolderUrl;

      console.log(`📤 [PnPService] Uploading "${fileName}" to "${targetFolderUrl}"...`);

      // S'assurer que le dossier existe si c'est un sous-dossier
      if (folderPath) {
        await this.ensureFolderExists(targetFolderUrl);
      }

      // Upload avec PnP (supporte jusqu'à 250 Mo via chunked upload)
      const folder = this.sp!.web.getFolderByServerRelativePath(targetFolderUrl);
      const result: any = await folder.files.addUsingPath(fileName, fileContent, { Overwrite: true });

      // Construire l'URL absolue/relative finale du fichier
      let siteUrl = 'https://yml6b.sharepoint.com/sites/SkillFlow';
      try {
        const webInfo = await this.sp!.web.select('Url')();
        if (webInfo?.Url) siteUrl = webInfo.Url;
      } catch { /* use default */ }

      // Assurer que le siteUrl commence par l'origin correct
      const cleanSiteUrl = siteUrl.endsWith('/') ? siteUrl.slice(0, -1) : siteUrl;
      const urlObj = new URL(cleanSiteUrl);
      const hostUrl = urlObj.origin;

      const serverRelUrl = result?.data?.ServerRelativeUrl || result?.ServerRelativeUrl || `${targetFolderUrl}/${fileName}`;
      const fileUrl = serverRelUrl.startsWith('http') ? serverRelUrl : `${hostUrl}${serverRelUrl}`;
      console.log(`✅ [PnPService] File uploaded: ${fileUrl}`);

      return fileUrl;
    } catch (error: any) {
      console.error(`❌ [PnPService] Upload error:`, error);
      throw error;
    }
  }

  /**
   * S'assure qu'un dossier existe dans une bibliothèque, le crée si nécessaire
   */
  public static async ensureFolderExists(folderPath: string): Promise<void> {
    await this.validateInitialized('ensureFolderExists');
    try {
      await this.sp!.web.folders.addUsingPath(folderPath, true);
    } catch (error: any) {
      // Ignorer l'erreur si le dossier existe déjà
      const msg = error?.message || '';
      if (!msg.includes('already exists') && !msg.includes('0x800700b7')) {
        console.warn(`⚠️ [PnPService] Could not create folder "${folderPath}":`, msg);
      }
    }
  }

  private static async validateInitialized(methodName: string): Promise<void> {
    // 1. Déjà prêt ?
    if (this.initializationState === 'done' && this.sp) {
      return;
    }

    this.log(`🔍 [${methodName}] Validation de l'état: ${this.initializationState}`);

    // 2. En cours d'initialisation ?
    if (this.initializationState === 'initializing' && this.initPromise) {
      this.log(`⏳ [${methodName}] Initialisation en cours, attente...`);
      await this.initPromise;
      if (this.sp) return;
    }

    // 3. Pas encore commencé (none) ?
    if (this.initializationState === 'none') {
      this.log(`⏳ [${methodName}] Pas encore initialisé. Tentative de récupération d'état...`);
      // On attend un peu que le SharePointProvider lance l'init
      for (let i = 0; i < 6; i++) {
        await new Promise(resolve => setTimeout(resolve, 800));
        // Cast to any to bypass static type guard since another async call can change it
        const currentState = (this as any).initializationState;
        if (currentState === 'done' && this.sp) return;
        if (currentState === 'initializing' && this.initPromise) {
          await this.initPromise;
          if (this.sp) return;
        }
      }
    }

    // 4. Échec final
    if (!this.sp) {
      const state = this.initializationState;
      throw new Error(`❌ [PnPService] Non prêt pour ${methodName} (État: ${state}). L'instance SP est absente.`);
    }
  }

  private static log(message: string): void {
    if (this.config.enableDebug) console.log(`[PnPService] ${message}`);
  }

  private static logError(context: string, error: unknown): void {
    console.error(`[PnPService] ❌ ${context}`, error);
  }


  public static isInitialized(): boolean { return this.initializationState === 'done'; }
  public static getSP(): SPFI | null { return this.sp; }

  /**
   * Télécharge un fichier dans une bibliothèque SharePoint
   */
  public static async uploadFile(libraryTitle: string, fileName: string, file: File | Blob): Promise<string> {
    await this.validateInitialized('uploadFile');
    try {
      // Sécurité : Vérifier l'existence de la bibliothèque, sinon la créer (101 = Bibliothèque de docs)
      if (!(await this.listExists(libraryTitle))) {
        await this.createListIfNotExists(libraryTitle, 'Stockage des certificats', 101);
      }

      // En v4, addChunked avec l'option overwrite: true est la méthode la plus robuste
      const result = await this.sp!.web.lists.getByTitle(libraryTitle).rootFolder.files.addChunked(fileName, file, { Overwrite: true });
      console.log(`✅ [PnPService] Fichier "${fileName}" uploadé avec succès dans "${libraryTitle}"`);
      return result.ServerRelativeUrl;
    } catch (error) {
      console.error(`❌ [PnPService] Erreur lors de l'upload du fichier "${fileName}":`, error);
      throw error;
    }
  }
}
