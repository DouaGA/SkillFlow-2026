import { ISessionFormation, IInscription, IEvaluation, ICertificate } from './FormatorTypes';
// import { WebPartContext } from '@microsoft/sp-webpart-base'; // Plus nécessaire

/**
 * PowerAutomateIntegrationService
 * Intègre les 4 workflows Power Automate dans le code SPFx
 * 
 * W1: Session Created → Notify Formateur by Email
 * W2: Attendance Marked → Email Absent Participants  
 * W3: Evaluation Complete → Generate Certificate (PDF)
 * W4: Score >= 70 → Send Certificate by Email
 */

interface PowerAutomateConfig {
  w1FlowId: string;  // Session notification flow
  w2FlowId: string;  // Attendance reminder flow
  w3FlowId: string;  // Certificate generation flow
  w4FlowId: string;  // Certificate email flow
  aiChatbotFlowId: string; // NEW: AI Chatbot flow
  aiOcrFlowId: string;     // NEW: AI OCR Tesseract flow
  environment: string;
  tenantId: string;
}

interface WorkflowPayload {
  [key: string]: any;
}

export class PowerAutomateIntegrationService {
  // Plus besoin du contexte car on n'utilise plus le token AAD
  // private static context: WebPartContext;
  private static config: PowerAutomateConfig = {
    w1FlowId: '1',  // À remplacer avec le vrai ID
    w2FlowId: '2',  // À remplacer avec le vrai ID
    w3FlowId: '3',
    w4FlowId: '4',
    aiChatbotFlowId: 'ai-chatbot-flow-id',
    aiOcrFlowId: 'ai-ocr-flow-id',
    environment: 'default-xxxxxxxx',
    tenantId: 'your-tenant-id'
  };

  public static init(): void {
    // Initialisation vide maintenant que le contexte n'est plus utilisé
  }

  /**
   * WORKFLOW 1: Session Created - Notify Formateur
   * Triggered when: FormatorService.createSession() completes
   * Sends: Email notification to formateur about new session
   */
  static async triggerW1_SessionNotification(session: ISessionFormation): Promise<void> {
    try {
      console.log('✓ W1 Triggered: Session Notification');

      const payload: WorkflowPayload = {
        sessionId: session.Id,
        sessionTitle: session.FormationId.toString(),
        dateDebut: session.DateDebut,
        dateFin: session.DateFin,
        location: session.Location,
        meetingLink: session.MeetingLink,
        maxParticipants: session.MaxParticipants,
        formateurId: session.FormateurId
      };

      await this.triggerFlow(this.config.w1FlowId, payload);
    } catch (error) {
      console.error('❌ W1 Error:', error);
    }
  }

  /**
   * WORKFLOW 2: Attendance Marked - Email Reminders
   * Triggered when: FormatorService.markAttendance() called
   * Sends: Email reminders to participants about attendance changes
   */
  static async triggerW2_AttendanceReminder(
    inscription: IInscription,
    sessionId: number,
    isAbsent: boolean
  ): Promise<void> {
    try {
      console.log('✓ W2 Triggered: Attendance Reminder');

      const payload: WorkflowPayload = {
        inscriptionId: inscription.Id,
        employeId: inscription.EmployeId,
        sessionId: sessionId,
        hoursAttended: inscription.HoursAttended,
        status: inscription.Status,
        isAbsent: isAbsent,
        timestamp: new Date().toISOString()
      };

      await this.triggerFlow(this.config.w2FlowId, payload);
    } catch (error) {
      console.error('❌ W2 Error:', error);
    }
  }

  /**
   * WORKFLOW 3: Evaluation Complete - Generate Certificate
   * Triggered when: FormatorService.saveEvaluation() completes
   * Action: Generate PDF certificate if score >= 70
   * Outputs: Certificate URL (saved to ICertificate)
   */
  static async triggerW3_CertificateGeneration(
    evaluation: IEvaluation,
    inscription: IInscription
  ): Promise<string | null> {
    try {
      console.log('✓ W3 Triggered: Certificate Generation');

      // Only generate if score >= 70
      if (evaluation.OverallScore < 70) {
        console.log('℃ W3 Skipped: Score < 70');
        return null;
      }

      const payload: WorkflowPayload = {
        evaluationId: evaluation.Id,
        inscriptionId: inscription.Id,
        employeId: inscription.EmployeId,
        sessionId: evaluation.SessionId,
        comprehensionScore: evaluation.ComprehensionScore,
        skillScore: evaluation.SkillAcquisitionScore,
        participationScore: evaluation.ParticipationScore,
        overallScore: evaluation.OverallScore,
        feedback: evaluation.Feedback,
        dateEval: evaluation.DateEvaluation,
        certificateNumber: this.generateCertificateNumber(),
        generatePDF: true
      };

      const result = await this.triggerFlow(this.config.w3FlowId, payload);

      // Extract certificate URL from workflow response
      const certificateUrl = result?.certificateUrl || null;
      console.log('📄 Certificate generated:', certificateUrl);

      return certificateUrl;
    } catch (error) {
      console.error('❌ W3 Error:', error);
      return null;
    }
  }

  /**
   * WORKFLOW 4: Score >= 70 - Send Certificate Email
   * Triggered when: FormatorService.generateCertificates() creates ICertificate
   * Sends: Email with certificate attachment to employee
   * Uses: Certificate URL from W3
   */
  static async triggerW4_CertificateEmail(
    certificate: ICertificate,
    employeeEmail: string,
    employeeName: string
  ): Promise<boolean> {
    try {
      console.log('✓ W4 Triggered: Certificate Email');

      // Only send if certificate exists and score >= 70
      if (!certificate.Id || certificate.Score < 70) {
        console.log('℃ W4 Skipped: Invalid certificate');
        return false;
      }

      const payload: WorkflowPayload = {
        certificateId: certificate.Id,
        inscriptionId: certificate.InscriptionId,
        employeeEmail: employeeEmail,
        employeeName: employeeName,
        certificateNumber: certificate.CertificateNumber,
        certificateUrl: certificate.URL,
        score: certificate.Score,
        issueDate: certificate.DateIssued,
        emailTemplate: 'CertificateNotification',
        sendCopy: true  // Send copy to HR/Admin
      };

      await this.triggerFlow(this.config.w4FlowId, payload);
      console.log('📧 Certificate email sent');

      return true;
    } catch (error) {
      console.error('❌ W4 Error:', error);
      return false;
    }
  }

  /**
   * WORKFLOW W2: Session Accepted - Formateur Confirmed
   * Triggered when: SessionService.acceptSession() called
   * Sends: Calendar invite, confirmation email, trigger badges check
   */
  static async triggerW2_SessionAccepted(sessionId: number, formateurId: number): Promise<void> {
    try {
      console.log('✓ W2 Triggered: Session Accepted');

      const payload: WorkflowPayload = {
        sessionId: sessionId,
        formateurId: formateurId,
        acceptedDate: new Date().toISOString(),
        status: 'Programmée'
      };

      await this.triggerFlow('w2-flow-id', payload);
    } catch (error) {
      console.error('❌ W2 Error:', error);
    }
  }

  /**
   * WORKFLOW W2b: Session Rejected - Formateur Declined
   * Triggered when: SessionService.refuseSession() called
   * Sends: Notification email, creates admin task for reassignment
   */
  static async triggerW2b_SessionRejected(sessionId: number, formateurId: number, reason: string): Promise<void> {
    try {
      console.log('✓ W2b Triggered: Session Rejected');

      const payload: WorkflowPayload = {
        sessionId: sessionId,
        formateurId: formateurId,
        rejectionReason: reason,
        rejectedDate: new Date().toISOString(),
        status: 'Refusée'
      };

      await this.triggerFlow('w2b-flow-id', payload);
    } catch (error) {
      console.error('❌ W2b Error:', error);
    }
  }

  /**
   * AI WORKFLOW: Chatbot AI
   * Triggered when: SkillBot component sends a message
   * Action: Calls local AI via Power Automate + ngrok
   */
  static async callAIChatbot(message: string): Promise<string> {
    try {
      // Alert de test supprimé
      console.log('🤖 PowerAutomate: Calling AI Chatbot...');

      const payload = {
        user_email: "employee@skillflow.local",
        user_role: "employee",
        prompt: message,
        context: "RAG mode"
      };

      const result = await this.triggerFlow(this.config.aiChatbotFlowId, payload);
      return result?.response || "Désolé, je n'ai pas pu obtenir de réponse de l'IA.";
    } catch (error) {
      console.error('❌ AI Chatbot Error:', error);
      return "Erreur lors de l'appel au service AI.";
    }
  }

  /**
   * AI WORKFLOW: Course Generation
   * Action: Calls local AI to generate course plan or full content
   */
  static async callAICourseGen(action: string, subject: string, level: string = "Débutant", days: number = 7, force: boolean = false): Promise<any> {
    try {
      console.log(`🧠 PowerAutomate: Calling Course Generation (${action}) for ${subject}...`);

      const payload = {
        agent: 'course_gen',
        action: action,
        input: JSON.stringify({ subject }),
        level: level,
        days: days,
        force: force
      };

      return await this.triggerFlow('ai-course-gen', payload);
    } catch (error) {
      console.error('❌ AI Course Gen Error:', error);
      throw error;
    }
  }

  /**
   * Low-level method to trigger any Power Automate flow
   * Uses HTTP request to invoke the flow
   * 
   * ⚠️ INSTRUCTIONS: 
   * 1. Ouvrez votre Flow "SkillFlow_AI_Orchestrator" dans Power Automate.
   * 2. Copiez l'URL POST HTTP du trigger "manual".
   * 3. Collez-la dans la constante 'FLOW_URL' ci-dessous.
   */
  private static async triggerFlow(flowId: string, payload: WorkflowPayload): Promise<any> {
    try {
      // --- SÉLECTEUR DE MODE (IMPORTANT POUR TON PFE) ---
      const IS_LOCAL_DEBUG = false; // false = Power Automate Cloud / Render | true = Terminal Python

      // DÉFINITION DES URLs
      const URLS: Record<string, string> = {
        // Mode LOCAL (Terminal Python)
        'local-ai': `https://skillflow-sentinel-1.onrender.com/api/secure-chat`,

        // Mode CLOUD (Power Automate)
        'cloud-ai': `https://cf976bacc5f7e96ea2d0a0b0759329.44.environment.api.powerplatform.com:443/powerautomate/automations/direct/workflows/704989fbf01245419d9665280d882bc2/triggers/manual/paths/invoke?api-version=1`,
        
        // Workflows SharePoint
        '1': `https://prod-XX.westus.logic.azure.com:443/workflows/...`, 
        '2': `https://prod-XX.westus.logic.azure.com:443/workflows/...`,
        '3': `https://prod-XX.westus.logic.azure.com:443/workflows/...`,
        '4': `https://prod-XX.westus.logic.azure.com:443/workflows/...`
      };

      // CHOIX DE L'URL SELON LE MODE ET L'AGENT
      let FLOW_URL = "";

      if (flowId === 'ai-chatbot-flow-id' || flowId === 'ai-ocr-flow-id' || flowId === 'ai-course-gen') {
        FLOW_URL = IS_LOCAL_DEBUG ? URLS['local-ai'] : URLS['cloud-ai'];
      } else {
        FLOW_URL = URLS[flowId] || URLS['cloud-ai'];
      }

      // --- MODE SIMULATION POUR LA DÉFENSE PFE ---
      if (FLOW_URL.includes('prod-XX')) {
        console.warn(`🚀 [PFE DEMO] Simulation du Workflow ${flowId}`);
        console.log(`📦 Payload qui serait envoyé :`, payload);
        
        // On simule une latence réseau pour le réalisme
        await new Promise(resolve => setTimeout(resolve, 800));
        
        return { 
          success: true, 
          message: "Simulation réussie (Mode Démo)", 
          status: "Triggered",
          certificateUrl: "https://skillflow.sharepoint.com/sites/PFE/Certificats/Demo.pdf" 
        };
      }

      const payloadSize = JSON.stringify(payload).length;
      console.log(`🚀 [PowerAutomate] Envoi vers ${flowId} (${payload.agent})`);
      console.log(`📦 [PowerAutomate] Taille du colis : ${(payloadSize / 1024).toFixed(2)} KB`);

      if (payloadSize > 1024 * 1024 * 3) {
        console.warn('⚠️ [PowerAutomate] Attention : Image très lourde (> 3MB), risque de blocage Microsoft !');
      }

      const headers: any = {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      };

      // Augmentation du timeout à 5 minutes (300000 ms) pour supporter la lenteur/le cold-start de Hugging Face
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 300000);

      const response = await fetch(FLOW_URL, {
        method: 'POST',
        headers: headers,
        body: JSON.stringify(payload),
        signal: controller.signal
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const errorText = await response.text();
        console.error('❌ [PowerAutomate] Erreur:', response.status, errorText);
        throw new Error(`Flow error: ${response.status} ${response.statusText}`);
      }

      const result = await response.json();
      console.log('✅ [PowerAutomate] Réponse reçue');
      return result;
    } catch (error) {
      console.error('❌ [PowerAutomate] Échec:', error);
      throw error;
    }
  }


  /**
   * Generate unique certificate number
   * Format: CERT-YYYY-MM-DD-XXXXX
   */
  private static generateCertificateNumber(): string {
    const now = new Date();
    const date = now.toISOString().split('T')[0];
    const random = Math.random().toString(36).substring(2, 7).toUpperCase();
    return `CERT-${date}-${random}`;
  }

  /**
   * Configure the service with actual Flow IDs
   */
  static configure(config: Partial<PowerAutomateConfig>): void {
    this.config = { ...this.config, ...config };
    console.log('PowerAutomate config updated:', this.config);
  }

  /**
   * Get current configuration
   */
  static getConfig(): PowerAutomateConfig {
    return this.config;
  }
}

export default PowerAutomateIntegrationService;
