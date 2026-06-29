/**
 * @shared/types/index.ts - Point central pour TOUS les types
 * 
 * Cette est le single source of truth pour les types utilisés dans l'application
 * Tous les composants importent depuis ce fichier pour éviter les duplications
 */

// Services - Interfaces principaux
export { type IFormation } from '../services/FormationService';
export { type ISession, type ISessionParticipant } from '../services/SessionService';
export { type ICertificat } from '../services/CertificatService';
export { type IEmploye, type ICompetence, type IAvancement } from '../services/EmployeService';
export { type IDemande, type DemandeStatut } from '../services/DemandeService';

// Enterprise Services
export { type IDepartement } from '../services/DepartementService';
export { type IEquipe } from '../services/EquipeService';
export { type IBudget } from '../services/BudgetService';
export { type IPoste } from '../services/PosteService';
export { type IFacture } from '../services/FactureService';
export { type ITarif } from '../services/TarifService';
export { type IPlanDev } from '../services/PlanDevService';
export { type ISalle } from '../services/SalleService';
export { type IEval360 } from '../services/Eval360Service';
export { type ITalentMatrix } from '../services/TalentMatrixService';
export { type ISuccession } from '../services/SuccessionService';
export { type IAudit } from '../services/AuditService';

// Infrastructure Services
export { type INonConformite } from '../services/NonConformiteService';
export { type ILogEntry } from '../services/LogService';
export { type INotification } from '../services/NotificationService';
export { type IExportJob } from '../services/ExportService';
export { type IIntegrationLog } from '../services/IntegrationService';
export { type IConfig } from '../services/ConfigService';

// Hooks
export { type UseSharePointDataResult } from '../hooks/useSharePointData';
