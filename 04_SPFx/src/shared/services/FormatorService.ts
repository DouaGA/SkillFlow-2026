/**
 * FormatorService - Service centralisé pour opérations formateurs
 * 
 * Gère:
 * - Gestion des sessions
 * - Présences et absences
 * - Évaluations et scores
 * - Certificats
 * - Statistiques
 */

import { PnPService } from './PnPService';
import { formatDateForSharePoint, safeParseDate } from './SessionService';
import { CertificatPDFService } from './CertificatPDFService';
import {
  ISessionFormation,
  IEvaluation,
  ISessionFeedback,
  ICertificate,
  IFormatorDashboardStats,
  ISessionStats,
  IParticipantSession,
  IFormatorSession
} from './FormatorTypes';

export class FormatorService {
  /**
   * Initialise les listes spécifiques au formateur
   */
  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists('Evaluations', 'Évaluations des sessions de formation');
      const evalFields = [
        { name: 'SessionId', type: 'number' },
        { name: 'EmployeId', type: 'number' },
        { name: 'InscriptionId', type: 'number' },
        { name: 'DateEvaluation', type: 'datetime' },
        { name: 'ComprehensionScore', type: 'number' },
        { name: 'SkillAcquisitionScore', type: 'number' },
        { name: 'ParticipationScore', type: 'number' },
        { name: 'OverallScore', type: 'number' },
        { name: 'Feedback', type: 'multiline' },
        { name: 'Strengths', type: 'multiline' },
        { name: 'Improvements', type: 'multiline' },
        { name: 'FormateurId', type: 'number' }
      ];
      
      console.log('🏗️ [FormatorService] Initializing Evaluations columns...');
      for (const field of evalFields) {
        try {
          await PnPService.addFieldToList('Evaluations', field.name, field.type as any, false);
          console.log(`✅ Column ${field.name} created or verified.`);
        } catch (e) {
          console.warn(`⚠️ Column ${field.name} might already exist or failed.`);
        }
      }

      await PnPService.createListIfNotExists('SessionFeedback', 'Feedback global de la session par le formateur');
      const feedbackFields = [
        { name: 'SessionId', type: 'number' },
        { name: 'FormateurId', type: 'number' },
        { name: 'DateFeedback', type: 'datetime' },
        { name: 'MoyenneComprehension', type: 'number' },
        { name: 'MoyenneEngagement', type: 'number' },
        { name: 'DifficultyLevel', type: 'choice' },
        { name: 'TempsAdjustment', type: 'text' },
        { name: 'MaterialQuality', type: 'text' },
        { name: 'ParticipantFeedback', type: 'text' }
      ];
      for (const field of feedbackFields) {
        await PnPService.addFieldToList('SessionFeedback', field.name, field.type as any, false);
      }

      console.log('✅ FormatorService lists initialized');
      
      // Lancer la réparation des titres en arrière-plan
      this.fixEmptyEvaluationsTitles().catch(e => console.error(e));
      
    } catch (error) {
      console.error('❌ Error initializing formator lists:', error);
      throw error;
    }
  }

  /**
   * Fonction de maintenance pour réparer les évaluations sans titre
   */
  public static async fixEmptyEvaluationsTitles(): Promise<void> {
    try {
      console.log('🔧 [FormatorService] Checking for empty Evaluation titles...');
      // Récupérer les évaluations
      const evaluations = await PnPService.queryList('Evaluations', {
        orderBy: 'Id'
      });
      
      let fixedCount = 0;
      for (const evalItem of evaluations as any[]) {
        const currentTitle = evalItem.Title || '';
        if (currentTitle.trim() === '' || currentTitle === 'Entrez une valeur ici') {
          const newTitle = `Evaluation_Employe_${evalItem.EmployeId || 'Inconnu'}_Session_${evalItem.SessionId || 'Inconnue'}`;
          await PnPService.updateListItem('Evaluations', evalItem.Id, { Title: newTitle });
          console.log(`✅ Fixed Title for Evaluation ID ${evalItem.Id} -> ${newTitle}`);
          fixedCount++;
        }
      }
      
      if (fixedCount > 0) {
        console.log(`✅ [FormatorService] Successfully fixed ${fixedCount} empty evaluation titles.`);
      } else {
        console.log('👍 [FormatorService] No empty evaluation titles found.');
      }
    } catch (err) {
      console.error('❌ Error fixing empty evaluation titles:', err);
    }
  }

  /**
   * ===== SESSIONS =====
   */

  /**
   * Récupérer toutes les sessions du formateur
   */
  static async getFormatorsessions(
    formatorId: number,
    includeCompleted: boolean = true
  ): Promise<ISessionFormation[]> {
    try {
      // Récupération globale pour éviter les erreurs 400 OData sur les Lookups
      const allSessions = await PnPService.queryList('Sessions', {
        orderBy: 'DateDebut',
        ascending: false
      });
      
      const filtered = (allSessions as any[]).filter(item => {
        const itemFormateurId = Number(item.FormateurIdId || item.FormateurId || item.TrainerId || 0);
        const status = item.Statut || item.Status || '';
        
        // Match formateur
        if (itemFormateurId !== formatorId) return false;
        
        // Match status
        if (!includeCompleted) {
          return status !== 'Complétée' && status !== 'Terminée' && status !== 'Annulée' && status !== 'Refusée';
        }
        return status !== 'Refusée';
      });

      // ✅ FIX: Mapper correctement les items SP au lieu de cast brut
      return filtered.map((item: any) => ({
        Id: item.Id,
        FormationId: item.FormationIdId || item.FormationId || 0,
        FormationTitre: item.FormationTitre || item.Formation || item.Title || '',
        FormateurId: Number(item.FormateurIdId || item.FormateurId || item.TrainerId || 0),
        FormateurNom: item.FormateurNom || item.Formateur || '',
        DateDebut: item.DateDebut ? safeParseDate(item.DateDebut) || '' : '',
        DateFin: item.DateFin ? safeParseDate(item.DateFin) || '' : '',
        HeureDebut: item.HeureDebut || '09:00',
        HeureFin: item.HeureFin || '17:00',
        Location: item.Salle || item.Location || '',
        Salle: item.Salle || item.Location || '',
        MaxParticipants: item.PlacesMax || item.MaxParticipants || 0,
        CurrentParticipants: item.PlacesOccupees || item.CurrentParticipants || 0,
        Status: item.Statut || item.Status || 'Planifiée',
        Notes: item.Notes || ''
      })) as ISessionFormation[];
    } catch (error) {
      console.error('❌ Error fetching formator sessions:', error);
      throw error;
    }
  }

  /**
   * Un formateur prend en charge une formation (crée ou met à jour une session)
   */
  public static async takeChargeOfFormation(
    formationId: number, 
    formationTitre: string,
    formatorId: number, 
    formatorNom: string
  ): Promise<boolean> {
    try {
      console.log(`[FormatorService] Formateur ${formatorNom} taking charge of formation ${formationId}...`);

      // 1. Chercher s'il existe déjà une session planifiée SANS formateur pour cette formation
      const existingSessions = await PnPService.queryList('Sessions', {
        filter: `FormationId eq ${formationId} and (FormateurId eq 0 or FormateurId eq null) and Status eq 'Planifiée'`
      });

      if (existingSessions.length > 0) {
        const sessionId = existingSessions[0].Id;
        console.log(`[FormatorService] Found existing unassigned session ${sessionId}. Assigning...`);
        
        await PnPService.updateListItem('Sessions', sessionId, {
          FormateurId: formatorId,
          FormateurNom: formatorNom,
          TrainerId: formatorId // Rétro-compatibilité
        });
      } else {
        // 2. Créer une nouvelle session si aucune n'existe
        console.log(`[FormatorService] No unassigned session found. Creating new session...`);
        
        const now = new Date();
        const startDate = new Date(now.getTime() + 7 * 24 * 60 * 60 * 1000); // +7 jours
        const endDate = new Date(startDate.getTime() + 3 * 24 * 60 * 60 * 1000); // +3 jours (durée arbitraire)

        // Format dates as ISO 8601 strings for SharePoint (WITHOUT Z suffix)
        const startDateStr = formatDateForSharePoint(startDate.toISOString());
        const endDateStr = formatDateForSharePoint(endDate.toISOString());

        await this.createSession({
          FormationId: formationId,
          FormationTitre: formationTitre,
          FormateurId: formatorId,
          FormateurNom: formatorNom,
          DateDebut: startDateStr,
          DateFin: endDateStr,
          HeureDebut: '09:00',
          HeureFin: '17:30',
          Location: 'Salle à définir',
          MaxParticipants: 15,
          CurrentParticipants: 0,
          Status: 'Planifiée',
          Notes: `Prise en charge par ${formatorNom}`
        } as any);
      }

      return true;
    } catch (error) {
      console.error('❌ Error taking charge of formation:', error);
      throw error;
    }
  }

  /**
   * Récupérer sessions actuelles/en cours
   */
  static async getActiveSessions(formatorId: number): Promise<ISessionFormation[]> {
    try {
      const today = new Date();
      const tomorrow = new Date(today);
      tomorrow.setDate(tomorrow.getDate() + 1);

      const allSessions = await PnPService.queryList('Sessions', {
        filter: "Statut ne 'Annulée' and Statut ne 'Refusée'"
      });

      const todayStr = new Date().toISOString().split('T')[0];

      return (allSessions as any[]).filter(item => {
        const itemFormateurId = Number(item.FormateurIdId || item.FormateurId || item.TrainerId || 0);
        if (itemFormateurId !== formatorId) return false;
        
        const status = item.Statut || item.Status || '';
        const startDate = item.DateDebut ? safeParseDate(item.DateDebut) || '' : '';
        
        return status === 'En cours' || startDate === todayStr;
      }) as ISessionFormation[];
    } catch (error) {
      console.error('❌ Error fetching active sessions:', error);
      throw error;
    }
  }

  /**
   * Créer une nouvelle session
   */
  static async createSession(session: Omit<ISessionFormation, 'Id'>): Promise<ISessionFormation> {
    try {
      const { SessionService } = await import('./SessionService');
      
      // Convert Formator ISessionFormation to Admin ISession
      const adminSession: any = {
        FormationId: session.FormationId,
        FormationTitre: session.FormationTitre,
        FormateurId: session.FormateurId,
        FormateurNom: session.FormateurNom,
        DateDebut: typeof session.DateDebut === 'string' ? session.DateDebut : session.DateDebut.toISOString(),
        DateFin: typeof session.DateFin === 'string' ? session.DateFin : session.DateFin.toISOString(),
        HeureDebut: session.HeureDebut || '09:00',
        HeureFin: session.HeureFin || '17:30',
        Salle: session.Location || session.Salle || 'Salle à définir',
        PlacesMax: session.MaxParticipants || 15,
        Statut: 'Planifiée'
      };

      const result = await SessionService.createSession(adminSession);
      return result as any;
    } catch (error) {
      console.error('❌ Error creating session via SessionService:', error);
      throw error;
    }
  }

  /**
   * Modifier une session
   */
  static async updateSession(sessionId: number, updates: Partial<ISessionFormation>): Promise<void> {
    try {
      const { SessionService } = await import('./SessionService');
      
      const sessionUpdates: any = { ...updates };
      
      // Map Formator fields to Admin fields if necessary
      if (updates.Location) sessionUpdates.Salle = updates.Location;

      await SessionService.updateSession(sessionId, sessionUpdates);
      console.log(`✅ Session ${sessionId} updated via SessionService`);
    } catch (error) {
      console.error('❌ Error updating session via SessionService:', error);
      throw error;
    }
  }

  /**
   * Accepter une proposition de session
   */
  static async acceptProposal(sessionId: number, formatorId: number, formatorNom: string): Promise<void> {
    const payload: any = {
      Statut: 'Programmée', // Le statut final souhaité
      DateResponded: new Date().toISOString()
    };

    try {
      console.log(`📡 [FormatorService] Attempting to update Session ${sessionId} to status 'Programmée'...`);
      await PnPService.updateListItem('Sessions', sessionId, payload);
      console.log(`✅ Session ${sessionId} acceptée.`);
      
      // ✅ AUTO-ENROLL requesting employees
      try {
        const { SessionService } = await import('./SessionService');
        const session = await SessionService.getSessionById(sessionId);
        if (session && session.FormationId) {
          void SessionService.enrollRequestingEmployeesToSession(sessionId, session.FormationId);
        }
      } catch (enrollErr) {
        console.warn('⚠️ Could not trigger auto-enrollment in FormatorService:', enrollErr.message);
      }
    } catch (error: any) {
      const errorMsg = error?.data?.["odata.error"]?.message?.value || error?.message || "";
      if (errorMsg.includes('DateResponded') || errorMsg.includes('n\'existe pas')) {
        console.warn('⚠️ DateResponded column missing, retrying without it...');
        delete payload.DateResponded;
        await PnPService.updateListItem('Sessions', sessionId, payload);
        
        // Retry enrollment after fallback update
        try {
          const { SessionService } = await import('./SessionService');
          const session = await SessionService.getSessionById(sessionId);
          if (session && session.FormationId) {
            void SessionService.enrollRequestingEmployeesToSession(sessionId, session.FormationId);
          }
        } catch (enrollErr) {}
      } else {
        throw error;
      }
    }
  }

  /**
   * Rejeter une proposition de session
   */
  static async rejectProposal(sessionId: number, reason: string): Promise<void> {
    const payload: any = {
      Statut: 'Refusée',
      FormatorNotes: reason,
      DateResponded: new Date().toISOString()
    };

    try {
      await PnPService.updateListItem('Sessions', sessionId, payload);
      console.log(`✅ Proposition ${sessionId} rejetée`);
    } catch (error: any) {
      const errorMsg = error?.data?.["odata.error"]?.message?.value || error?.message || "";
      if (errorMsg.includes('FormatorNotes') || errorMsg.includes('DateResponded') || errorMsg.includes('n\'existe pas')) {
        console.warn('⚠️ Optional columns missing, retrying with core fields only...');
        delete payload.FormatorNotes;
        delete payload.DateResponded;
        await PnPService.updateListItem('Sessions', sessionId, payload);
      } else {
        throw error;
      }
    }
  }

  /**
   * Clôturer une session (mark as Complétée)
   */
  static async completeSession(sessionId: number): Promise<void> {
    try {
      await PnPService.updateListItem('Sessions', sessionId, {
        Statut: 'Terminée',
        Status: 'Terminée'
      });

      console.log(`✅ Session ${sessionId} marked as completed`);
    } catch (error) {
      console.error('❌ Error completing session:', error);
      throw error;
    }
  }

  /**
   * ===== PRÉSENCES =====
   */

  /**
   * Récupérer participants d'une session
   * Supporte le filtrage par ID et par Titre de session pour la résilience
   */
  static async getSessionParticipants(sessionId: number, sessionTitle?: string): Promise<IParticipantSession[]> {
    try {
      console.log(`🔍 [FormatorService] Fetching participants for Session ID: ${sessionId}, Title: ${sessionTitle || 'N/A'}`);
      
      const allInscriptions = await PnPService.queryList('SessionParticipants', {
        orderBy: 'Id'
      });

      const searchTitle = (sessionTitle || '').toLowerCase().trim();

      const mapped = allInscriptions
        .filter((i: any) => {
          // 1. Match par ID de session
          const itemSessionId = Number(i.SessionIdId || i.SessionId || 0);
          if (sessionId > 0) {
            return itemSessionId === sessionId;
          }

          // 2. FALLBACK: Match par Titre de session (uniquement si pas d'ID de session stocké)
          if (searchTitle) {
            const normalize = (s: string) => String(s || '').toLowerCase().replace(/[^a-z0-9]/g, '');
            const normalizedSearch = normalize(searchTitle);

            // On vérifie SessionId (si texte), SessionTitle, ou le Title de l'item (qui contient souvent "Inscription - [Session]")
            const itemSessionIdText = String(i.SessionId || '').toLowerCase();
            const itemSessionTitleText = String(i.SessionTitle || '').toLowerCase();
            const itemTitle = String(i.Title || '').toLowerCase();
            
            if (itemSessionIdText.includes(searchTitle) || searchTitle.includes(itemSessionIdText)) return true;
            if (itemSessionTitleText.includes(searchTitle) || searchTitle.includes(itemSessionTitleText)) return true;
            if (itemTitle.includes(searchTitle)) return true; // Ex: "Inscription - Python" contient "Python"

            // Comparaison ultra-souple des versions normalisées
            if (normalize(itemSessionTitleText).includes(normalizedSearch)) return true;
            if (normalize(itemTitle).includes(normalizedSearch)) return true;
          }

          return false;
        })
        .map((i: any) => ({
          inscriptionId: i.Id,
          employeeId: Number(i.EmployeIdId || i.EmployeId || 0),
          employeeName: i.EmployeNom || i.ParticipantNom || i.Title || `Employé #${i.EmployeIdId || i.EmployeId}`,
          employeeEmail: i.EmployeEmail,
          arrivalTime: i.ArrivalTime,
          status: i.Status || 'Inscrit',
          hoursAttended: i.HoursAttended || 0,
          score: i.Evaluation || i.Score || i.EvaluationScore || 0,
          certificateEarned: i.CertificateEarned === true || i.CertificatGenere === true,
          justification: i.JustificationAbsence
        })) as IParticipantSession[];

      console.log(`✅ [FormatorService] Found ${mapped.length} participants for session`);
      return mapped.sort((a, b) => (a.employeeName || "").localeCompare(b.employeeName || ""));
    } catch (error) {
      console.error('❌ Error fetching session participants:', error);
      throw error;
    }
  }

  /**
   * Marquer présence d'un participant
   */
  static async markAttendance(
    inscriptionId: number,
    status: 'Present' | 'Absent' | 'Late',
    hoursAttended?: number,
    arrivalTime?: string
  ): Promise<void> {
    try {
      const updateData: any = {
        Status: status
      };

      if (hoursAttended !== undefined) {
        updateData.HoursAttended = hoursAttended;
      }

      if (arrivalTime) {
        updateData.ArrivalTime = arrivalTime;
      }

      await PnPService.updateListItem('SessionParticipants', inscriptionId, updateData);

      console.log(`✅ Attendance marked for inscription ${inscriptionId}`);
    } catch (error) {
      console.error('❌ Error marking attendance:', error);
      throw error;
    }
  }

  /**
   * Marquer plusieurs présences (batch)
   */
  static async markMultipleAttendances(
    participantStatuses: Array<{ inscriptionId: number; status: string; hours?: number }>
  ): Promise<void> {
    try {
      // Exécuter en parallèle
      await Promise.all(
        participantStatuses.map((item) =>
          PnPService.updateListItem('SessionParticipants', item.inscriptionId, {
            Status: item.status,
            HoursAttended: item.hours || 0
          })
        )
      );

      console.log('✅ Multiple attendances marked');
    } catch (error) {
      console.error('❌ Error marking multiple attendances:', error);
      throw error;
    }
  }

  /**
   * ===== ÉVALUATIONS =====
   */

  /**
   * Sauvegarder l'évaluation d'un participant
   */
  static async saveEvaluation(evaluation: any, inscriptionId?: number): Promise<IEvaluation> {
    try {
      // Calculer le score global
      const overallScore = Math.round(
        (evaluation.ComprehensionScore + evaluation.SkillAcquisitionScore + evaluation.ParticipationScore) / 3
      );

      const newEvaluation: any = {
        SessionId: evaluation.SessionId,
        EmployeId: evaluation.EmployeId,
        DateEvaluation: formatDateForSharePoint(new Date().toISOString()),
        ComprehensionScore: evaluation.ComprehensionScore,
        SkillAcquisitionScore: evaluation.SkillAcquisitionScore,
        ParticipationScore: evaluation.ParticipationScore,
        OverallScore: overallScore,
        Feedback: evaluation.Feedback,
        Strengths: evaluation.Strengths || '',
        Improvements: evaluation.Improvements || ''
      };

      // On crée un objet "propre" sans aucune propriété cachée
      const cleanPayload: any = {
        Title: `Evaluation_${newEvaluation.EmployeId}_${new Date().getTime()}`,
        SessionId: Number(newEvaluation.SessionId),
        EmployeIdId: Number(newEvaluation.EmployeId),
        // ✅ FIX: Inclure FormateurId pour permettre le filtrage par formateur dans getDashboardStats
        FormateurId: Number(evaluation.FormateurId || 0),
        DateEvaluation: new Date().toISOString(),
        ComprehensionScore: Number(newEvaluation.ComprehensionScore),
        SkillAcquisitionScore: Number(newEvaluation.SkillAcquisitionScore),
        ParticipationScore: Number(newEvaluation.ParticipationScore),
        OverallScore: Number(newEvaluation.OverallScore),
        Feedback: String(newEvaluation.Feedback || ''),
        Strengths: String(newEvaluation.Strengths || ''),
        Improvements: String(newEvaluation.Improvements || '')
      };

      console.warn('%c🚀 [DEBUG] SENDING PAYLOAD TO SHAREPOINT:', 'background: red; color: white; font-size: 20px;');
      console.log('📦 DATA:', JSON.stringify(cleanPayload, null, 2));
      // debugger; // Décommentez pour arrêter le code ici dans F12
      
      const result = await PnPService.createListItem('Evaluations', cleanPayload);

      // Mettre à jour le score dans la liste 'SessionParticipants' (nom correct dans ce projet)
      // On utilise inscriptionId passé en paramètre séparé
      if (inscriptionId) {
        try {
          await PnPService.updateListItem('SessionParticipants', inscriptionId, {
            Evaluation: overallScore,
            Feedback: evaluation.Feedback || ''
          });
          console.log(`✅ Participant ${inscriptionId} score updated to ${overallScore}`);
        } catch (updateErr) {
          console.warn(`⚠️ Could not update score in SessionParticipants list:`, updateErr);
        }
      }

      console.log('✅ Evaluation saved:', result);
      return result as IEvaluation;
    } catch (error) {
      console.error('❌ Error saving evaluation:', error);
      throw error;
    }
  }

  /**
   * Récupérer les évaluations d'une session
   */
  static async getSessionEvaluations(sessionId: number): Promise<IEvaluation[]> {
    try {
      // Filtrage en mémoire pour éviter les erreurs 500 avec SessionIdId
      const allEvaluations = await PnPService.queryList('Evaluations', {
        orderBy: 'EmployeId'
      });

      const evaluations = allEvaluations.filter(e => 
        Number(e.SessionIdId) === sessionId || Number(e.SessionId) === sessionId
      );

      return evaluations.map((e: any) => ({
        Id: e.Id,
        SessionId: e.SessionIdId || e.SessionId,
        EmployeId: e.EmployeIdId || e.EmployeId,
        DateEvaluation: e.DateEvaluation,
        ComprehensionScore: e.ComprehensionScore,
        SkillAcquisitionScore: e.SkillAcquisitionScore,
        ParticipationScore: e.ParticipationScore,
        OverallScore: e.OverallScore,
        Feedback: e.Feedback,
        Strengths: e.Strengths,
        Improvements: e.Improvements
      })) as IEvaluation[];
    } catch (error) {
      console.error('❌ Error fetching session evaluations:', error);
      throw error;
    }
  }

  /**
   * Récupérer les évaluations d'un employé
   */
  static async getEmployeeEvaluations(employeId: number): Promise<IEvaluation[]> {
    try {
      // Filtrage en mémoire pour éviter les erreurs 500 avec EmployeIdId
      const allEvaluations = await PnPService.queryList('Evaluations', {
        orderBy: 'DateEvaluation',
        ascending: false
      });

      const evaluations = allEvaluations.filter(e => 
        Number(e.EmployeIdId) === employeId || Number(e.EmployeId) === employeId
      );

      return evaluations.map((e: any) => ({
        Id: e.Id,
        SessionId: e.SessionIdId || e.SessionId,
        EmployeId: e.EmployeIdId || e.EmployeId,
        DateEvaluation: e.DateEvaluation,
        ComprehensionScore: e.ComprehensionScore,
        SkillAcquisitionScore: e.SkillAcquisitionScore,
        ParticipationScore: e.ParticipationScore,
        OverallScore: e.OverallScore,
        Feedback: e.Feedback,
        Strengths: e.Strengths,
        Improvements: e.Improvements
      })) as IEvaluation[];
    } catch (error) {
      console.error('❌ Error fetching employee evaluations:', error);
      throw error;
    }
  }

  /**
   * ===== CERTIFICATS =====
   */

  /**
   * Générer les certificats pour une session
   */
  static async generateCertificatesForSession(
    sessionId: number,
    formatorId: number
  ): Promise<ICertificate[]> {
    try {
      // 1. Récupérer les participants et leurs scores
      const participants = await this.getSessionParticipants(sessionId);
      
      // Filtrer : score >= 14 ET pas encore de certificat reçu
      const qualifiedParticipants = participants.filter((p) => 
        (p.score || 0) >= 14 && !p.certificateEarned
      );

      if (qualifiedParticipants.length === 0) {
        console.log('ℹ️ No NEW participants qualified for certificate (all already have it or score too low)');
        return [];
      }

      // 2. Récupérer les infos de la session pour le titre de la formation
      let formationTitle = 'Formation SkillFlow';
      try {
        const session = await PnPService.getListItem('Sessions', sessionId);
        formationTitle = session?.FormationTitre || session?.Title || formationTitle;
      } catch (e) {
        console.warn('⚠️ Could not fetch session title, using default');
      }

      // 3. Initialiser la bibliothèque de documents PDF (si pas encore fait)
      try {
        await CertificatPDFService.initializeLibrary();
      } catch (e) {
        console.warn('⚠️ Could not initialize PDF library:', e);
      }

      console.log(`📜 [FormatorService] Generating ${qualifiedParticipants.length} new certificates for "${formationTitle}"...`);

      // 4. Pour chaque participant qualifié, créer un certificat + PDF
      const certificates = await Promise.all(
        qualifiedParticipants.map(async (participant) => {
          const cert = await this.createCertificate(
            sessionId,
            participant.employeeId,
            participant.score || 0,
            participant.employeeName || `Employé #${participant.employeeId}`,
            participant.employeeEmail || '',
            formationTitle
          );
          
          // Mettre à jour l'inscription pour marquer le certificat comme donné
          if (participant.inscriptionId) {
            try {
              await PnPService.updateListItem('SessionParticipants', participant.inscriptionId, {
                CertificateEarned: true,
                CertificatGenere: true // Fallback
              });
            } catch (err) {
              console.warn(`⚠️ Could not update CertificateEarned for participant ${participant.employeeId}`);
            }
          }
          
          return cert;
        })
      );

      console.log(`✅ ${certificates.length} certificates generated with PDF and flagged.`);
      return certificates;
    } catch (error) {
      console.error('❌ Error generating certificates:', error);
      throw error;
    }
  }

  /**
   * Renvoyer un certificat pour un participant spécifique
   * Utile pour déclencher à nouveau le workflow Power Automate
   */
  static async resendCertificate(
    sessionId: number,
    participant: any,
    formationTitle: string
  ): Promise<any> {
    try {
      console.log(`🔄 [FormatorService] Resending certificate for ${participant.employeeName}...`);
      
      // On appelle directement la création sans vérifier les filtres d'éligibilité
      // car l'utilisateur a explicitement cliqué sur "Renvoyer"
      return await this.createCertificate(
        sessionId,
        participant.employeeId,
        participant.score || 0,
        participant.employeeName || "",
        participant.employeeEmail || "",
        formationTitle
      );
    } catch (error) {
      console.error('❌ Error resending certificate:', error);
      throw error;
    }
  }

  /**
   * Créer un certificat pour un participant avec génération PDF
   */
  public static async createCertificate(
    sessionId: number,
    employeeId: number,
    score: number,
    employeeName: string = '',
    employeeEmail: string = '',
    formationTitle: string = 'Formation SkillFlow'
  ): Promise<ICertificate> {
    try {
      const certificateNumber = `CERT-${sessionId}-${employeeId}-${Date.now()}`;
      const dateObtention = formatDateForSharePoint(new Date().toISOString());

      // ── 1. Créer l'item dans la liste Certifications ──
      const certificateData: any = {
        Title: certificateNumber,
        NumeroCertificat: certificateNumber,
        // Lookup fields - using Id suffix for SharePoint REST API
        EmployeIdId: employeeId, 
        EmployeNom: employeeName,
        EmployeEmail: employeeEmail,
        FormationTitle: formationTitle,
        // Note: Certifications list does NOT have FormationId lookup - using only FormationTitle
        DateObtention: dateObtention,
        Organisme: 'SkillFlow AI Academy',
        Valide: true,
        Verifie: true,
        Statut: 'Approuve'
      };

      console.log('📤 [FormatorService] Retrying certificate creation with fixed OData payload:', certificateData);
      const certificate = await PnPService.createListItem('Certifications', certificateData);

      const certId = certificate?.Id || certificate?.data?.Id;

      // ── 2. Générer le PDF et l'uploader dans SharePoint ──
      try {
        const pdfUrl = await CertificatPDFService.generateAndUpload({
          employeNom: employeeName,
          employeEmail: employeeEmail,
          formationTitle: formationTitle,
          dateObtention: new Date().toISOString(),
          certificateNumber: certificateNumber,
          score: score
        });

        // ── 3. Mettre à jour l'item Certifications avec le lien PDF ──
        if (certId && pdfUrl) {
          await PnPService.updateListItem('Certifications', certId, {
            Fichier: pdfUrl,
            LienCertificat: pdfUrl
          });
          console.log(`📄 [FormatorService] PDF linked to certificate #${certId}: ${pdfUrl}`);
        }
      } catch (pdfError) {
        // La génération PDF ne doit pas bloquer la création du certificat
        console.warn(`⚠️ [FormatorService] PDF generation failed for ${employeeName}, certificate still created:`, pdfError);
      }

      return certificate as ICertificate;
    } catch (error) {
      console.error('❌ Error creating certificate:', error);
      throw error;
    }
  }

  /**
   * ===== FEEDBACK DE SESSION =====
   */

  /**
   * Sauvegarder le feedback de la session
   */
  static async saveSessionFeedback(feedback: Omit<ISessionFeedback, 'Id'>): Promise<ISessionFeedback> {
    try {
      const newFeedback = {
        SessionId: feedback.SessionId,
        FormateurId: feedback.FormateurId,
        DateFeedback: formatDateForSharePoint(new Date().toISOString()),
        MoyenneComprehension: feedback.MoyenneComprehension,
        MoyenneEngagement: feedback.MoyenneEngagement,
        DifficultyLevel: feedback.DifficultyLevel,
        TempsAdjustment: feedback.TempsAdjustment,
        MaterialQuality: feedback.MaterialQuality,
        ParticipantFeedback: feedback.ParticipantFeedback || ''
      };

      const result = await PnPService.createListItem('SessionFeedback', newFeedback);

      console.log('✅ Session feedback saved:', result);
      return result as ISessionFeedback;
    } catch (error) {
      console.error('❌ Error saving session feedback:', error);
      throw error;
    }
  }

  /**
   * ===== STATISTIQUES =====
   */

  /**
   * Récupérer les statistiques du tableau de bord (formateur)
   */
  static async getDashboardStats(formatorId: number): Promise<IFormatorDashboardStats> {
    try {
      const sessions = await this.getFormatorsessions(formatorId);

      // ✅ FIX: Compteur participants depuis PlacesOccupees (maintenant mappé correctement)
      let totalParticipants = 0;
      let totalHours = 0;

      // Collecter les IDs de sessions pour filtrer évaluations et certificats
      const sessionIds = sessions.map(s => s.Id).filter(Boolean) as number[];

      for (const session of sessions) {
        totalParticipants += (session.CurrentParticipants || 0);

        // ✅ FIX: Calculer heures réelles depuis HeureDebut/HeureFin × jours
        const startDate = new Date(session.DateDebut);
        const endDate = new Date(session.DateFin);
        if (!isNaN(startDate.getTime()) && !isNaN(endDate.getTime())) {
          const calendarDays = Math.max(1, Math.ceil((endDate.getTime() - startDate.getTime()) / (1000 * 60 * 60 * 24)));

          // Extraire heures depuis HeureDebut/HeureFin (format HH:MM)
          const parseTime = (t: string): number => {
            if (!t) return 0;
            const parts = t.includes('T') ? t.split('T')[1]?.substring(0, 5) : t;
            const [h, m] = (parts || '09:00').split(':').map(Number);
            return (h || 0) + (m || 0) / 60;
          };
          const dailyHours = parseTime(session.HeureFin || '17:00') - parseTime(session.HeureDebut || '09:00');
          totalHours += Math.max(0, dailyHours) * calendarDays;
        }
      }

      // ✅ FIX: Récupérer évaluations par SessionId des sessions du formateur (pas par FormateurId)
      let formatorEvaluations: any[] = [];
      if (sessionIds.length > 0) {
        const allEvaluations = await PnPService.queryList('Evaluations', {
          orderBy: 'Id'
        });
        // Filtrer en mémoire par les sessions du formateur
        formatorEvaluations = (allEvaluations as any[]).filter(e => {
          const evalSessionId = Number(e.SessionIdId || e.SessionId || 0);
          return sessionIds.includes(evalSessionId);
        });
      }

      // ✅ FIX: Score satisfaction — OverallScore est sur /20, diviser par 4 pour obtenir /5
      const avgSatisfaction =
        formatorEvaluations.length > 0
          ? formatorEvaluations.reduce((sum: number, e: any) => sum + (Number(e.OverallScore) || 0), 0) / formatorEvaluations.length / 4
          : 0;

      // ✅ FIX: Taux de réussite — seuil à 14/20 (cohérent avec EvaluationsTab)
      const successCount = formatorEvaluations.filter((e: any) => (Number(e.OverallScore) || 0) >= 14).length;
      const successRate = formatorEvaluations.length > 0 ? (successCount / formatorEvaluations.length) * 100 : 0;

      // ✅ FIX: Certificats — filtrer par les sessions du formateur
      let certificatesCount = 0;
      try {
        const allCertificates = await PnPService.queryList('Certifications', {
          orderBy: 'Id'
        });
        // Filtrer en mémoire par sessions du formateur
        // Note: Certifications list uses SessionId, not FormationIdId
        certificatesCount = (allCertificates as any[]).filter(c => {
          const certSessionId = Number(c.SessionId || c.Id || 0);
          return sessionIds.includes(certSessionId);
        }).length;
      } catch (certErr) {
        console.warn('⚠️ Could not fetch certificates:', certErr);
      }

      // ✅ FIX: Calculer taux de présence réel
      let attendanceRate = 0;
      try {
        if (sessionIds.length > 0) {
          const allParticipants = await PnPService.queryList('SessionParticipants', { orderBy: 'Id' });
          const formatorParticipants = (allParticipants as any[]).filter(p => {
            const pSessionId = Number(p.SessionIdId || p.SessionId || 0);
            return sessionIds.includes(pSessionId);
          });
          if (formatorParticipants.length > 0) {
            const presentCount = formatorParticipants.filter(p =>
              (p.Status === 'Present' || p.Status === 'Attended' || p.Present === true)
            ).length;
            attendanceRate = Math.round((presentCount / formatorParticipants.length) * 1000) / 10;
            // Also update totalParticipants from actual inscriptions if PlacesOccupees was 0
            if (totalParticipants === 0) {
              totalParticipants = formatorParticipants.length;
            }
          }
        }
      } catch (attErr) {
        console.warn('⚠️ Could not compute attendance rate:', attErr);
      }

      // Budget consommé par le formateur (depuis ses sessions validées)
      let budgetConsomme = 0;
      let budgetTotal = 0;
      try {
        const employe = await PnPService.queryList('Employes', {
          filter: `Id eq ${formatorId}`
        });
        if (employe.length > 0) {
          budgetConsomme = employe[0].BudgetConsomme || 0;
          budgetTotal = employe[0].BudgetAnnuel || 0;
        }
      } catch (e) { /* ignore */ }

      return {
        totalSessions: sessions.length,
        totalParticipants,
        totalHoursDelivered: Math.round(totalHours),
        averageSatisfaction: Math.round(avgSatisfaction * 10) / 10,
        successRate: Math.round(successRate),
        certificatesIssued: certificatesCount,
        pendingEvaluations: 0,
        attendanceRate,
        // Budget data
        budgetConsomme,
        budgetTotal,
        budgetRestant: Math.max(0, budgetTotal - budgetConsomme)
      } as any;
    } catch (error) {
      console.error('❌ Error fetching dashboard stats:', error);
      return {
        totalSessions: 0,
        totalParticipants: 0,
        totalHoursDelivered: 0,
        averageSatisfaction: 0,
        successRate: 0,
        certificatesIssued: 0,
        pendingEvaluations: 0
      };
    }
  }

  /**
   * Récupérer les statistiques d'une session
   */
  static async getSessionStats(sessionId: number): Promise<ISessionStats> {
    try {
      // Récupérer session
      const session = await PnPService.getListItem('Sessions', sessionId);

      // Récupérer participants
      const participants = await this.getSessionParticipants(sessionId);

      // Calculer stats
      const presentCount = participants.filter((p) => p.status === 'Present').length;
      const absentCount = participants.filter((p) => p.status === 'Absent').length;
      const lateCount = participants.filter((p) => p.status === 'Late').length;

      const avgScore =
        participants.length > 0
          ? participants.reduce((sum, p) => sum + (p.score || 0), 0) / participants.length
          : 0;

      return {
        sessionId,
        formationName: session.FormationTitre,
        totalParticipants: participants.length,
        presentCount,
        absentCount,
        lateCount,
        averageScore: Math.round(avgScore),
        satisfactionRate: 0, // À récupérer via SessionFeedback
        completionRate: (presentCount / participants.length) * 100
      };
    } catch (error) {
      console.error('❌ Error fetching session stats:', error);
      throw error;
    }
  }

  /**
   * Récupérer une session complète avec tous les détails
   */
  public static async getCompleteSession(sessionId: number): Promise<IFormatorSession> {
    try {
      const session = await PnPService.getListItem('Sessions', sessionId);
      const participants = await this.getSessionParticipants(sessionId);
      const stats = await this.getSessionStats(sessionId);
      const evaluations = await this.getSessionEvaluations(sessionId);

      return {
        session: session as ISessionFormation,
        participants,
        stats,
        evaluations: evaluations as IEvaluation[]
      };
    } catch (error) {
      console.error('❌ Error fetching complete session:', error);
      throw error;
    }
  }
}

export default FormatorService;
