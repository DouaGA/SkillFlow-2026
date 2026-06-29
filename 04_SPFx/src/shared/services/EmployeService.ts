/**
 * EmployeService - Gère les employés et leurs profils (CRUD)
 * Listes SharePoint: Employes, Competences, Avancements
 */

import { PnPService } from './PnPService';
import { IntegrationService, AuditAction, AuditSystem } from './IntegrationService';
import { safeParseDate } from './SessionService';

export interface IEmploye {
  Id?: number;
  Title: string; // Nom
  Email: string;
  Departement: string;
  DepartementId?: number;
  Poste?: string;
  PosteId?: number;
  ManagerId?: number;
  ManagerNom?: string;
  ManagerEmail?: string;
  BudgetAnnuel?: number;
  StartDate?: string;
  Actif: boolean;
  BudgetConsomme?: number;
  JobTitle?: string;
  BudgetRecompense?: number;
  Role?: 'Employe' | 'Manager' | 'RH' | 'Formateur' | 'Admin'; // Rôle explicite
  // Champs techniques pour les portails (peuvent être calculés ou portés par la liste)
  IsFormateur?: boolean;
  Specialites?: string;
  ExpertiseLevel?: string;
  PhotoUrl?: string;
  CVUrl?: string;

  // Champs issus de l'extraction IA du CV
  LinkedIn?: string;
  ProfilResume?: string;
  Experiences?: string;
  Formations?: string;
  Projets?: string;
  Langues?: string;
}

export interface ICompetence {
  Id?: number;
  Title: string;
  Description?: string;
  Category?: string;
  RequiredLevel?: number;
  AssessmentMethod?: string;
  IsActive?: boolean;
}

export interface IEmployeeCompetency {
  Id?: number;
  Title: string; // "Competence - Employe"
  EmployeId: number;
  CompetencyId: number;
  CurrentLevel: number;
  TargetLevel: number;
  LastAssessmentDate?: string;
  NextReviewDate?: string;
}

export interface IAvancement {
  Id?: number;
  Title: string;
  EmployeId: number;
  PreviousTitle?: string;
  NewTitle?: string;
  AdvancementDate?: string;
  TrainingCompleted?: boolean;
  Reason?: string;
  TrainerApproved?: boolean;
}

export class EmployeService {
  private static readonly EMPLOYES_LIST = 'Employes';
  private static readonly COMPETENCES_LIST = 'Competences';
  private static readonly EMPLOYEE_COMPETENCIES_LIST = 'EmployeeCompetencies';
  private static readonly AVANCEMENTS_LIST = 'Avancements';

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
   * Alias pour getAll() - Récupère tous les employés
   */
  public static async getAll(): Promise<IEmploye[]> {
    return this.getAllEmployes();
  }

  /**
   * Initialise les listes des employés
   */
  public static async initializeLists(): Promise<void> {
    // Délégation au BackendInitializer centralisé pour éviter les conflits de schéma
    // Les listes Employes, Competences et Avancements sont déjà gérées par BackendInitializer.ts
    console.log('ℹ️ [EmployeService] Initialisation des listes déléguée à BackendInitializer');
    return Promise.resolve();
  }

  // ────────────── MAPPING DTO ──────────────

  private static mapToIEmploye(item: any): IEmploye {
    if (!item || typeof item !== 'object') {
      return {
        Title: '',
        Email: '',
        Departement: '',
        Actif: false
      };
    }

    return {
      Id: this.safeNumber(item.Id),
      Title: this.safeString(item.Title),
      Email: this.safeString(item.Email),
      Departement: this.safeString(item.Departement),
      Poste: this.safeString(item.JobTitle),
      ManagerId: this.safeNumber(item.ManagerId),
      ManagerNom: this.safeString(item.ManagerNom),
      ManagerEmail: this.safeString(item.ManagerEmail),
      BudgetAnnuel: this.safeNumber(item.BudgetAnnuel),
      StartDate: safeParseDate(item.StartDate) || '',
      Actif: item.Actif !== false,
      BudgetConsomme: this.safeNumber(item.BudgetConsomme),
      Role: this.safeString(item.Role) as any || 'Employe',
      IsFormateur: item.IsFormateur === true || item.Role === 'Formateur',
      Specialites: this.safeString(item.Specialites),
      ExpertiseLevel: this.safeString(item.ExpertiseLevel),
      PhotoUrl: this.safeString(item.Photo),
      CVUrl: this.safeString(item.CVUrl),
      LinkedIn: this.safeString(item.LinkedIn),
      ProfilResume: this.safeString(item.ProfilResume),
      Experiences: this.safeString(item.Experiences),
      Formations: this.safeString(item.Formations),
      Projets: this.safeString(item.Projets),
      Langues: this.safeString(item.Langues),
      BudgetRecompense: this.safeNumber(item.BudgetRecompense)
    };
  }

  private static mapToSPItem(employe: Partial<IEmploye>): any {
    const data: any = {};
    if (employe.Title) data.Title = employe.Title;
    if (employe.Email) data.Email = employe.Email;
    if (employe.Departement) data.Departement = employe.Departement;
    if (employe.Poste) data.JobTitle = employe.Poste;
    if (employe.ManagerId !== undefined) data.ManagerId = employe.ManagerId;
    if (employe.ManagerNom) data.ManagerNom = employe.ManagerNom;
    if (employe.ManagerEmail) data.ManagerEmail = employe.ManagerEmail;
    if (employe.BudgetAnnuel !== undefined) data.BudgetAnnuel = employe.BudgetAnnuel;
    if (employe.StartDate) {
      const dateVal = employe.StartDate.includes('T') ? employe.StartDate : `${employe.StartDate}T00:00:00Z`;
      data.StartDate = dateVal;
    }
    if (employe.Actif !== undefined) data.Actif = employe.Actif;
    if (employe.BudgetConsomme !== undefined) data.BudgetConsomme = employe.BudgetConsomme;
    if (employe.Role) data.Role = employe.Role;
    if (employe.IsFormateur !== undefined) data.IsFormateur = employe.IsFormateur;
    if (employe.PhotoUrl) data.Photo = employe.PhotoUrl;
    if (employe.CVUrl) data.CVUrl = employe.CVUrl;
    if (employe.LinkedIn) data.LinkedIn = employe.LinkedIn;
    if (employe.ProfilResume) data.ProfilResume = employe.ProfilResume;
    if (employe.Experiences) data.Experiences = employe.Experiences;
    if (employe.Formations) data.Formations = employe.Formations;
    if (employe.Projets) data.Projets = employe.Projets;
    if (employe.Langues) data.Langues = employe.Langues;
    if (employe.BudgetRecompense !== undefined) data.BudgetRecompense = employe.BudgetRecompense;

    return data;
  }

  // ────────────── EMPLOYES CRUD ──────────────


  /**
   * Récupère tous les employés
   */
  public static async getAllEmployes(): Promise<IEmploye[]> {
    try {
      const items = await PnPService.queryList<any>(this.EMPLOYES_LIST, {
        select: ['Id', 'Title', 'Email', 'Role', 'Departement', 'Actif', 'ManagerId', 'ManagerNom', 'ManagerEmail', 'BudgetAnnuel', 'BudgetConsomme', 'BudgetRecompense', 'JobTitle', 'CVUrl', 'LinkedIn', 'ProfilResume', 'Experiences', 'Formations', 'Projets', 'Langues'],
        orderBy: 'Title'
      });

      const allEmployes = items.map(item => this.mapToIEmploye(item));
      // Filtrage résilient côté client (on garde tout sauf si explicitement inactif)
      return allEmployes.filter(e => e.Actif !== false);
    } catch (error) {
      console.error('❌ Error getting all employes:', error);
      return [];
    }
  }

  /**
   * Récupère un employé par ID
   */
  public static async getEmployeById(employeId: number): Promise<IEmploye | null> {
    try {
      const item = await PnPService.getListItem<any>(this.EMPLOYES_LIST, employeId);
      return item ? this.mapToIEmploye(item) : null;
    } catch (error) {
      console.error(`❌ Error getting employe ${employeId}:`, error);
      return null;
    }
  }

  public static async getEmployeByEmail(email: string, name?: string): Promise<IEmploye | null> {
    try {
      if (!email) return null;
      console.log(`🔍 [EmployeService] Searching employee by email: ${email}${name ? ' and name: ' + name : ''}`);
      // 1. Charger tous les employés pour filtrage flexible (important pour les tests avec même email)
      // On sélectionne explicitement les champs pour éviter les erreurs 500 sur des colonnes corrompues
      const all = await PnPService.queryList<any>(this.EMPLOYES_LIST, {
        select: ['Id', 'Title', 'Email', 'Role', 'Departement', 'Actif', 'ManagerId', 'ManagerNom', 'ManagerEmail', 'JobTitle', 'BudgetAnnuel', 'BudgetConsomme', 'BudgetRecompense', 'CVUrl', 'LinkedIn', 'ProfilResume', 'Experiences', 'Formations', 'Projets', 'Langues']
      });

      // 2. Recherche par Nom ET Email (priorité haute pour les tests)
      if (name) {
        const exactMatch = all.find(e =>
          e.Email?.toLowerCase().trim() === email.toLowerCase().trim() &&
          e.Title?.toLowerCase().trim() === name.toLowerCase().trim()
        );
        if (exactMatch) return this.mapToIEmploye(exactMatch);
      }

      // 3. Recherche par Email seul (gestion des doublons d'emails)
      const matches = all.filter(e => e.Email?.toLowerCase().trim() === email.toLowerCase().trim());

      if (matches.length > 1) {
        console.warn(`⚠️ [EmployeService] Multiple records found for email ${email}. Prioritizing special roles.`);
        // Prioriser Formateur, Admin ou RH si plusieurs comptes partagent le même email
        const specialMatch = matches.find(e =>
          e.Role === 'Formateur' || e.Role === 'Admin' || e.Role === 'RH' || e.Role === 'Manager'
        );
        if (specialMatch) return this.mapToIEmploye(specialMatch);
      }

      if (matches.length === 0 && email && name) {
        console.log(`✨ [EmployeService] Auto-provisioning new employee record for ${email} / ${name}`);
        try {
          const newEmp = await this.createEmploye({
            Title: name,
            Email: email,
            Departement: 'Siège Social', // Valeur par défaut
            JobTitle: 'Nouveau Collaborateur',
            Role: 'Employe',
            Actif: true,
            BudgetAnnuel: 3000,
            BudgetConsomme: 0,
            BudgetRecompense: 0,
            StartDate: new Date().toISOString().split('T')[0]
          });

          // 📋 AUDIT LOG: Auto-provisionnement
          void IntegrationService.logTransaction(
            AuditAction.PROFILE_PROVISION, AuditSystem.SHAREPOINT, 'Success',
            { details: `Nouveau profil créé: ${name} (${email})`, userEmail: email, nbEmployes: 1 }
          );

          return newEmp;
        } catch (createErr) {
          console.error(`❌ [EmployeService] Failed to auto-provision employee:`, createErr);
          return null;
        }
      }

      return matches.length > 0 ? this.mapToIEmploye(matches[0]) : null;
    } catch (error) {
      console.error(`❌ Error getting employe by email/name:`, error);
      return null;
    }
  }

  // ────────────── ROLE HELPERS & SIMULATION ──────────────
  private static SIM_KEY = 'SKILLFLOW_SIMULATED_ROLE';

  public static setSimulatedRole(role: string | null): void {
    if (role) sessionStorage.setItem(this.SIM_KEY, role);
    else sessionStorage.removeItem(this.SIM_KEY);
    window.location.reload();
  }

  public static getSimulatedRole(): string | null {
    return sessionStorage.getItem(this.SIM_KEY);
  }

  public static async getUserRole(email: string, name?: string): Promise<string> {
    const sim = this.getSimulatedRole();
    if (sim) return sim;
    const emp = await this.getEmployeByEmail(email, name);
    return emp?.Role || 'Employe';
  }

  public static async isRH(email: string, name?: string): Promise<boolean> {
    const sim = this.getSimulatedRole();
    if (sim) return sim === 'RH' || sim === 'Admin';
    const emp = await this.getEmployeByEmail(email, name);
    return emp?.Role === 'RH' || emp?.Role === 'Admin';
  }

  public static async isManager(email: string, name?: string): Promise<boolean> {
    const sim = this.getSimulatedRole();
    if (sim) return sim === 'Manager' || sim === 'Admin';
    const emp = await this.getEmployeByEmail(email, name);
    if (emp?.Role === 'Manager' || emp?.Role === 'Admin') return true;
    if (!emp?.Role || emp?.Role === 'Employe') {
      const reports = await this.getDirectReports(emp?.Id || 0, emp?.Departement, email, emp?.Title);
      return reports.length > 0;
    }
    return false;
  }

  public static async isFormateur(email: string, name?: string): Promise<boolean> {
    const sim = this.getSimulatedRole();
    if (sim) return sim === 'Formateur' || sim === 'Admin';
    const emp = await this.getEmployeByEmail(email, name);
    return emp?.Role === 'Formateur' || emp?.Role === 'Admin' || emp?.IsFormateur === true;
  }

  /**
   * Récupère les employés par département
   */
  public static async getEmployesByDepartement(departement: string): Promise<IEmploye[]> {
    try {
      const items = await PnPService.queryList<any>(this.EMPLOYES_LIST, {
        select: ['Id', 'Title', 'Email', 'Role', 'Departement', 'Actif', 'ManagerId', 'ManagerNom', 'ManagerEmail', 'BudgetAnnuel', 'BudgetConsomme', 'BudgetRecompense', 'JobTitle'],
        filter: `Departement eq '${departement}' and Actif eq true`,
        orderBy: 'Title'
      });
      return items.map(this.mapToIEmploye);
    } catch (error) {
      console.error(`❌ Error getting employes by departement:`, error);
      return [];
    }
  }

  /**
   * Récupère les collaborateurs directs d'un manager (basé sur ManagerId)
   * Fallback: récupère les employés du même département si aucun direct report trouvé
   */
  public static async getDirectReports(managerId: number, departement?: string, managerEmail?: string, managerNom?: string): Promise<IEmploye[]> {
    try {
      // Nouvelle approche : Récupération globale + filtrage mémoire (robuste contre erreurs 500)
      const allItems = await PnPService.queryList<any>(this.EMPLOYES_LIST, {
        select: ['Id', 'Title', 'Email', 'Role', 'Departement', 'Actif', 'ManagerId', 'ManagerNom', 'ManagerEmail'],
        filter: "Actif eq true"
      });

      let direct = allItems.filter(item => {
        // Ignorer soi-même
        if (Number(item.Id) === managerId) return false;

        const emailMatch = managerEmail && (
          (item.ManagerEmail && item.ManagerEmail.toLowerCase() === managerEmail.toLowerCase()) ||
          (item.EmailManager && item.EmailManager.EMail && item.EmailManager.EMail.toLowerCase() === managerEmail.toLowerCase()) ||
          (item.EmailManager && typeof item.EmailManager === 'string' && item.EmailManager.toLowerCase() === managerEmail.toLowerCase())
        );

        const idMatch = managerId && (Number(item.ManagerId) === managerId);

        const nameMatch = managerNom && item.ManagerNom && (
          item.ManagerNom.toLowerCase().indexOf(managerNom.toLowerCase()) > -1
        );

        return emailMatch || idMatch || nameMatch;
      }).map(item => this.mapToIEmploye(item));

      // 4. Fallback par département (si aucun direct report trouvé)
      if (direct.length === 0 && departement) {
        console.warn(`⚠️ [EmployeService] Falling back to department: ${departement}`);
        direct = allItems.filter(item =>
          item.Departement && item.Departement.toLowerCase() === departement.toLowerCase()
        ).map(item => this.mapToIEmploye(item))
          .filter(e => e.Id !== managerId);
      }

      return direct;
    } catch (error) {
      console.error(`❌ Error in getDirectReports:`, error);
      return [];
    }
  }


  /**
   * Crée un nouvel employé
   */
  public static async createEmploye(employe: IEmploye): Promise<IEmploye | null> {
    try {
      const itemData = this.mapToSPItem(employe);

      const result = await PnPService.createListItem<any>(
        this.EMPLOYES_LIST,
        itemData
      );
      console.log(`✅ Employe "${employe.Title}" créé avec succès`);
      return this.mapToIEmploye(result);
    } catch (error) {
      console.error('❌ Error creating employe:', error);
      throw error;
    }
  }

  /**
   * Met à jour un employé
   */
  public static async updateEmploye(employeId: number, employe: Partial<IEmploye>): Promise<boolean> {
    try {
      const itemData = this.mapToSPItem(employe);

      await PnPService.updateListItem(this.EMPLOYES_LIST, employeId, itemData);
      return true;
    } catch (error) {
      console.error(`❌ Error updating employe:`, error);
      throw error;
    }
  }

  /**
   * Désactive un employé
   */
  public static async deactivateEmploye(employeId: number): Promise<boolean> {
    try {
      await PnPService.updateListItem(this.EMPLOYES_LIST, employeId, { Actif: false });
      return true;
    } catch (error) {
      console.error(`❌ Error deactivating employe:`, error);
      throw error;
    }
  }

  // ────────────── COMPETENCES CRUD ──────────────

  /**
   * Récupère les compétences d'un employé
   */
  public static async getCompetencesByEmployeId(employeId: number): Promise<any[]> {
    try {
      // 1. Chercher dans EmployeeCompetencies (liste de liaison)
      const results = await PnPService.queryList<any>(this.EMPLOYEE_COMPETENCIES_LIST, {
        filter: `EmployeId eq ${employeId} or EmployeIdId eq ${employeId}`
      });

      return results
        .filter(item => item.CompetenceNom || item.Nom || item.Title) // Élimine les "Compétences inconnues"
        .map(item => ({
          Id: item.Id,
          Nom: item.CompetenceNom || item.Nom || item.Title,
          Categorie: item.Categorie || 'Général',
          Niveau: item.Niveau || 1,
          NiveauCible: item.NiveauCible || 3,
          Description: item.Description || ''
        }));
    } catch (error) {
      console.error(`❌ Error getting competences for employe ${employeId}:`, error);
      return [];
    }
  }

  /**
   * Récupère TOUTES les compétences maîtresses
   */
  public static async getAllCompetences(): Promise<ICompetence[]> {
    try {
      const results = await PnPService.queryList<any>(this.COMPETENCES_LIST, {
        orderBy: 'Title'
      });
      return results.map(item => ({
        Id: item.Id,
        Title: item.Title || 'Inconnu',
        Description: item.Description || '',
        Category: item.Category || 'Général',
        RequiredLevel: item.RequiredLevel || 3,
        AssessmentMethod: item.AssessmentMethod || '',
        IsActive: item.IsActive !== false
      }));
    } catch (error) {
      console.error(`❌ Error getting all master competences:`, error);
      return [];
    }
  }

  /**
   * Enregistre une liste de compétences pour un employé (ex: après extraction CV)
   */
  public static async saveEmployeeSkills(employeId: number, skills: string[]): Promise<void> {
    try {
      console.log(`[EmployeService] Extraction et liaison de ${skills.length} compétences pour l'employé ${employeId}...`);

      // 1. Charger toutes les compétences maîtres une seule fois
      const allMasterSkills = await PnPService.queryList<any>(this.COMPETENCES_LIST, {
        select: ['Id', 'Title', 'Category']
      });

      // 1.5. Charger toutes les compétences existantes de l'employé pour éviter les doublons
      // Utilisation de notre méthode sécurisée qui gère les Lookups correctement
      const existingEmployeeSkills = await this.getEmployeeCompetencies(employeId);

      for (const skill of skills) {
        if (!skill || skill.trim() === '') continue;
        const skillName = skill.trim();

        // 2. Trouver ou Créer la compétence dans la liste MAÎTRE
        let masterSkill = allMasterSkills.find(s => s.Title?.toLowerCase() === skillName.toLowerCase());
        let competencyId: number;

        if (!masterSkill) {
          console.log(`[EmployeService] 🌟 Création nouvelle compétence maître: ${skillName}`);
          const newSkill = await PnPService.createListItem<any>(this.COMPETENCES_LIST, {
            Title: skillName,
            Category: 'Extrait du CV',
            IsActive: true
          });
          competencyId = newSkill.Id;
          // Ajouter au cache local pour éviter de la recréer si elle est en double dans le CV
          allMasterSkills.push({ Id: competencyId, Title: skillName, Category: 'Extrait du CV' });
        } else {
          competencyId = masterSkill.Id;
        }

        // 3. Vérifier si l'employé possède déjà CETTE compétence exacte
        const alreadyHasSkill = existingEmployeeSkills.some(es => es.CompetencyId === competencyId);

        // 4. Lier l'employé à la compétence maître via son ID
        if (!alreadyHasSkill) {
          console.log(`[EmployeService] 🔗 Liaison de la compétence ${skillName} (ID: ${competencyId}) à l'employé ${employeId}`);
          await PnPService.createListItem(this.EMPLOYEE_COMPETENCIES_LIST, {
            Title: `${skillName} - Profil`,
            EmployeIdId: employeId,
            CompetencyIdId: competencyId,
            CurrentLevel: 1,
            TargetLevel: 3
          });
        }
      }
      console.log(`✅ [EmployeService] Toutes les compétences extraites ont été traitées.`);
    } catch (error) {
      console.error(`❌ Error saving employee skills:`, error);
    }
  }

  /**
   * Ajoute une compétence à un employé
   */
  public static async addCompetence(competence: ICompetence): Promise<ICompetence | null> {
    try {
      const result = await PnPService.createListItem<ICompetence>(
        this.COMPETENCES_LIST,
        {
          Title: competence.Title,
          Description: competence.Description,
          Category: competence.Category,
          RequiredLevel: competence.RequiredLevel,
          AssessmentMethod: competence.AssessmentMethod,
          IsActive: competence.IsActive !== undefined ? competence.IsActive : true
        }
      );
      console.log(`✅ Compétence "${competence.Title}" créée avec succès`);
      return result;
    } catch (error) {
      console.error('❌ Error adding competence:', error);
      throw error;
    }
  }

  /**
   * Met à jour une compétence
   */
  public static async updateCompetence(competenceId: number, competence: Partial<ICompetence>): Promise<boolean> {
    try {
      const itemData: any = {};
      if (competence.Description) itemData.Description = competence.Description;
      if (competence.Category) itemData.Category = competence.Category;
      if (competence.RequiredLevel) itemData.RequiredLevel = competence.RequiredLevel;
      if (competence.AssessmentMethod) itemData.AssessmentMethod = competence.AssessmentMethod;
      if (competence.IsActive !== undefined) itemData.IsActive = competence.IsActive;

      await PnPService.updateListItem(this.COMPETENCES_LIST, competenceId, itemData);
      return true;
    } catch (error) {
      console.error(`❌ Error updating competence:`, error);
      throw error;
    }
  }

  /**
   * Supprime une compétence
   */
  public static async deleteCompetence(competenceId: number): Promise<boolean> {
    try {
      await PnPService.deleteListItem(this.COMPETENCES_LIST, competenceId);
      return true;
    } catch (error) {
      console.error(`❌ Error deleting competence:`, error);
      throw error;
    }
  }

  // ────────────── AVANCEMENTS CRUD ──────────────

  /**
   * Récupère les avancements d'un employé
   */
  public static async getAvancements(employeId: number): Promise<IAvancement[]> {
    try {
      const items = await PnPService.queryList<any>(this.AVANCEMENTS_LIST, {
        filter: `EmployeId eq ${employeId}`,
        orderBy: 'AdvancementDate',
        ascending: false
      });
      return items.map((item: any) => ({
        Id: item.Id,
        Title: item.Title || '',
        EmployeId: item.EmployeId,
        PreviousTitle: item.PreviousTitle || '',
        NewTitle: item.NewTitle || '',
        AdvancementDate: item.AdvancementDate || item.DateAdvancement || '',
        TrainingCompleted: item.TrainingCompleted === true,
        Reason: item.Reason || item.Description || '',
        TrainerApproved: item.TrainerApproved === true
      }));
    } catch (error) {
      console.error(`❌ Error getting avancements for employe ${employeId}:`, error);
      return [];
    }
  }

  /**
   * Alias pour getAvancements - compatibilité avec getAvancementsByEmployeId
   */
  public static async getAvancementsByEmployeId(employeId: number): Promise<IAvancement[]> {
    return this.getAvancements(employeId);
  }

  /**
   * Enregistre un avancement (formation, promotion, etc)
   */
  public static async recordAvancement(avancement: IAvancement): Promise<IAvancement | null> {
    try {
      const result = await PnPService.createListItem<IAvancement>(
        this.AVANCEMENTS_LIST,
        {
          Title: avancement.Title,
          EmployeId: avancement.EmployeId,
          PreviousTitle: avancement.PreviousTitle,
          NewTitle: avancement.NewTitle,
          AdvancementDate: avancement.AdvancementDate,
          TrainingCompleted: avancement.TrainingCompleted,
          Reason: avancement.Reason,
          TrainerApproved: avancement.TrainerApproved
        }
      );
      console.log(`✅ Avancement enregistré pour l'employé ${avancement.EmployeId}`);
      return result;
    } catch (error) {
      console.error('❌ Error recording avancement:', error);
      throw error;
    }
  }

  // ────────────── EMPLOYEE COMPETENCIES CRUD ──────────────

  /**
   * Récupère les compétences acquises par un employé
   */
  public static async getEmployeeCompetencies(employeId: number): Promise<IEmployeeCompetency[]> {
    try {
      const results = await PnPService.queryList<any>(this.EMPLOYEE_COMPETENCIES_LIST, {
        // Pas de filtre OData risqué sur les champs Lookup pour éviter les erreurs 400
      });

      console.log(`🔍 [getEmployeeCompetencies] Total items in EmployeeCompetencies list: ${results.length}`);
      console.log(`🔍 [getEmployeeCompetencies] Looking for employeId: ${employeId} (type: ${typeof employeId})`);

      if (results.length > 0) {
        const sample = results[0];
        console.log(`🔍 [getEmployeeCompetencies] Sample item keys:`, Object.keys(sample));
        console.log(`🔍 [getEmployeeCompetencies] Sample item:`, JSON.stringify({
          Id: sample.Id,
          Title: sample.Title,
          EmployeId: sample.EmployeId,
          EmployeIdId: sample.EmployeIdId,
          CompetencyId: sample.CompetencyId,
          CompetencyIdId: sample.CompetencyIdId,
          EmployeId_type: typeof sample.EmployeId,
          EmployeIdId_type: typeof sample.EmployeIdId,
        }));
      }

      const filteredResults = results.filter(item => {
        const rawId = item.EmployeIdId ?? item.EmployeId;
        const numericId = Number(rawId);
        return numericId === employeId;
      });

      console.log(`✅ [getEmployeeCompetencies] Filtered results for employeId ${employeId}: ${filteredResults.length}`);

      return filteredResults.map(item => ({
        Id: item.Id,
        Title: item.Title || '',
        EmployeId: Number(item.EmployeIdId ?? item.EmployeId),
        CompetencyId: Number(item.CompetencyIdId ?? item.CompetencyId),
        CurrentLevel: item.CurrentLevel || 1,
        TargetLevel: item.TargetLevel || 3,
        LastAssessmentDate: item.LastAssessmentDate,
        NextReviewDate: item.NextReviewDate
      }));
    } catch (error) {
      console.error(`❌ Error getting employee competencies:`, error);
      return [];
    }
  }

  /**
   * Met à jour le niveau d'une compétence pour un employé
   */
  public static async updateEmployeeCompetency(mappingId: number, data: Partial<IEmployeeCompetency>): Promise<boolean> {
    try {
      await PnPService.updateListItem(this.EMPLOYEE_COMPETENCIES_LIST, mappingId, data);
      return true;
    } catch (error) {
      console.error(`❌ Error updating employee competency:`, error);
      throw error;
    }
  }

  /**
   * Met à jour le lien du CV d'un employé dans la liste "Employes" et ajoute les données extraites par l'IA
   */
  public static async updateEmployeCV(employeId: number, cvUrl: string, extraData?: Partial<IEmploye>): Promise<void> {
    try {
      const updateData: any = { CVUrl: cvUrl };

      if (extraData) {
        if (extraData.LinkedIn) updateData.LinkedIn = extraData.LinkedIn;
        if (extraData.ProfilResume) updateData.ProfilResume = extraData.ProfilResume;
        if (extraData.Experiences) updateData.Experiences = extraData.Experiences;
        if (extraData.Formations) updateData.Formations = extraData.Formations;
        if (extraData.Projets) updateData.Projets = extraData.Projets;
        if (extraData.Langues) updateData.Langues = extraData.Langues;
      }

      await PnPService.updateListItem('Employes', employeId, updateData);
      console.log(`✅ CV et informations de profil mis à jour avec succès pour l'employé ${employeId}`);
    } catch (error) {
      console.error(`❌ Erreur mise à jour CV (EmployeService):`, error);
      throw error;
    }
  }
}

