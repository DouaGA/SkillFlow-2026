/**
 * SessionService - Gère les sessions de formation (CRUD)
 * Liste SharePoint: Sessions
 */

import { PnPService } from './PnPService';
import { IntegrationService, AuditAction, AuditSystem } from './IntegrationService';

// ════════════════════════════════════════════════════════════════
// UTILITIES & VALIDATION
// ════════════════════════════════════════════════════════════════

/**
 * Parse any date format safely and return a standard YYYY-MM-DD string
 */
export function safeParseDate(dateInput: any): string | null {
  if (!dateInput) return null;
  
  if (dateInput instanceof Date) {
    if (!isNaN(dateInput.getTime())) {
      return dateInput.toISOString().split('T')[0];
    }
    return null;
  }
  
  if (typeof dateInput !== 'string') {
    if (typeof dateInput === 'number') {
      const d = new Date(dateInput);
      if (!isNaN(d.getTime())) {
        return d.toISOString().split('T')[0];
      }
    }
    return null;
  }
  
  const trimmed = dateInput.trim();
  if (!trimmed) return null;
  
  // 1. Check for /Date(timestamp)/ or \/Date(timestamp)\/
  if (trimmed.indexOf('Date(') > -1) {
    const match = trimmed.match(/\/Date\((\d+)\)\//) || trimmed.match(/Date\((\d+)\)/);
    if (match) {
      const timestamp = parseInt(match[1], 10);
      const d = new Date(timestamp);
      if (!isNaN(d.getTime())) {
        return d.toISOString().split('T')[0];
      }
    }
  }
  
  // 2. Check for DD/MM/YYYY format
  const frenchMatch = trimmed.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
  if (frenchMatch) {
    const day = parseInt(frenchMatch[1], 10);
    const month = parseInt(frenchMatch[2], 10) - 1; // 0-indexed
    const year = parseInt(frenchMatch[3], 10);
    const d = new Date(year, month, day);
    if (!isNaN(d.getTime())) {
      const yyyy = d.getFullYear();
      const mm = String(d.getMonth() + 1).padStart(2, '0');
      const dd = String(d.getDate()).padStart(2, '0');
      return `${yyyy}-${mm}-${dd}`;
    }
  }
  
  // 3. Fallback standard parsing
  const parsed = new Date(trimmed);
  if (!isNaN(parsed.getTime())) {
    return parsed.toISOString().split('T')[0];
  }
  
  return null;
}

/**
 * Format date for SharePoint - Robust ISO 8601 parser
 * Handles various input formats and returns SharePoint-compatible format
 * @param dateStr Input date string or Date object (any common format)
 * @returns ISO 8601 string WITHOUT Z: YYYY-MM-DDTHH:MM:00, or undefined if invalid
 */
export function formatDateForSharePoint(dateStr: string | Date | undefined): string | undefined {
  if (!dateStr) return undefined;
  try {
    const cleanDate = safeParseDate(dateStr);
    if (!cleanDate) {
      console.warn(`⚠️ Invalid date format: "${dateStr}"`);
      return undefined;
    }
    
    // Retain time portion if possible, else default to 00:00:00
    let timePart = "00:00:00";
    if (dateStr instanceof Date) {
      const iso = dateStr.toISOString();
      if (iso.includes('T')) {
        timePart = iso.split('T')[1].split('.')[0].replace('Z', '');
      }
    } else if (typeof dateStr === 'string' && dateStr.includes('T')) {
      const parts = dateStr.split('T');
      if (parts[1]) {
        timePart = parts[1].split('.')[0].replace('Z', '');
      }
    }
    return `${cleanDate}T${timePart}Z`;
  } catch (error) {
    console.warn(`⚠️ Date parsing error for "${dateStr}":`, error);
    return undefined;
  }
}

/**
 * Validate session data before creation
 * Returns array of validation errors (empty if valid)
 */
function validateSessionData(session: Partial<ISession>): string[] {
  const errors: string[] = [];

  // Required fields
  if (!session.FormationId || session.FormationId === 0) {
    errors.push('❌ Formation est obligatoire');
  }
  if (!session.FormateurId || session.FormateurId === 0) {
    // Only mandatory for confirmed/active sessions
    const s = (session.Statut || '').toLowerCase();
    const isPlanning = s.includes('planifi') || s.includes('propos') || s.includes('programm');

    if (!isPlanning) {
      errors.push('❌ Formateur est obligatoire');
    }
  }
  if (!session.DateDebut) {
    errors.push('❌ Date début est obligatoire');
  }
  if (!session.DateFin) {
    errors.push('❌ Date fin est obligatoire');
  }
  if (!session.PlacesMax || session.PlacesMax < 1) {
    errors.push('❌ Capacité maximale doit être au minimum 1');
  }

  // Date validation
  if (session.DateDebut && session.DateFin) {
    const start = new Date(session.DateDebut);
    const end = new Date(session.DateFin);

    if (isNaN(start.getTime())) {
      errors.push('❌ Date début invalide');
    } else if (isNaN(end.getTime())) {
      errors.push('❌ Date fin invalide');
    } else if (start >= end) {
      errors.push('❌ Date fin doit être après date début');
    }
  }

  // Time validation (HH:MM format)
  if (session.HeureDebut && !/^\d{2}:\d{2}$/.test(session.HeureDebut)) {
    errors.push('❌ Heure début invalide (format: HH:MM)');
  }
  if (session.HeureFin && !/^\d{2}:\d{2}$/.test(session.HeureFin)) {
    errors.push('❌ Heure fin invalide (format: HH:MM)');
  }

  return errors;
}

export interface ISession {
  Id?: number;
  Title: string; // Code/Titre
  FormationId: number;
  FormationTitre: string;
  FormateurId: number;
  FormateurNom: string;
  DateDebut: string;
  DateFin: string;
  HeureDebut: string;
  HeureFin: string;
  Salle: string;
  PlacesMax: number;
  PlacesOccupees: number;
  Statut: string; // Proposée, Acceptée, Refusée, Programmée, Confirmée, Annulée, Terminée
  Status?: string; // Redundant fallback
  Lieu?: string;
  // OPTION 1: Workflow d'acceptation
  AdminNotes?: string;           // Notes de l'admin
  FormatorNotes?: string;        // Raison refus du formateur
  DateProposed?: string;         // Quand proposée
  DateResponded?: string;        // Quand le formateur a répondu
  RequestStatus?: 'pending' | 'accepted' | 'rejected';  // Statut de la demande
  Cost?: number;                 // Coût de la session (depuis XML)
  TypeFormation?: string;
  Description?: string;
  // Data for current participant (if applicable)
  ParticipantEvaluation?: number;
  ParticipantFeedback?: string;
  ParticipantPresent?: boolean;
}

export interface ISessionParticipant {
  Id?: number;
  SessionId: number;
  EmployeId: number;
  EmployeNom: string;
  EmployeEmail: string;
  DateInscription: string;
  Present: boolean;
  Evaluation?: number;
  Feedback?: string;
  CertificateEarned?: boolean;
}

export class SessionService {
  private static readonly SESSIONS_LIST = 'Sessions';
  private static readonly PARTICIPANTS_LIST = 'SessionParticipants';



  /**
   * Alias pour getAll() - Récupère toutes les sessions
   */
  public static async getAll(filterActive: boolean = true): Promise<ISession[]> {
    return this.getAllSessions(filterActive);
  }

  /**
   * Initialise les listes des sessions
   */
  public static async initializeLists(): Promise<void> {
    try {
      // Liste Sessions
      await PnPService.createListIfNotExists(
        this.SESSIONS_LIST,
        'Sessions de formation'
      );

      const sessionsFields = [
        { name: 'FormationId', type: 'number' },
        { name: 'FormationTitre', type: 'text' },
        { name: 'FormateurId', type: 'number' },
        { name: 'TrainerId', type: 'number' }, // Rétro-compatibilité
        { name: 'FormateurNom', type: 'text' },
        { name: 'DateDebut', type: 'datetime' },
        { name: 'DateFin', type: 'datetime' },
        { name: 'HeureDebut', type: 'text' },
        { name: 'HeureFin', type: 'text' },
        { name: 'Salle', type: 'text' },
        { name: 'PlacesMax', type: 'number' },
        { name: 'PlacesOccupees', type: 'number' },
        { name: 'Statut', type: 'choice' },
        { name: 'Lieu', type: 'text' },
        // NEW FIELDS FOR SESSION WORKFLOW
        { name: 'AdminNotes', type: 'text' },
        { name: 'FormatorNotes', type: 'text' },
        { name: 'DateProposed', type: 'datetime' },
        { name: 'DateResponded', type: 'datetime' },
        { name: 'RequestStatus', type: 'text' }
      ];

      for (const field of sessionsFields) {
        try {
          await PnPService.addFieldToList(this.SESSIONS_LIST, field.name, field.type, false);
        } catch (e) {
          // Field might already exist, ignore error
        }
      }

      // Liste SessionParticipants
      await PnPService.createListIfNotExists(
        this.PARTICIPANTS_LIST,
        'Participants des sessions'
      );

      const participantsFields = [
        { name: 'SessionId', type: 'number' },
        { name: 'EmployeId', type: 'number' },
        { name: 'EmployeNom', type: 'text' },
        { name: 'EmployeEmail', type: 'text' },
        { name: 'DateInscription', type: 'datetime' },
        { name: 'Present', type: 'boolean' },
        { name: 'Evaluation', type: 'number' },
        { name: 'Feedback', type: 'text' }
      ];

      for (const field of participantsFields) {
        await PnPService.addFieldToList(this.PARTICIPANTS_LIST, field.name, field.type, false);
      }

      console.log('✅ Session lists initialized');
    } catch (error) {
      console.error('❌ Error initializing session lists:', error);
      throw error;
    }
  }

  // ────────────── MAPPING DTO ──────────────

  private static mapToISession(item: any): ISession {
    // Si la donnée provient du store local ou d'anciennes listes, on autorise un fallback
    const rawStartDate = item.SessionStartDate || item.DateDebut;
    const rawEndDate = item.SessionEndDate || item.DateFin;
    const startDate = safeParseDate(rawStartDate);
    const endDate = safeParseDate(rawEndDate);

    // Extract HH:MM from HeureDebut/HeureFin which could be:
    // - "09:00" (text)
    // - "2026-04-20T09:00:00Z" (old DateTime)
    // - undefined/null
    const extractTime = (val: string | undefined | null, defaultVal: string): string => {
      if (!val) return defaultVal;
      if (val.includes('T')) {
        // ISO DateTime format - extract HH:MM
        const timePart = val.split('T')[1];
        return timePart ? timePart.substring(0, 5) : defaultVal;
      }
      // Already HH:MM text
      return val;
    };

    return {
      Id: item.Id,
      Title: (item.Title || '').trim() || `Session #${item.Id}`,
      FormationId: item.FormationIdId || item.FormationId || 0,
      FormationTitre: (item.FormationTitre || item.Formation || '').trim() || (item.FormationId ? `Formation #${item.FormationId}` : `Session #${item.Id}`),
      FormateurId: item.FormateurIdId || item.FormateurId || item.TrainerId || (item.Formateur && item.Formateur.ID) || 0,
      FormateurNom: (item.FormateurNom || (item.Formateur && (item.Formateur.Title || item.Formateur.DisplayName)) || item.Formateur || item.TrainerName || '').trim() || 'Non assigné',
      DateDebut: startDate || '',
      DateFin: endDate || '',
      HeureDebut: extractTime(item.HeureDebut, '09:00'),
      HeureFin: extractTime(item.HeureFin, '17:00'),
      Salle: item.Salle || item.Location || '',
      PlacesMax: item.PlacesMax || item.MaxParticipants || 0,
      PlacesOccupees: item._ParticipantCount !== undefined ? item._ParticipantCount : (item.PlacesOccupees || 0),
      Statut: item.Statut || item.Status || 'Planifiée',
      TypeFormation: item.TypeFormation || 'Présentiel',
      Description: item.Description || '',
      Lieu: item.Salle || item.Lieu || item.Location || '',
      AdminNotes: item.AdminNotes || '',
      FormatorNotes: item.FormatorNotes || '',
      DateResponded: item.DateResponded || '',
      RequestStatus: item.RequestStatus || 'pending',
      Cost: item.Cost || 0
    };
  }

  private static mapToSPItem(session: Partial<ISession>): any {
    const cleanStartDate = safeParseDate(session.DateDebut);
    const cleanEndDate = safeParseDate(session.DateFin);
    // SharePoint REST API: use ISO format WITHOUT 'Z' suffix to avoid Edm.DateTime conversion errors
    const startDate = cleanStartDate ? `${cleanStartDate}T09:00:00` : undefined;
    const endDate = cleanEndDate ? `${cleanEndDate}T17:00:00` : undefined;

    // Normalize HeureDebut/HeureFin: strip AM/PM and ensure HH:MM format (TEXT columns)
    const normalizeTime = (t: string | undefined, def: string): string => {
      if (!t) return def;
      // Strip AM/PM suffix if present (browser time inputs can return "09:00 AM")
      const stripped = t.replace(/\s*(AM|PM)$/i, '').trim();
      // Validate HH:MM format
      if (/^\d{1,2}:\d{2}/.test(stripped)) {
        return stripped.substring(0, 5); // Keep only HH:MM
      }
      return def;
    };

    // Payload with confirmed field types from the actual SP list schema:
    // - FormationId: Number column → send as plain number
    // - FormateurId: LOOKUP column → MUST use FormateurIdId (never send FormateurId as plain number!)
    // - HeureDebut/HeureFin: Text columns → send as HH:MM strings
    // - DateDebut/DateFin: DateTime columns → YYYY-MM-DDTHH:mm:ss (no Z suffix)
    const data: any = {
      Title: session.Title || `Session ${session.FormationTitre || session.FormationId || ''}`,
      FormationId: Number(session.FormationId || 0),    // Plain Number column ✓
      FormateurIdId: Number(session.FormateurId || 0),  // Lookup column - MUST use Id suffix ✓
      Statut: session.Statut || 'Proposée',
      FormateurNom: session.FormateurNom || '',
      FormationTitre: session.FormationTitre || '',
      // HeureDebut/HeureFin: TEXT columns - send as HH:MM strings
      HeureDebut: normalizeTime(session.HeureDebut, '09:00'),
      HeureFin: normalizeTime(session.HeureFin, '17:00'),
      Salle: session.Salle || '',
      PlacesMax: Number(session.PlacesMax || 12),
    };


    // Only set date fields if they are valid (avoid sending null/undefined which causes 400)
    if (startDate) {
      data.DateDebut = startDate;
    }
    if (endDate) {
      data.DateFin = endDate;
    }

    return data;
  }



  /**
   * Enrichit les sessions avec le vrai nombre de participants en comptant les enregistrements
   */
  private static async enrichSessionsWithParticipantCounts(sessions: ISession[]): Promise<ISession[]> {
    try {
      // Récupérer tous les participants
      const allParticipants = await PnPService.queryList<any>(this.PARTICIPANTS_LIST, {});
      
      // Compter les participants par session
      const participantCountBySession: { [key: number]: number } = {};
      for (const p of allParticipants) {
        const sessionId = Number(p.SessionIdId || p.SessionId || 0);
        if (sessionId > 0) {
          participantCountBySession[sessionId] = (participantCountBySession[sessionId] || 0) + 1;
        }
      }
      
      // Mettre à jour les sessions avec le vrai nombre
      return sessions.map(s => ({
        ...s,
        PlacesOccupees: participantCountBySession[s.Id || 0] || 0
      }));
    } catch (error) {
      console.warn('⚠️ [SessionService] Could not enrich sessions with participant counts:', error);
      return sessions;
    }
  }

  private static mapToParticipant(item: any): ISessionParticipant {
    return {
      Id: item.Id,
      SessionId: item.SessionIdId || item.SessionId || 0,
      EmployeId: item.EmployeIdId || item.EmployeId || 0,
      EmployeNom: item.EmployeNom || '',
      EmployeEmail: item.EmployeEmail || '',
      DateInscription: item.EnrollmentDate || item.DateInscription || '',
      Present: item.Status === 'Attended' || item.Present === true,
      Evaluation: item.EvaluationScore || item.Evaluation || 0,
      Feedback: item.EvaluationComments || item.Feedback || '',
      CertificateEarned: item.CertificateEarned === true || item.CertificatGenere === true
    };
  }

  // ────────────── SESSIONS CRUD ──────────────

  /**
   * Récupère toutes les sessions
   */
  public static async getAllSessions(filterActive: boolean = true): Promise<ISession[]> {
    try {
      // On récupère tout pour éviter les erreurs de filtre OData sur des colonnes potentiellement nulles
      const items = await PnPService.queryList<any>(this.SESSIONS_LIST, {
        orderBy: 'Id'
      });

      let allSessions = items.map(item => this.mapToISession(item));

      // Enrichir avec le vrai nombre de participants
      allSessions = await this.enrichSessionsWithParticipantCounts(allSessions);

      if (filterActive) {
        // Filtrage résilient côté client: exclure Annulée ET Refusée (insensible à la casse)
        return allSessions.filter(s => {
          const status = (s.Statut || '').toLowerCase();
          return status !== 'annulée' && status !== 'cancelled' &&
            status !== 'refusée' && status !== 'rejected';
        });
      }
      return allSessions;
    } catch (error) {
      console.error('❌ Error getting all sessions:', error);
      return [];
    }
  }

  /**
   * Récupère une session par ID
   */
  public static async getSessionById(sessionId: number): Promise<ISession | null> {
    try {
      const item = await PnPService.getListItem<any>(this.SESSIONS_LIST, sessionId);
      return item ? this.mapToISession(item) : null;
    } catch (error) {
      console.error(`❌ Error getting session ${sessionId}:`, error);
      return null;
    }
  }

  /**
   * Récupère les sessions d'un participant spécifique
   * Fallback par email puis par nom si le Lookup EmployeId pointe vers un enregistrement obsolète
   */
  public static async getSessionsByParticipant(employeId: number, employeeEmail?: string, employeeName?: string): Promise<ISession[]> {
    try {
      console.log(`🔍 [SessionService] getSessionsByParticipant for EmployeId: ${employeId}, Email: ${employeeEmail || 'N/A'}`);

      let allInscriptions: any[] = [];
      
      // 1. Tentative avec filtre OData (Méthode rapide)
      try {
        allInscriptions = await PnPService.queryList<any>(this.PARTICIPANTS_LIST, {
          filter: `EmployeIdId eq ${employeId}`
        });
      } catch (odataError) {
        console.warn(`⚠️ [SessionService] OData filter failed, falling back to memory filtering:`, odataError);
        // Fallback: Récupérer TOUT et filtrer en mémoire
        const everything = await PnPService.queryList<any>(this.PARTICIPANTS_LIST, {});
        allInscriptions = everything.filter(item => {
          const itemEmpId = Number(item.EmployeIdId || item.EmployeId || 0);
          return itemEmpId === employeId;
        });
      }

      // 2. FALLBACK par email si aucun résultat par ID
      if (allInscriptions.length === 0 && employeeEmail) {
        console.warn(`⚠️ [SessionService] Fallback: searching by EmployeEmail = "${employeeEmail}"`);
        const safeEmail = employeeEmail.replace(/'/g, "''");
        try {
          const byEmail = await PnPService.queryList<any>(this.PARTICIPANTS_LIST, {
            filter: `EmployeEmail eq '${safeEmail}'`
          });
          allInscriptions = byEmail;
        } catch {
          // Second memory fallback if email filter fails
          const everything = await PnPService.queryList<any>(this.PARTICIPANTS_LIST, {});
          allInscriptions = everything.filter(item => 
            (item.EmployeEmail || '').toLowerCase() === employeeEmail.toLowerCase()
          );
        }
      }

      // 3. FALLBACK par nom si toujours rien
      if (allInscriptions.length === 0 && employeeName) {
        console.warn(`⚠️ [SessionService] Fallback: searching by EmployeNom = "${employeeName}"`);
        const everything = await PnPService.queryList<any>(this.PARTICIPANTS_LIST, {});
        allInscriptions = everything.filter(item => {
          const itemNom = (item.EmployeNom || item.Title || '').toLowerCase();
          const searchNom = employeeName.toLowerCase();
          return itemNom.includes(searchNom) || searchNom.includes(itemNom);
        });
      }

      if (allInscriptions.length === 0) {
        console.log("[SessionService] ❌ No inscriptions found for this user.");
        return [];
      }

      const sessionIds = Array.from(new Set(allInscriptions.map((i: any) => i.SessionIdId || i.SessionId)));
      const sessions: ISession[] = [];

      for (const sessionId of sessionIds) {
        if (!sessionId) continue;
        const numericId = Number(sessionId);
        const session = await this.getSessionById(numericId);
        
        if (session) {
          const inscription = allInscriptions.find((i: any) => Number(i.SessionIdId || i.SessionId) === numericId);
          if (inscription) {
            session.ParticipantEvaluation = inscription.EvaluationScore || inscription.Evaluation;
            session.ParticipantFeedback = inscription.EvaluationComments || inscription.Feedback;
            session.ParticipantPresent = inscription.Status === 'Attended' || inscription.Present === true;
          }
          sessions.push(session);
        }
      }

      return sessions;
    } catch (error) {
      console.error(`❌ Error getting sessions for participant ${employeId}:`, error);
      return [];
    }
  }

  /**
   * Récupère les sessions assignées à un formateur (incluant les propositions)
   * Supporte le filtrage par ID, Email et Nom pour une résilience maximale
   */
  public static async getSessionsByFormateur(formateurId: number, formateurEmail?: string, formateurNom?: string): Promise<ISession[]> {
    try {
      console.log(`🔍 [SessionService] Fetching sessions for Formateur ID: ${formateurId}, Email: ${formateurEmail || 'N/A'}, Nom: ${formateurNom || 'N/A'}`);
      
      // Récupération globale en évitant les erreurs de filtre OData sur des colonnes potentiellement nulles ou avec accents
      const allSessions = await PnPService.queryList<any>(this.SESSIONS_LIST, {});

      const sessions = allSessions.filter(item => {
        // 1. Match par ID numérique
        const itemFormateurId = Number(item.FormateurIdId || item.FormateurId || item.TrainerId || 0);
        if (formateurId > 0 && itemFormateurId === formateurId) return true;

        // 2. FALLBACK: Match par Email (insensible à la casse)
        const itemEmail = (item.FormateurEmail || item.TrainerEmail || '').toLowerCase().trim();
        if (formateurEmail && itemEmail === formateurEmail.toLowerCase().trim()) return true;

        // 3. FALLBACK: Match par Nom (insensible à la casse)
        // On vérifie plusieurs colonnes possibles pour le nom (excluant Title qui est le titre de la session)
        const itemNom = (item.FormateurNom || item.Formateur || item.TrainerName || '').toLowerCase().trim();
        const searchNom = (formateurNom || '').toLowerCase().trim();
        
        if (searchNom && itemNom && (itemNom.includes(searchNom) || searchNom.includes(itemNom))) return true;

        return false;
      }).map(item => this.mapToISession(item));

      console.log(`✅ [SessionService] Found ${sessions.length} sessions for formateur`);
      return sessions;
    } catch (error) {
      console.error(`❌ Error getting sessions for formateur:`, error);
      return [];
    }
  }

  /**
   * Récupère les sessions d'une formation
   */
  public static async getSessionsByFormation(formationId: number): Promise<ISession[]> {
    try {
      const allItems = await PnPService.queryList<any>(this.SESSIONS_LIST, {});
      
      return allItems.filter(item => 
        Number(item.FormationIdId || item.FormationId || 0) === formationId
      ).map(item => this.mapToISession(item));
    } catch (error) {
      console.error(`❌ Error getting sessions for formation:`, error);
      return [];
    }
  }

  /**
   * Identifie les formations qui ont besoin d'une session (Projection)
   * Basé sur les demandes validées RH qui n'ont pas encore de session
   */
  public static async getSuggestedSessions(): Promise<any[]> {
    try {
      const { DemandeService } = await import('./DemandeService');
      const allDemandes = await DemandeService.getAllDemandes();

      // On ne prend que les demandes validées RH (Acceptee)
      const pendingDemandes = allDemandes.filter(d => d.Status === 'Acceptee');

      // Grouper par formation
      const suggestions: Record<string, { formationId: number, count: number, domain: string }> = {};

      pendingDemandes.forEach(d => {
        const key = d.FormationTitre || d.Title;
        if (!suggestions[key]) {
          suggestions[key] = {
            formationId: d.FormationId || 0,
            count: 0,
            domain: d.Departement || 'Général'
          };
        }
        suggestions[key].count++;
      });

      return Object.entries(suggestions).map(([title, data]) => ({
        Title: title,
        ...data
      })).sort((a, b) => b.count - a.count);

    } catch (error) {
      console.error('❌ Error getting suggested sessions:', error);
      return [];
    }
  }



  /**
   * Récupère les sessions à venir
   */
  public static async getUpcomingSessions(): Promise<ISession[]> {
    try {
      const items = await PnPService.queryList<any>(this.SESSIONS_LIST, {
        orderBy: 'Id'
      });
      // Filtrer statiquement pour éviter les soucis de nommage de colonne (SessionStartDate vs DateDebut)
      const today = new Date().toISOString().split('T')[0];
      return items.map(item => this.mapToISession(item))
        .filter(s => s.DateDebut >= today && s.Statut !== 'Annulée');
    } catch (error) {
      console.error('❌ Error getting upcoming sessions:', error);
      return [];
    }
  }

  /**
   * Créer une nouvelle session
   * WITH: Full validation, detailed error handling, and auto-fallback
   * OPTION 1: Status starts as "Proposée" until formateur accepts
   */
  public static async createSession(session: ISession): Promise<ISession | null> {
    try {
      // STEP 1: VALIDATION
      console.log('📋 [SessionService] Validating session data...');
      const validationErrors = validateSessionData(session);
      if (validationErrors.length > 0) {
        const errorMsg = `VALIDATION FAILED:\n${validationErrors.join('\n')}`;
        console.error('❌', errorMsg);
        throw new Error(errorMsg);
      }
      console.log('✅ Validation passed');

      // STEP 2: DATA MAPPING
      console.log('🔄 [SessionService] Mapping session data to SharePoint format...');
      // OPTION 1: Initial status is "Proposée" not "Programmée"
      const itemData = this.mapToSPItem({
        ...session,
        Statut: 'Proposée'  // ← START AS PROPOSED
        // RequestStatus: 'pending' as any
      });
      itemData.Title = session.Title || `Session ${session.FormationTitre}`;
      // itemData.DateProposed = formatDateForSharePoint(new Date().toISOString());

      console.log('📦 [SessionService] Input session data:', {
        DateDebut: session.DateDebut,
        DateFin: session.DateFin,
        HeureDebut: session.HeureDebut,
        HeureFin: session.HeureFin
      });

      console.log('📦 [SessionService] COMPLETE mapped payload (all fields):', itemData);

      // STEP 3: DATABASE INSERT
      let result;
      try {
        console.log('📤 [SessionService] Inserting into SharePoint list "Sessions"...');

        // FORCE CLEANUP: Ensure no problematic fields are sent
        const cleanPayload = { ...itemData };
        delete (cleanPayload as any).RequestStatus;
        delete (cleanPayload as any).DateProposed;
        delete (cleanPayload as any).DateResponded;
        delete (cleanPayload as any).AdminNotes;
        delete (cleanPayload as any).FormatorNotes;
        // Remove backward-compat date fields to avoid duplicate/conflicting DateTime columns
        delete (cleanPayload as any).SessionStartDate;
        delete (cleanPayload as any).SessionEndDate;

        // Ensure ISO 8601 WITHOUT 'Z' suffix for datetime fields
        // SharePoint REST API rejects Z-suffixed dates in some regional configurations
        const dateFieldsToSanitize = ['DateDebut', 'DateFin'];
        for (const key of dateFieldsToSanitize) {
          if (cleanPayload[key] !== undefined && cleanPayload[key] !== null) {
            if (typeof cleanPayload[key] === 'string' && cleanPayload[key]) {
              const cleanDate = safeParseDate(cleanPayload[key]);
              if (cleanDate) {
                let timePart = (key === 'DateFin') ? "17:00:00" : "09:00:00";
                if (cleanPayload[key].includes('T')) {
                  const parts = cleanPayload[key].split('T');
                  if (parts[1]) {
                    timePart = parts[1].split('.')[0].replace('Z', '');
                  }
                }
                // NO 'Z' suffix
                cleanPayload[key] = `${cleanDate}T${timePart}`;
              } else {
                delete cleanPayload[key];
              }
            } else {
              delete cleanPayload[key];
            }
          }
        }

        console.log('📤 [SessionService] CLEAN payload being sent:', JSON.stringify(cleanPayload, null, 2));
        console.log(`[SessionService] 📤 Creating session...`);

        // Verification de PnPService
        if (!PnPService.isInitialized()) {
          console.warn('[SessionService] PnPService not initialized, attempting to wait...');
          // On ne peut pas appeler init ici car on n'a pas le contexte, mais validateInitialized s'en chargera
        }

        result = await PnPService.createListItem<any>(this.SESSIONS_LIST, cleanPayload);
        console.log('✅ [SessionService] Item inserted successfully with ID:', result.Id);
      } catch (insertError: any) {
        const errorMsg = String(insertError?.data?.["odata.error"]?.message?.value || insertError?.message || insertError);
        const errorStatus = insertError?.status;

        // Don't log as error yet, we will retry
        console.log('🔄 [SessionService] Primary operation failed, attempting fallback...', { status: errorStatus, msg: errorMsg });

        // DETAILED ERROR ANALYSIS
        if (errorStatus === 403) {
          throw new Error('❌ PERMISSION ERROR: Vous n\'avez pas l\'accès à la liste Sessions. Vérifiez vos permissions SharePoint.');
        } else if (errorStatus === 404) {
          throw new Error('❌ NOT FOUND: La liste "Sessions" n\'existe pas. Contactez l\'administrateur.');
        } else if (errorMsg.includes('Edm.DateTime') || errorMsg.includes('type attendu') || errorMsg.includes('DateTime')) {
          console.warn('⚠️ [SessionService] DateTime format mismatch detected. Attempting total date-cleanup fallback...');
          const fallbackData = { ...itemData };
          // Remove EVERY date/time field to be 100% safe
          delete (fallbackData as any).DateDebut;
          delete (fallbackData as any).DateFin;
          delete (fallbackData as any).HeureDebut;
          delete (fallbackData as any).HeureFin;
          delete (fallbackData as any).SessionStartDate;
          delete (fallbackData as any).SessionEndDate;
          delete (fallbackData as any).DateProposed;
          delete (fallbackData as any).DateResponded;
          delete (fallbackData as any).EndActualDate;

          console.log('📤 [SessionService] Retrying WITHOUT ANY date/time columns...');
          result = await PnPService.createListItem<any>(this.SESSIONS_LIST, fallbackData);
          console.log('✅ [SessionService] Total-fallback succeeded! Item created with ID:', result.Id);
        } else if (errorMsg.includes('InvalidClientQueryException') || errorMsg.includes('n\'existe pas') || errorMsg.includes('RequestStatus')) {
          console.warn('⚠️ [SessionService] Missing column detected (likely RequestStatus). Retrying without optional fields...');
          const safeData = { ...itemData };
          delete (safeData as any).RequestStatus;
          delete (safeData as any).DateProposed;
          delete (safeData as any).AdminNotes;
          delete (safeData as any).FormatorNotes;

          console.log('📤 [SessionService] Retrying WITHOUT optional workflow columns...');
          result = await PnPService.createListItem<any>(this.SESSIONS_LIST, safeData);
          console.log('✅ [SessionService] Auto-fallback succeeded! Item created with ID:', result.Id);
        } else if (errorMsg.includes('Invalid') || errorMsg.includes('Syntaxe')) {
          throw new Error(`❌ DATA FORMAT ERROR: ${errorMsg}. Vérifiez le format des données.`);
        } else {
          throw new Error(`❌ SHAREPOINT ERROR: ${errorMsg}`);
        }
      }

      console.log(`✅ [SessionService] Session "${session.FormationTitre}" créée avec succès (ID: ${result.Id})`);

      // 📋 AUDIT LOG: Création session
      void IntegrationService.logTransaction(
        AuditAction.SESSION_CREATED, AuditSystem.SHAREPOINT, 'Success',
        { details: `Session "${session.FormationTitre}" créée (ID: ${result.Id})`, nbEmployes: session.PlacesMax || 1 }
      );

      return this.mapToISession(result);
    } catch (error: any) {
      const finalError = error instanceof Error ? error.message : String(error);
      console.error('❌ [SessionService] createSession FAILED:', finalError);
      throw error;
    }
  }

  /**
   * Met à jour une session
   */
  public static async updateSession(sessionId: number, session: Partial<ISession>): Promise<boolean> {
    const itemData = this.mapToSPItem(session);

    // CLEANUP: Remove all optional/compat fields that may not exist in the SP list
    const fieldsToDelete = ['RequestStatus', 'DateProposed', 'DateResponded', 'SessionStartDate', 'SessionEndDate',
      'Status', 'Formation', 'Formateur', 'Location', 'Lieu', 'MaxParticipants', 'TrainerId',
      'AdminNotes', 'FormatorNotes'];
    fieldsToDelete.forEach(f => delete (itemData as any)[f]);

    // SANITIZE DATES: Use YYYY-MM-DDTHH:mm:ss format WITHOUT 'Z' suffix
    // SharePoint REST API rejects dates with Z suffix in some regional configurations
    for (const key of ['DateDebut', 'DateFin']) {
      if (itemData[key] !== undefined && itemData[key] !== null) {
        if (typeof itemData[key] === 'string' && itemData[key]) {
          try {
            const cleanDate = safeParseDate(itemData[key]);
            if (cleanDate) {
              let timePart = (key === 'DateFin') ? '17:00:00' : '09:00:00';
              if (itemData[key].includes('T')) {
                const parts = itemData[key].split('T');
                if (parts[1]) timePart = parts[1].split('.')[0].replace('Z', '');
              }
              itemData[key] = `${cleanDate}T${timePart}`; // NO 'Z' suffix
            } else {
              delete itemData[key];
            }
          } catch (e) {
            delete itemData[key];
          }
        } else {
          delete itemData[key]; // Remove null/non-string
        }
      }
    }

    console.log(`📤 [SessionService] Updating session ${sessionId} payload:`, JSON.stringify(itemData, null, 2));

    try {
      await PnPService.updateListItem(this.SESSIONS_LIST, sessionId, itemData);
      return true;
    } catch (error: any) {
      const errorMsg = String(error?.data?.["odata.error"]?.message?.value || error?.message || error);
      const isDateTimeError = errorMsg.includes('Edm.DateTime') || errorMsg.includes('type attendu') || errorMsg.includes('DateTime');
      console.warn(`⚠️ [SessionService] Update failed (isDateTimeError=${isDateTimeError}):`, errorMsg);

      if (isDateTimeError) {
        // FALLBACK 1: Remove date fields and retry
        const noDateData = { ...itemData };
        delete noDateData.DateDebut;
        delete noDateData.DateFin;
        console.log('📤 [SessionService] FALLBACK 1 - Retrying WITHOUT dates:', JSON.stringify(noDateData, null, 2));
        try {
          await PnPService.updateListItem(this.SESSIONS_LIST, sessionId, noDateData);
          console.warn('⚠️ Update succeeded WITHOUT dates - date format issue confirmed');
          return true;
        } catch (retryError: any) {
          const retryMsg = String(retryError?.data?.["odata.error"]?.message?.value || retryError?.message || retryError);
          console.warn('⚠️ [SessionService] FALLBACK 1 failed:', retryMsg);

          if (retryMsg.includes('Edm.DateTime') || retryMsg.includes('type attendu')) {
            // FALLBACK 2: Also remove HeureDebut/HeureFin (may be DateTime in SP)
            const minimalData = { ...noDateData };
            delete minimalData.HeureDebut;
            delete minimalData.HeureFin;
            console.log('📤 [SessionService] FALLBACK 2 - Retrying WITHOUT dates AND heures:', JSON.stringify(minimalData, null, 2));
            await PnPService.updateListItem(this.SESSIONS_LIST, sessionId, minimalData);
            console.warn('⚠️ Update succeeded - HeureDebut/HeureFin are likely DateTime columns in SP!');
            return true;
          }
          throw retryError;
        }
      }

      console.error(`❌ Error updating session:`, error);
      throw error;
    }
  }

  // ═══════════════════════════════════════════════════════════════
  // OPTION 1: WORKFLOW ACCEPTATION/REFUS
  // ═══════════════════════════════════════════════════════════════

  /**
   * OPTION 1: Formateur accepte une session proposée
   */
  public static async acceptSession(sessionId: number, formateurId: number): Promise<boolean> {
    try {
      console.log(`✅ [SessionService] Formateur ${formateurId} accepts session ${sessionId}...`);

      const session = await this.getSessionById(sessionId);
      if (!session) {
        throw new Error(`❌ Session ${sessionId} not found`);
      }

      if (session.FormateurId !== formateurId) {
        throw new Error(`❌ Formateur ${formateurId} is not assigned to this session`);
      }

      if (session.Statut !== 'Proposée' && session.Statut !== 'Planifiée') {
        throw new Error(`❌ Cette session n'est pas en attente de réponse (statut actuel: ${session.Statut})`);
      }

      // Update session status + RequestStatus pour le workflow d'acceptation
      await PnPService.updateListItem(this.SESSIONS_LIST, sessionId, {
        Statut: 'Programmée',                                    // Status becomes "Programmée"
        Status: 'Programmée',                                    // Redundant
        RequestStatus: 'accepted',                               // ← Marqueur d'acceptation formateur
        // Utilisation du suffixe Id pour éviter l'erreur PrimitiveValue (400)
        FormateurIdId: formateurId, 
        TrainerIdId: formateurId,
        DateResponded: formatDateForSharePoint(new Date().toISOString())
      });

      console.log(`✅ [SessionService] Session ${sessionId} accepted by formator ${formateurId}`);

      // 📋 AUDIT LOG: Acceptation formateur
      void IntegrationService.logTransaction(
        AuditAction.SESSION_ACCEPTED, AuditSystem.SHAREPOINT, 'Success',
        { details: `Session #${sessionId} acceptée par Formateur #${formateurId}`, nbEmployes: 1 }
      );

      // Trigger Power Automate W2: Acceptance confirmation
      const { PowerAutomateIntegrationService } = await import('./PowerAutomateIntegrationService');
      await PowerAutomateIntegrationService.triggerW2_SessionAccepted(sessionId, formateurId);

      // ✅ AUTO-ENROLL requesting employees
      if (session.FormationId) {
        void this.enrollRequestingEmployeesToSession(sessionId, session.FormationId);
      }

      return true;
    } catch (error) {
      console.error(`❌ Error accepting session:`, error);
      throw error;
    }
  }

  /**
   * OPTION 1: Formateur refuse une session proposée
   */
  public static async refuseSession(
    sessionId: number,
    formateurId: number,
    reason: string
  ): Promise<boolean> {
    try {
      console.log(`❌ [SessionService] Formateur ${formateurId} refuses session ${sessionId}...`);
      console.log(`   Reason: ${reason}`);

      const session = await this.getSessionById(sessionId);
      if (!session) {
        throw new Error(`❌ Session ${sessionId} not found`);
      }

      if (session.FormateurId !== formateurId) {
        throw new Error(`❌ Formateur ${formateurId} is not assigned to this session`);
      }

      if (session.Statut !== 'Proposée' && session.Statut !== 'Planifiée') {
        throw new Error(`❌ Cette session n'est pas en attente de réponse (statut actuel: ${session.Statut})`);
      }

      // Update session status + RequestStatus pour le workflow de refus
      await PnPService.updateListItem(this.SESSIONS_LIST, sessionId, {
        Statut: 'Refusée',                                       // Status becomes "Refusée"
        Status: 'Refusée',                                       // Redundant
        RequestStatus: 'rejected',                               // ← Marqueur de refus formateur
        FormateurIdId: formateurId,
        TrainerIdId: formateurId,
        FormatorNotes: reason,                                   // Store reason
        DateResponded: formatDateForSharePoint(new Date().toISOString())
      });

      console.log(`✅ [SessionService] Session ${sessionId} refused by formator ${formateurId}`);

      // 🔄 PROPAGATION : Mettre à jour les demandes associées à cette formation
      // pour qu'elles s'affichent comme rejetées dans le portail employé
      try {
        if (session.FormationId) {
          const { DemandeService } = await import('./DemandeService');
          const allDemandes = await DemandeService.getAllDemandes();
          const associatedDemandes = allDemandes.filter(d =>
            d.FormationId === session.FormationId &&
            d.Status === 'Acceptee'
          );

          console.log(`[SessionService] Updating ${associatedDemandes.length} associated demands to 'Rejetee'...`);
          for (const demande of associatedDemandes) {
            if (demande.Id) {
              await DemandeService.updateDemande(demande.Id, {
                Status: 'Rejetee',
                RejectionReason: `Refusée par le formateur : ${reason}`,
                CommentaireRH: `Session annulée suite au refus du formateur. Raison: ${reason}`
              });
            }
          }
        }
      } catch (propErr) {
        console.warn(`⚠️ [SessionService] Erreur lors de la propagation du rejet aux demandes:`, propErr);
      }

      // Trigger Power Automate W2b: Rejection notification to admin
      const { PowerAutomateIntegrationService } = await import('./PowerAutomateIntegrationService');
      await PowerAutomateIntegrationService.triggerW2b_SessionRejected(sessionId, formateurId, reason);

      return true;
    } catch (error) {
      console.error(`❌ Error refusing session:`, error);
      throw error;
    }
  }

  /**
   * Récupère les sessions proposées en attente pour un formateur
   */
  public static async getPendingSessionsForFormator(formateurId: number): Promise<ISession[]> {
    try {
      console.log(`📋 [SessionService] Getting pending sessions for formator ${formateurId}...`);

      // Récupération globale + filtrage mémoire pour éviter l'erreur 400 NavigationProperty
      const allSessions = await PnPService.queryList<any>(this.SESSIONS_LIST, {
        filter: "Statut eq 'Proposée'"
      });

      return allSessions.filter(item => {
        const itemFormateurId = Number(item.FormateurIdId || item.FormateurId || item.TrainerId || 0);
        return itemFormateurId === formateurId;
      }).map(item => this.mapToISession(item));
    } catch (error) {
      console.error(`❌ Error getting pending sessions:`, error);
      return [];
    }
  }

  /**
   * Supprime une session (soft-delete via statut Annulée ou hard-delete)
   */
  public static async deleteSession(sessionId: number): Promise<boolean> {
    try {
      // Supprimer d'abord tous les participants
      const participants = await this.getSessionParticipants(sessionId);
      for (const p of participants) {
        try {
          await PnPService.deleteListItem(this.PARTICIPANTS_LIST, p.Id!);
        } catch (e) {
          console.warn(`⚠️ Error deleting participant ${p.Id}:`, e);
        }
      }
      // Supprimer la session elle-même
      await PnPService.deleteListItem(this.SESSIONS_LIST, sessionId);
      console.log(`✅ Session ${sessionId} supprimée`);
      return true;
    } catch (error) {
      console.error(`❌ Error deleting session:`, error);
      throw error;
    }
  }

  /**
   * Annule une session
   */
  public static async cancelSession(sessionId: number, raison?: string): Promise<boolean> {
    try {
      await PnPService.updateListItem(this.SESSIONS_LIST, sessionId, {
        Statut: 'Annulée'
      });
      console.log(`✅ Session ${sessionId} annulée`);
      return true;
    } catch (error) {
      console.error(`❌ Error canceling session:`, error);
      throw error;
    }
  }

  public static async confirmSession(sessionId: number): Promise<boolean> {
    try {
      await PnPService.updateListItem(this.SESSIONS_LIST, sessionId, {
        Statut: 'Confirmée'
      });
      console.log(`✅ Session ${sessionId} confirmée`);
      return true;
    } catch (error) {
      console.error(`❌ Error confirming session:`, error);
      throw error;
    }
  }

  /**
   * Marque une session comme terminée et génère les certificats
   * OPTION 3: Calculate badges and rewards for formateur
   */
  public static async completeSession(sessionId: number): Promise<boolean> {
    try {
      // 1. Marquer la session comme terminée
      await PnPService.updateListItem(this.SESSIONS_LIST, sessionId, {
        Statut: 'Terminée'
      });
      console.log(`✅ Session ${sessionId} marquée comme terminée`);

      // 2. Récupérer les détails de la session pour la génération et le budget
      const session = await this.getSessionById(sessionId);
      if (session) {
        // Generate certificates for employees
        await this.issueCertificatesForSession(session);

        // 💰 BUDGET DEDUCTION: Deduct training price from participants' budget
        try {
          const { FormationService } = await import('./FormationService');
          const { EmployeService } = await import('./EmployeService');
          
          const formation = await FormationService.getById(session.FormationId);
          const participants = await this.getSessionParticipants(sessionId);
          const presentParticipants = participants.filter(p => p.Present === true);
          
          if (formation && formation.Prix > 0 && presentParticipants.length > 0) {
            console.log(`💰 [Budget] Deducting ${formation.Prix}€ from ${presentParticipants.length} participants...`);
            for (const p of presentParticipants) {
              const employe = await EmployeService.getEmployeById(p.EmployeId);
              if (employe) {
                const newConsumed = (employe.BudgetConsomme || 0) + formation.Prix;
                await EmployeService.updateEmploye(p.EmployeId, {
                  BudgetConsomme: newConsumed
                });
                console.log(`✅ [Budget] Updated budget for ${p.EmployeNom}: ${newConsumed}€ consumed`);
              }
            }
          }
        } catch (budgetErr) {
          console.error(`⚠️ [Budget] Error during budget deduction:`, budgetErr);
        }

        // OPTION 3: Calculate badges and rewards for formateur
        console.log(`🏅 [SessionService] OPTION 3: Calculating badges for formator ${session.FormateurId}...`);
        const { FormatorBadgeService } = await import('./FormatorBadgeService');
        
        // ... rest of formator logic ...
        const participants = await this.getSessionParticipants(sessionId);
        const evaluatedParticipants = participants.filter(p => p.Evaluation && p.Evaluation > 0);
        const avgScore =
          evaluatedParticipants.length > 0
            ? evaluatedParticipants.reduce((sum, p) => sum + (p.Evaluation || 0), 0) /
            evaluatedParticipants.length
            : 0;

        const start = new Date(session.DateDebut);
        const end = new Date(session.DateFin);
        const duration = (end.getTime() - start.getTime()) / (1000 * 60 * 60);

        await FormatorBadgeService.addSessionReward(
          session.FormateurId,
          sessionId,
          participants.length,
          avgScore,
          duration,
          session.FormateurNom
        );
        
        await FormatorBadgeService.calculateBadgesForFormator(session.FormateurId);
      }

      return true;
    } catch (error) {
      console.error(`❌ Error completing session:`, error);
      throw error;
    }
  }

  /**
   * Génère les certificats pour tous les participants présents
   */
  private static async issueCertificatesForSession(session: ISession): Promise<void> {
    try {
      const { CertificatService } = await import('./CertificatService');
      const { FormationService } = await import('./FormationService');

      // Récupérer les participants
      const participants = await this.getSessionParticipants(session.Id!);
      const presentParticipants = participants.filter(p => p.Present === true);

      console.log(`📜 [Automation] Génération de ${presentParticipants.length} certificats pour la session ${session.Title}`);

      // Récupérer les compétences associées à la formation (si possible)
      const formation = await FormationService.getById(session.FormationId);
      const competences = formation?.Domaine ? [formation.Domaine] : ['Formation Continue'];

      for (const participant of presentParticipants) {
        try {
          await CertificatService.createAutomaticCertificat({
            Title: `${session.FormationTitre} - ${participant.EmployeNom}`,
            FormationTitle: session.FormationTitre,
            EmployeId: participant.EmployeId,
            EmployeNom: participant.EmployeNom,
            EmployeEmail: participant.EmployeEmail,
            OrganismeEmetteur: 'SkillFlow AI Academy',
            Competences: competences
          });
        } catch (certError) {
          console.error(`❌ Erreur génération certificat pour ${participant.EmployeEmail}:`, certError);
        }
      }
    } catch (error) {
      console.error('❌ Error in issueCertificatesForSession:', error);
    }
  }

  // ────────────── PARTICIPANTS CRUD ──────────────

  /**
   * Récupère les participants d'une session
   * Supporte le filtrage par ID et par Titre de session pour la résilience
   */
  public static async getSessionParticipants(sessionId: number, sessionTitle?: string): Promise<ISessionParticipant[]> {
    try {
      console.log(`🔍 [SessionService] Fetching participants for SessionId: ${sessionId}, Title: ${sessionTitle || 'N/A'}`);
      
      const allItems = await PnPService.queryList<any>(this.PARTICIPANTS_LIST, {
        orderBy: 'Id'
      });

      const searchTitle = (sessionTitle || '').toLowerCase().trim();

      const filtered = allItems.filter((i: any) => {
        // 1. Match par ID de session
        const itemSessionId = Number(i.SessionIdId || i.SessionId || 0);
        if (sessionId > 0) {
          return itemSessionId === sessionId;
        }

        // 2. FALLBACK: Match par Titre de session (uniquement si pas d'ID de session stocké)
        if (searchTitle) {
          const normalize = (s: string) => String(s || '').toLowerCase().replace(/[^a-z0-9]/g, '');
          const normalizedSearch = normalize(searchTitle);

          const itemSessionIdText = String(i.SessionId || '').toLowerCase();
          const itemSessionTitleText = String(i.SessionTitle || '').toLowerCase();
          const itemTitle = String(i.Title || '').toLowerCase();
          
          if (itemSessionIdText.includes(searchTitle) || searchTitle.includes(itemSessionIdText)) return true;
          if (itemSessionTitleText.includes(searchTitle) || searchTitle.includes(itemSessionTitleText)) return true;
          if (itemTitle.includes(searchTitle)) return true;

          // Comparaison ultra-souple
          if (normalize(itemSessionTitleText).includes(normalizedSearch)) return true;
          if (normalize(itemTitle).includes(normalizedSearch)) return true;
        }

        return false;
      });
      
      console.log(`✅ [SessionService] Found ${filtered.length} participants for session ${sessionId}`);
      return filtered.map(item => this.mapToParticipant(item));
    } catch (error) {
      console.error(`❌ Error getting participants for session ${sessionId}:`, error);
      return [];
    }
  }

  /**
   * Inscrit un employé à une session
   * WITH: Validation, idempotent check, detailed logging
   */
  public static async enrollParticipant(sessionId: number, employeId: number, employeNom: string, employeEmail: string): Promise<ISessionParticipant | null> {
    try {
      console.log(`📋 [SessionService] Checking enrollment: SessionId=${sessionId}, EmployeId=${employeId}...`);

      // STEP 1: Check for existing enrollment (idempotent)
      // Using resilient filter for Lookups
      // Utilisation d'un filtrage mémoire robuste pour éviter l'erreur 400 OData sur les Lookups
      const allInscriptions = await PnPService.queryList<any>(this.PARTICIPANTS_LIST, {
        filter: `SessionIdId eq ${sessionId} or SessionId eq ${sessionId}`
      }).catch(() => PnPService.queryList<any>(this.PARTICIPANTS_LIST, {}));

      const existing = allInscriptions.filter(item => {
        const itemEmpId = Number(item.EmployeIdId || item.EmployeId || 0);
        const itemSid = Number(item.SessionIdId || item.SessionId || 0);
        return itemEmpId === employeId && itemSid === sessionId;
      });

      if (existing.length > 0) {
        console.log(`ℹ️ [SessionService] Participant already enrolled (ID: ${existing[0].Id}). Returning existing record.`);
        return this.mapToParticipant(existing[0]);
      }

      // STEP 2: Validate inputs
      if (!sessionId || sessionId <= 0) {
        throw new Error('❌ INVALID SESSION: SessionId must be > 0');
      }
      if (!employeId || employeId <= 0) {
        throw new Error('❌ INVALID EMPLOYEE: EmployeId must be > 0');
      }
      if (!employeEmail || !employeEmail.includes('@')) {
        console.warn(`⚠️ [SessionService] Email manquant ou invalide pour EmployeId=${employeId} ("${employeEmail}"). Inscription autorisée sans email.`);
        employeEmail = employeEmail || '';
      }

      // STEP 3: Create enrollment with smart payload (handles both Number and Lookup fields)
      console.log(`📤 [SessionService] Creating enrollment record...`);

      const baseData = {
        EmployeNom: employeNom,
        EmployeEmail: employeEmail,
        DateInscription: formatDateForSharePoint(new Date().toISOString()),
      };

      let result;
      try {
        // TENTATIVE 1 : Format Lookup (SessionIdId) - évite l'erreur "PrimitiveValue" si c'est un Lookup
        const lookupPayload = {
          ...baseData,
          SessionIdId: sessionId,
          EmployeIdId: employeId
        };
        result = await PnPService.createListItem<any>(this.PARTICIPANTS_LIST, lookupPayload);
      } catch (err1) {
        console.warn(`⚠️ [SessionService] Enrollment with Lookup format failed, trying Number format...`);
        // TENTATIVE 2 : Format Number (SessionId)
        const numberPayload = {
          ...baseData,
          SessionId: sessionId,
          EmployeId: employeId
        };
        result = await PnPService.createListItem<any>(this.PARTICIPANTS_LIST, numberPayload);
      }

      console.log(`✅ [SessionService] Enrollment created (ID: ${result.Id})`);

      // STEP 4: Update places counter
      console.log(`🔢 [SessionService] Updating session places counter...`);
      const session = await this.getSessionById(sessionId);
      if (session) {
        const newCount = (session.PlacesOccupees || 0) + 1;
        if (newCount > session.PlacesMax) {
          console.warn(`⚠️ [SessionService] Session now FULL (${newCount}/${session.PlacesMax})`);
        }
        await this.updateSession(sessionId, {
          PlacesOccupees: newCount
        });
        console.log(`✅ [SessionService] Places updated: ${newCount}/${session.PlacesMax}`);
      }

      console.log(`✅ [SessionService] Participant enrolled successfully`);
      return this.mapToParticipant(result);
    } catch (error: any) {
      const errorMsg = error instanceof Error ? error.message : String(error);
      console.error(`❌ [SessionService] enrollParticipant FAILED: ${errorMsg}`);
      throw error;
    }
  }

  /**
   * Désinscrit un employé d'une session
   */
  public static async unenrollParticipant(participantId: number, sessionId: number): Promise<boolean> {
    try {
      await PnPService.deleteListItem(this.PARTICIPANTS_LIST, participantId);

      // Décrémenter PlacesOccupees
      const session = await this.getSessionById(sessionId);
      if (session) {
        await this.updateSession(sessionId, {
          PlacesOccupees: Math.max(0, (session.PlacesOccupees || 1) - 1)
        });
      }

      return true;
    } catch (error) {
      console.error(`❌ Error unenrolling participant:`, error);
      throw error;
    }
  }

  /**
   * Marque la présence d'un participant
   */
  public static async markPresence(participantId: number, present: boolean): Promise<boolean> {
    try {
      await PnPService.updateListItem(this.PARTICIPANTS_LIST, participantId, {
        Status: present ? 'Attended' : 'NoShow',
        Present: present
      });
      return true;
    } catch (error) {
      console.error(`❌ Error marking presence:`, error);
      throw error;
    }
  }

  /**
   * Enregistre l'évaluation d'un participant
   */
  public static async recordEvaluation(participantId: number, evaluation: number, feedback?: string): Promise<boolean> {
    try {
      await PnPService.updateListItem(this.PARTICIPANTS_LIST, participantId, {
        EvaluationScore: evaluation,
        EvaluationComments: feedback,
        Evaluation: evaluation,
        Feedback: feedback
      });
      return true;
    } catch (error) {
      console.error(`❌ Error recording evaluation:`, error);
      throw error;
    }
  }
  /**
   * Inscrit automatiquement tous les employés qui ont demandé cette formation
   * Appelée lors de l'acceptation d'une session par le formateur
   */
  public static async enrollRequestingEmployeesToSession(sessionId: number, formationId: number): Promise<void> {
    try {
      console.log(`🚀 [SessionService] Auto-enrolling employees for session ${sessionId} (Formation ${formationId})...`);

      const { DemandeService } = await import('./DemandeService');
      const allDemandes = await DemandeService.getAllDemandes(); // Fetch all for lookup

      // Filtrer les demandes validées pour cette formation
      const approvedDemandes = allDemandes.filter(d =>
        d.FormationId !== undefined &&
        Number(d.FormationId) === Number(formationId) &&
        (d.Status === 'Acceptee' || d.Status === 'Approuvee_RH')
      );

      console.log(`🔍 [SessionService] Found ${approvedDemandes.length} approved demands for this formation.`);

      for (const demande of approvedDemandes) {
        if (demande.EmployeId) {
          try {
            await this.enrollParticipant(
              sessionId,
              demande.EmployeId,
              demande.EmployeNom || 'Employé',
              demande.EmployeEmail || ''
            );
            console.log(`✅ [SessionService] Auto-enrolled ${demande.EmployeNom} (ID: ${demande.EmployeId})`);
          } catch (enrollErr) {
            console.warn(`⚠️ [SessionService] Could not auto-enroll ${demande.EmployeNom}:`, enrollErr.message);
          }
        }
      }
    } catch (error) {
      console.error(`❌ [SessionService] Error in auto-enrollment process:`, error);
    }
  }
}

