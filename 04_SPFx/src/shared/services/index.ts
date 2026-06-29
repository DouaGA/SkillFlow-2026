/**
 * ServicesIndex - Exporte tous les services PnP/SharePoint
 */

export { PnPService } from './PnPService';
export { FormationService, type IFormation } from './FormationService';
export { EmployeService, type IEmploye, type ICompetence, type IAvancement } from './EmployeService';
export { SessionService, type ISession, type ISessionParticipant } from './SessionService';
export { DemandeService, type IDemande, type DemandeStatut } from './DemandeService';
export { CertificatService, type ICertificat } from './CertificatService';
export { BackendInitializer } from './BackendInitializer';

// Enterprise Services (Phase 5)
export { DepartementService, type IDepartement } from './DepartementService';
export { EquipeService, type IEquipe } from './EquipeService';
export { 
  DemandesFormationEquipeService, 
  type IDemandeFormationEquipe, 
  type StatutDemande 
} from './DemandesFormationEquipeService';
export { BudgetService, type IBudget } from './BudgetService';
export { PosteService, type IPoste } from './PosteService';
export { FactureService, type IFacture } from './FactureService';
export { TarifService, type ITarif } from './TarifService';
export { PlanDevService, type IPlanDev } from './PlanDevService';
export { SalleService, type ISalle } from './SalleService';
export { Eval360Service, type IEval360 } from './Eval360Service';
export { TalentMatrixService, type ITalentMatrix } from './TalentMatrixService';
export { SuccessionService, type ISuccession } from './SuccessionService';
export { AuditService, type IAudit } from './AuditService';

// Infrastructure Services (Phase 6)
export { NonConformiteService, type INonConformite } from './NonConformiteService';
export { LogService, type ILogEntry } from './LogService';
export { NotificationService, type INotification } from './NotificationService';
export { ExportService, type IExportJob } from './ExportService';
export { IntegrationService, type IIntegrationLog, AuditAction, AuditSystem } from './IntegrationService';
export { ConfigService, type IConfig } from './ConfigService';

// Data Integration Service (Phase 9)
export { SharePointDataService, type IDataFetcher } from './SharePointDataService';
export { 
  fetchFormations,
  fetchSessions,
  fetchMyDemandes,
  fetchUserProfile,
  createDemande,
  createSession,
  updateUserProfile,
  updateSession,
  enrollSession,
  deleteDemande
} from './SharePointDataService';

// Formateur Management (Phase 8)
export { FormatorService } from './FormatorService';
export type {
  IFormateur,
  ISessionFormation,
  IInscription,
  IEvaluation,
  ISessionFeedback,
  ICertificate,
  IFormatorDashboardStats,
  ISessionStats,
  IParticipantSession,
  IFormatorSession,
  IPowerAppFormatorConfig,
  IGenerateCertificatePayload,
  ISessionReminderPayload,
  IAbsenceNotificationPayload
} from './FormatorTypes';

// 🧪 Diagnostic & Troubleshooting
export { DemandeServiceDiagnostic } from './DemandeServiceDiagnostic';

// 🧪 Backend Verification & Testing (Development)
export { BackendVerification } from './BackendVerification';

// 🎯 Dashboard & Approval Workflow (Phase 10)
export { ApprobationService, type IApprobation, type IApprobationStats, type ApprobationEtape, type ApprobationStatut } from './ApprobationService';
export { DashboardService, type IDashboardData, type IKPIFormations, type IKPIApprobations, type IKPIBudget, type IKPISessions, type IKPIEmployes } from './DashboardService';
export { QRCodeService, type IQRCodeData, type IPresenceRecord } from './QRCodeService';

