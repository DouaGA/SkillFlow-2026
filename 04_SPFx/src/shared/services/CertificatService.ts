/**
 * CertificatService - Gère les certificats et validations (CRUD)
 * Liste SharePoint: Certifications (attention: pas 'Certificats')
 */

import { PnPService } from './PnPService';
import { safeParseDate } from './SessionService';

export interface ICertificat {
  Id?: number;
  Title: string;
  FormationTitle: string;  // mapped from FormationId or Title
  EmployeId: number;
  EmployeNom: string;
  EmployeEmail: string;
  OrganismeEmetteur: string;
  DateObtention: string;   // maps to IssueDate
  DateExpiration?: string; // maps to ExpiryDate
  LienCertificat?: string; // maps to CertificateFile
  NumeroCertificat?: string; // maps to CertificateNumber
  ConfianceIA?: number;
  Verifie: boolean;
  Competences?: string;
  Statut: 'Approuve' | 'En_Attente_Validation' | 'Rejete' | 'Expire'; // maps to Status
}

export class CertificatService {
  // ⚠️ CRITICAL: La liste réelle sur SharePoint s'appelle 'Certifications' (avec 2 items)
  // La liste 'Certificats' existe mais est vide (0 items) - ne pas l'utiliser
  private static readonly LIST_NAME = 'Certifications';

  private static safeString(val: any): string {
    if (val === null || val === undefined) return '';
    if (typeof val === 'string') return val.trim();
    // Gestion des champs URL SharePoint (objets {Url, Description})
    if (typeof val === 'object' && val.Url) return String(val.Url).trim();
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
   * Formate une date pour SharePoint (ISO 8601 sans millisecondes)
   * Supporte les formats FR (JJ/MM/AAAA, JJ-MM-AAAA) et ISO
   */
  private static formatDateForSP(dateStr: string): string | null {
    if (!dateStr) return null;
    const cleanStr = String(dateStr).trim();
    if (!cleanStr || cleanStr === 'Inconnu') return null;

    try {
      const cleanDate = safeParseDate(cleanStr);
      if (!cleanDate) return null;
      return `${cleanDate}T00:00:00`;
    } catch (e) {
      console.warn(`[CertificatService] ❌ Erreur formatage date: "${cleanStr}"`, e);
      return null;
    }
  }

  /**
   * Initialise la liste des certificats
   */
  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(
        this.LIST_NAME,
        'Certificats et formations professionnelles'
      );

      // Colonnes réelles de la liste SharePoint 'Certifications'
      const fieldsToAdd = [
        { name: 'EmployeId', type: 'number' },
        { name: 'EmployeNom', type: 'text' },
        { name: 'EmployeEmail', type: 'text' },
        { name: 'Organisme', type: 'text' },        // colonne SP réelle (non 'OrganismeEmetteur')
        { name: 'DateObtention', type: 'datetime' },
        { name: 'DateExpiration', type: 'datetime' },
        { name: 'Fichier', type: 'text' },           // colonne SP réelle (non 'LienCertificat')
        { name: 'Valide', type: 'boolean' },         // colonne SP réelle (non 'Verifie')
        { name: 'ConfianceIA', type: 'number' },
        // Champs additionnels pour compatibilité ascendante
        { name: 'FormationId', type: 'number' },
        { name: 'FormationTitle', type: 'text' },
        { name: 'Statut', type: 'choice' },
        { name: 'Competences', type: 'text' }
      ];

      for (const field of fieldsToAdd) {
        await PnPService.addFieldToList(this.LIST_NAME, field.name, field.type, false);
      }

      console.log('✅ Certificats list initialized');
    } catch (error) {
      console.error('❌ Error initializing certificats list:', error);
      throw error;
    }
  }

  // DTO: maps SP columns → frontend interface
  // Colonnes SP réelles: Organisme, Fichier, Valide, ConfianceIA, DateObtention, DateExpiration
  private static mapToCertificat(item: any): ICertificat & { FormateurId?: number } {
    if (!item || typeof item !== 'object') {
      return {
        Id: 0,
        Title: '',
        FormationTitle: '',
        EmployeId: 0,
        EmployeNom: '',
        EmployeEmail: '',
        OrganismeEmetteur: '',
        DateObtention: '',
        Verifie: false,
        Statut: 'En_Attente_Validation'
      };
    }

    // Map Valide (bool SP) + Statut → Statut (frontend enum)
    const spStatut = this.safeString(item.Statut || item.Status);
    const valide = item.Valide === true || item.Verifie === true;

    let statut: ICertificat['Statut'];
    const s = spStatut.toLowerCase();
    if (s === 'rejete' || s === 'rejected') {
      statut = 'Rejete';
    } else if (s === 'expire' || s === 'expired') {
      statut = 'Expire';
    } else if (s === 'approuve' || s === 'issued' || s === 'generated' || valide) {
      statut = 'Approuve';
    } else {
      statut = 'En_Attente_Validation';
    }

    return {
      Id: this.safeNumber(item.Id),
      Title: this.safeString(item.Title),
      FormationTitle: this.safeString(item.FormationTitle || item.Title),
      EmployeId: this.safeNumber(item.EmployeIdId || item.EmployeId),
      FormateurId: this.safeNumber(item.FormateurId || item.TrainerId),
      EmployeNom: this.safeString(item.EmployeNom),
      EmployeEmail: this.safeString(item.EmployeEmail),
      OrganismeEmetteur: this.safeString(item.Organisme || item.OrganismeEmetteur),
      DateObtention: safeParseDate(item.DateObtention || item.IssueDate) || '',
      DateExpiration: safeParseDate(item.DateExpiration || item.ExpiryDate) || '',
      LienCertificat: this.safeString(item.Fichier || item.LienCertificat || item.CertificateFile),
      NumeroCertificat: this.safeString(item.NumeroCertificat || item.CertificateNumber),
      ConfianceIA: this.safeNumber(item.ConfianceIA),
      Verifie: valide,
      Competences: this.safeString(item.Competences) || '[]',
      Statut: statut
    };
  }

  private static mapToSPItem(cert: Partial<ICertificat & { FormateurId?: number }>): any {
    const data: any = {};

    // 1. Titre (Texte simple)
    if (cert.Title) data.Title = cert.Title;

    // 2. EmployeId (Gestion résiliente Lookup)
    if (cert.EmployeId !== undefined) {
      data.EmployeIdId = cert.EmployeId;
    }

    // 2. Champ URL (Lien vers le fichier)
    if (cert.LienCertificat) {
      data.Fichier = {
        Url: cert.LienCertificat,
        Description: cert.Title || "Certificat"
      };

      // Champ IMAGE (Rendu visuel premium dans SharePoint)
      data.ApercuCertificat = JSON.stringify({
        serverRelativeUrl: cert.LienCertificat,
        fileName: cert.Title ? `${cert.Title}.png` : "certificat.png"
      });
    }

    // 4. Champs Texte et Dates
    if (cert.EmployeNom) data.EmployeNom = cert.EmployeNom;
    if (cert.EmployeEmail) data.EmployeEmail = cert.EmployeEmail;
    if (cert.OrganismeEmetteur) data.Organisme = cert.OrganismeEmetteur;
    if (cert.FormationTitle) data.FormationTitle = cert.FormationTitle;

    if (cert.DateObtention) {
      const formatted = this.formatDateForSP(cert.DateObtention);
      if (formatted) data.DateObtention = formatted;
    }

    if (cert.DateExpiration) {
      const formatted = this.formatDateForSP(cert.DateExpiration);
      if (formatted) data.DateExpiration = formatted;
    }

    // 5. Champs numériques et de statut
    if (cert.ConfianceIA !== undefined) data.ConfianceIA = cert.ConfianceIA;
    if (cert.Statut) data.Statut = cert.Statut;

    return data;
  }

  // ────────────── CERTIFICATS CRUD ──────────────

  /**
   * Récupère tous les certificats d'un employé
   */
  public static async getCertificatsByEmploye(employeId: number, employeEmail?: string, employeNom?: string): Promise<ICertificat[]> {
    try {
      console.log(`🔍 [CertificatService] Loading certificats for ID: ${employeId}, Email: ${employeEmail}`);

      // La liste 'Certifications' contient EmployeId et EmployeEmail
      // On récupère tout et on filtre côté client pour plus de robustesse
      // On récupère tout sans tri OData pour éviter les erreurs de noms de colonnes internes
      const items = await PnPService.queryList<any>(this.LIST_NAME, {});

      console.log(`📊 [CertificatService] Total raw items from SharePoint: ${items.length}`);
      const userEmailLower = (employeEmail || '').toLowerCase().trim();
      const userNameLower = (employeNom || '').toLowerCase().trim();
      console.log(`🔍 [CertificatService] Searching for: Name="${userNameLower}", Email="${userEmailLower}", ID=${employeId}`);

      const mapped = items.map(item => this.mapToCertificat(item));

      const filtered = mapped.filter((c: ICertificat) => {
        const certEmailLower = (c.EmployeEmail || '').toLowerCase().trim();
        const certNomLower = (c.EmployeNom || '').toLowerCase().trim();
        const certTitleLower = (c.Title || '').toLowerCase().trim();

        console.log(`🧐 [CertificatService] Checking cert: "${c.Title}" | Nom: "${c.EmployeNom}" | Email: "${c.EmployeEmail}" | ID: ${c.EmployeId}`);

        // 1. Match par NOM
        if (userNameLower && (certNomLower.includes(userNameLower) || userNameLower.includes(certNomLower))) {
          console.log(`   ✅ MATCH FOUND by Name!`);
          return true;
        }

        // 2. Match par TITRE
        if (userNameLower && certTitleLower.includes(userNameLower)) {
          console.log(`   ✅ MATCH FOUND by Title!`);
          return true;
        }

        // 3. Match par ID
        if (employeId && employeId > 0 && c.EmployeId === employeId) {
          console.log(`   ✅ MATCH FOUND by ID!`);
          return true;
        }

        // 4. Match par EMAIL
        if (userEmailLower && certEmailLower === userEmailLower) {
          console.log(`   ✅ MATCH FOUND by Email!`);
          return true;
        }

        return false;
      })
        .filter(c => c.Statut !== 'Rejete');

      console.log(`🎯 [CertificatService] Final filtered count: ${filtered.length}`);
      return filtered;
    } catch (error) {
      console.error(`❌ Error getting certificats for employe:`, error);
      return [];
    }
  }

  /**
   * Récupère tous les certificats valides
   */
  public static async getValidCertificats(): Promise<ICertificat[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {});
      return items
        .map(item => this.mapToCertificat(item))
        .filter((c: ICertificat) => c.Statut === 'Approuve' && c.Verifie);
    } catch (error) {
      console.error('❌ Error getting valid certificats:', error);
      return [];
    }
  }

  /**
   * Récupère un certificat par ID
   */
  public static async getCertificatById(certificatId: number): Promise<ICertificat | null> {
    try {
      const item = await PnPService.getListItem<any>(this.LIST_NAME, certificatId);
      return item ? this.mapToCertificat(item) : null;
    } catch (error) {
      console.error(`❌ Error getting certificat:`, error);
      return null;
    }
  }

  /**
   * Récupère tous les certificats (sauf les rejetés)
   */
  public static async getAll(): Promise<ICertificat[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {});
      return items
        .map(item => this.mapToCertificat(item))
        .filter((c: ICertificat) => c.Statut !== 'Rejete');
    } catch (error) {
      console.error('❌ Error getting all certificats:', error);
      return [];
    }
  }

  /**
   * Classe un certificat en attente de validation IA
   */
  public static async submitCertificatForValidation(
    employeId: number,
    employeNom: string,
    employeEmail: string,
    certificatNom: string,
    organismeEmetteur: string,
    dateObtention: string,
    fichierUrl: string,
    competences?: string[]
  ): Promise<ICertificat | null> {
    try {
      const itemData = this.mapToSPItem({
        Title: certificatNom,
        EmployeId: employeId,
        EmployeNom: employeNom,
        EmployeEmail: employeEmail,
        OrganismeEmetteur: organismeEmetteur,
        DateObtention: dateObtention,
        LienCertificat: fichierUrl,
        ConfianceIA: 0,
        Verifie: false,
        Competences: competences ? JSON.stringify(competences) : '[]',
        Statut: 'En_Attente_Validation'
      });

      const result = await PnPService.createListItem<any>(this.LIST_NAME, itemData);
      console.log(`✅ Certificat "${certificatNom}" soumis pour validation`);
      return this.mapToCertificat(result);
    } catch (error) {
      console.error('❌ Error submitting certificat for validation:', error);
      throw error;
    }
  }

  /**
   * Crée un certificat automatique (Approuve direct)
   * Utilisé lors de la clôture d'une session interne
   */
  public static async createAutomaticCertificat(data: {
    Title: string;
    FormationTitle: string;
    EmployeId: number;
    EmployeNom: string;
    EmployeEmail: string;
    OrganismeEmetteur?: string;
    Competences?: string[];
  }): Promise<ICertificat | null> {
    try {
      const itemData = this.mapToSPItem({
        Title: data.Title,
        EmployeId: data.EmployeId,
        EmployeNom: data.EmployeNom,
        EmployeEmail: data.EmployeEmail,
        OrganismeEmetteur: data.OrganismeEmetteur || 'SkillFlow AI Academy',
        DateObtention: new Date().toISOString().split('T')[0],
        Verifie: true,
        Statut: 'Approuve',
        Competences: data.Competences ? JSON.stringify(data.Competences) : '[]',
        ConfianceIA: 100
      });

      // Add FormationTitle explicitly for the Certifications list
      itemData.FormationTitle = data.FormationTitle;

      const result = await PnPService.createListItem<any>(this.LIST_NAME, itemData);
      console.log(`✅ Certificat "${data.Title}" auto-généré pour ${data.EmployeNom}`);
      return this.mapToCertificat(result);
    } catch (error) {
      console.error('❌ Error creating automatic certificat:', error);
      throw error;
    }
  }

  /**
   * Supprime un certificat (soft ou hard delete selon logique, ici hard delete)
   */
  public static async deleteCertificat(certificatId: number): Promise<boolean> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, certificatId);
      console.log(`✅ Certificat ${certificatId} supprimé`);
      return true;
    } catch (error) {
      console.error(`❌ Error deleting certificat ${certificatId}:`, error);
      throw error;
    }
  }

  /**
   * Approuve un certificat après validation IA
   */
  public static async approveCertificat(
    certificatId: number,
    confianceScore: number,
    competences?: string[],
    dateExpiration?: string
  ): Promise<boolean> {
    try {
      const itemData: any = {
        Statut: 'Approuve',
        Verifie: true,
        ConfianceIA: confianceScore
      };

      if (dateExpiration) {
        itemData.DateExpiration = dateExpiration;
      }

      if (competences) {
        itemData.Competences = JSON.stringify(competences);
      }

      await PnPService.updateListItem(this.LIST_NAME, certificatId, itemData);
      console.log(`✅ Certificat ${certificatId} approuvé`);
      return true;
    } catch (error) {
      console.error('❌ Error approving certificat:', error);
      throw error;
    }
  }

  /**
   * Rejette un certificat
   */
  public static async rejectCertificat(
    certificatId: number,
    raison: string
  ): Promise<boolean> {
    try {
      await PnPService.updateListItem(this.LIST_NAME, certificatId, {
        Statut: 'Rejete',
        Verifie: false
      });

      console.log(`✅ Certificat ${certificatId} rejeté`);
      return true;
    } catch (error) {
      console.error('❌ Error rejecting certificat:', error);
      throw error;
    }
  }

  /**
   * Marque un certificat comme expiré
   */
  public static async markAsExpired(certificatId: number): Promise<boolean> {
    try {
      await PnPService.updateListItem(this.LIST_NAME, certificatId, {
        Statut: 'Expire',
        Verifie: false
      });
      return true;
    } catch (error) {
      console.error('❌ Error marking certificat as expired:', error);
      throw error;
    }
  }

  /**
   * Récupère les certificats en attente de validation
   */
  public static async getPendingValidationCertificats(): Promise<ICertificat[]> {
    try {
      // Filtrage côté client pour éviter les erreurs OData
      const all = await PnPService.queryList<any>(this.LIST_NAME, { orderBy: 'Id' });
      return all
        .map(item => this.mapToCertificat(item))
        .filter((c: ICertificat) => c.Statut === 'En_Attente_Validation');
    } catch (error) {
      console.error('❌ Error getting pending validation certificats:', error);
      return [];
    }
  }

  /**
   * Récupère les certificats expirés
   */
  public static async getExpiredCertificats(): Promise<ICertificat[]> {
    try {
      const today = new Date().toISOString().split('T')[0];
      // Filtrage côté client pour éviter les erreurs OData sur colonnes manquantes
      const all = await PnPService.queryList<any>(this.LIST_NAME, { orderBy: 'Id' });
      return all
        .map(item => this.mapToCertificat(item))
        .filter((c: ICertificat) =>
          c.Statut === 'Approuve' &&
          c.DateExpiration != null &&
          c.DateExpiration.split('T')[0] <= today
        );
    } catch (error) {
      console.error('❌ Error getting expired certificats:', error);
      return [];
    }
  }

  /**
   * Statistiques sur les certificats
   */
  public static async getCertificatStats(): Promise<{
    total: number;
    approuves: number;
    en_attente: number;
    rejetes: number;
    expires: number;
    confianceMoyenne: number;
  }> {
    try {
      const allCertificats = await PnPService.queryList<ICertificat>(this.LIST_NAME, {});

      const stats = {
        total: allCertificats.length,
        approuves: 0,
        en_attente: 0,
        rejetes: 0,
        expires: 0,
        confianceMoyenne: 0
      };

      let totalConfiance = 0;
      let countConfiance = 0;

      allCertificats.forEach((c: any) => {
        switch (c.Statut) {
          case 'Approuve':
            stats.approuves++;
            break;
          case 'En_Attente_Validation':
            stats.en_attente++;
            break;
          case 'Rejete':
            stats.rejetes++;
            break;
          case 'Expire':
            stats.expires++;
            break;
        }

        if (c.ConfianceIA) {
          totalConfiance += c.ConfianceIA;
          countConfiance++;
        }
      });

      if (countConfiance > 0) {
        stats.confianceMoyenne = Math.round(totalConfiance / countConfiance);
      }

      return stats;
    } catch (error) {
      console.error('❌ Error getting certificat stats:', error);
      return {
        total: 0,
        approuves: 0,
        en_attente: 0,
        rejetes: 0,
        expires: 0,
        confianceMoyenne: 0
      };
    }
  }

  /**
   * Recherche des certificats par compétence
   */
  public static async searchByCompetence(competence: string): Promise<ICertificat[]> {
    try {
      const allCertificats = await PnPService.queryList<ICertificat>(this.LIST_NAME, {
        filter: "Statut eq 'Approuve'"
      });

      return allCertificats.filter(c => {
        if (!c.Competences) return false;
        try {
          const competences = JSON.parse(c.Competences) as string[];
          return competences.some(comp => comp.toLowerCase().includes(competence.toLowerCase()));
        } catch (e) {
          return false;
        }
      });
    } catch (error) {
      console.error('❌ Error searching certificats by competence:', error);
      return [];
    }
  }
}

