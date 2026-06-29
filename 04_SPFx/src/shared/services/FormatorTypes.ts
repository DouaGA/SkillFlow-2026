/**
 * FormatorTypes.ts - Types et interfaces pour Power App Formateurs
 */

export interface IFormateur {
  Id?: number;
  Title: string;              // Nom complet
  Email: string;
  Specialites?: string;       // Domaines d'expertise
  Domaines?: string;          // Domaines d'enseignement
  BiographieAbrege?: string;
  PhotoURL?: string;
  DateEmbauche?: Date;
}

export interface ISessionFormation {
  Id?: number;
  FormationId: number;        // Lookup CatalogueFormations
  FormationTitre: string;
  FormateurId: number;        // Lookup Formateurs
  FormateurNom: string;
  DateDebut: Date | string;
  DateFin: Date | string;
  HeureDebut: string;         // HH:MM format
  HeureFin: string;
  Location: string;           // Lieu physique ou "Online"
  Salle?: string;             // Alias SP pour Location
  MeetingLink?: string;       // URL Teams/Zoom si online
  MaxParticipants: number;
  CurrentParticipants: number;
  Status: 'Planifiée' | 'En cours' | 'Complétée' | 'Annulée';
  Notes?: string;             // Notes formateur
}

export interface IInscription {
  Id?: number;
  SessionId: number;          // Lookup Sessions
  EmployeId: number;          // Lookup Employes
  EmployeNom: string;
  EmployeEmail: string;
  DateInscription: Date;
  Status: 'Inscrit' | 'Present' | 'Absent' | 'Completed';
  HoursAttended?: number;     // Heures réelles de présence
  JustificationAbsence?: string;
  Score?: number;             // Score final 0-100
  CertificateURL?: string;    // Lien certificat généré
}

export interface IEvaluation {
  Id?: number;
  InscriptionId: number;
  SessionId: number;
  EmployeId: number;
  DateEvaluation: Date;
  ComprehensionScore: number;         // 0-100
  SkillAcquisitionScore: number;      // 0-100
  ParticipationScore: number;         // 0-100
  OverallScore: number;               // Moyenne des 3 scores
  Feedback: string;                   // Commentaires formateur
  Strengths?: string;                 // Points forts
  Improvements?: string;              // Points à améliorer
}

export interface ISessionFeedback {
  Id?: number;
  SessionId: number;
  FormateurId: number;
  DateFeedback: Date;
  MoyenneComprehension: number;       // Score moyen participants
  MoyenneEngagement: number;          // Engagement moyen
  DifficultyLevel: 'Trop facile' | 'Bon' | 'Trop difficile';
  TempsAdjustment: 'Trop rapide' | 'Suffisant' | 'Trop lent';
  MaterialQuality: number;             // 0-100
  ParticipantFeedback?: string;       // Feedback collecté
}

export interface ICertificate {
  Id?: number;
  InscriptionId: number;
  SessionId: number;
  EmployeId: number;
  FormationId: number;
  DateIssued: Date;
  CertificateNumber: string;  // Numéro unique
  Score: number;
  URL: string;                // Lien au PDF
  Status: 'Generated' | 'Sent' | 'Downloaded';
}

export interface IFormatorDashboardStats {
  totalSessions: number;
  totalParticipants: number;
  totalHoursDelivered: number;
  averageSatisfaction: number;  // 0-5
  successRate: number;          // % de participants avec score > 70
  certificatesIssued: number;
  pendingEvaluations: number;
  // Budget
  budgetConsomme?: number;
  budgetTotal?: number;
  budgetRestant?: number;
}

export interface ISessionStats {
  sessionId: number;
  formationName: string;
  totalParticipants: number;
  presentCount: number;
  absentCount: number;
  lateCount: number;
  averageScore: number;
  satisfactionRate: number;  // 0-5
  completionRate: number;    // % completed
}

export interface IParticipantSession {
  // Données affichées dans la liste des participants
  inscriptionId: number;
  employeeId: number;
  employeeName: string;
  employeeEmail: string;
  arrivalTime?: string;       // HH:MM
  status: 'Present' | 'Absent' | 'Late' | 'Completed';
  hoursAttended: number;
  score?: number;
  certificateEarned?: boolean;
  justification?: string;     // Si absent
}

export interface IFormatorSession {
  // Vue formateur d'une session
  session: ISessionFormation;
  participants: IParticipantSession[];
  stats: ISessionStats;
  evaluations?: IEvaluation[];
}

export interface IPowerAppFormatorConfig {
  appId: string;
  tenantId: string;
  environmentId: string;
  formatorId: number;           // ID du formateur connecté
  sharePointUrl: string;
}

/**
 * Énumérations et constantes
 */

export enum ParticipantStatus {
  INSCRIT = 'Inscrit',
  PRESENT = 'Present',
  ABSENT = 'Absent',
  COMPLETED = 'Completed'
}

export enum SessionStatus {
  PLANIFIEE = 'Planifiée',
  EN_COURS = 'En cours',
  COMPLETEE = 'Complétée',
  ANNULEE = 'Annulée'
}

export enum DifficultyLevel {
  TOO_EASY = 'Trop facile',
  GOOD = 'Bon',
  TOO_HARD = 'Trop difficile'
}

export enum TempsAdjustment {
  TOO_FAST = 'Trop rapide',
  SUFFICIENT = 'Suffisant',
  TOO_SLOW = 'Trop lent'
}

export enum CertificateStatus {
  GENERATED = 'Generated',
  SENT = 'Sent',
  DOWNLOADED = 'Downloaded'
}

/**
 * Interfaces pour Power Automate integration
 */

export interface IGenerateCertificatePayload {
  employeeName: string;
  employeeEmail: string;
  formationName: string;
  score: number;
  dateCompleted: Date;
  certificateNumber: string;
}

export interface ISessionReminderPayload {
  formatorEmail: string;
  formatorName: string;
  formationName: string;
  sessionDate: Date;
  sessionTime: string;
  participantCount: number;
  location: string;
}

export interface IAbsenceNotificationPayload {
  employeeEmail: string;
  employeeName: string;
  formationName: string;
  sessionDate: Date;
  justificationRequired: boolean;
}
