// ═══════════════════════════════════════════════════════════════════════════════
// IntegrationService.ts - Journal d'audit des transactions & intégrations
// Liste SharePoint: IntegrationLogs (Colonnes: Title, Date, Statut, NbEmployes)
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

/**
 * Interface alignée sur les colonnes RÉELLES de la liste SharePoint "IntegrationLogs"
 */
export interface IIntegrationLog {
  Id?: number;
  Title: string;         // Titre de l'action (ex: "Vérification Sentinel", "Analyse CV")
  Date: string;          // Date ISO de la transaction
  Statut: string;        // Success | Failed | Blocked | Warning | Pending
  NbEmployes: number;    // Nombre d'employés impliqués dans la transaction
  // Champs supplémentaires non visibles dans la vue par défaut mais existants
  System?: string;       // Nom du système (Sentinel, OCR, Graph, SharePoint)
  Action?: string;       // Type d'action détaillé
  Details?: string;      // Détails techniques (payload, erreur, etc.)
  UserEmail?: string;    // Email de l'utilisateur ayant déclenché la transaction
  Duration?: number;     // Durée de la transaction en millisecondes
  RequestHash?: string;  // Hash SHA-256 de la requête pour traçabilité
}

/**
 * Types d'actions standardisés pour le journal d'audit
 */
export enum AuditAction {
  // ── Sécurité & IA ──
  SENTINEL_CHECK       = 'Vérification Sentinel',
  SENTINEL_BLOCKED     = 'Requête Bloquée par Sentinel',
  AI_CHAT              = 'Chat IA Sécurisé',
  AI_ANALYSIS          = 'Analyse IA',
  CV_EXTRACTION        = 'Extraction CV (OCR)',
  // ── Gestion des formations ──
  DEMANDE_CREATED      = 'Nouvelle Demande Formation',
  DEMANDE_APPROVED     = 'Demande Approuvée',
  DEMANDE_REJECTED     = 'Demande Refusée',
  SESSION_CREATED      = 'Session Créée',
  SESSION_ACCEPTED     = 'Session Acceptée par Formateur',
  CERTIFICAT_GENERATED = 'Certificat Généré',
  // ── Intégrations externes ──
  GRAPH_SYNC           = 'Synchronisation Microsoft Graph',
  BUDGET_UPDATE        = 'Mise à Jour Budget',
  PROFILE_PROVISION    = 'Auto-Provisionnement Profil'
}

/**
 * Systèmes source pour la catégorisation
 */
export enum AuditSystem {
  SENTINEL    = 'Sentinel',
  OCR         = 'OCR HuggingFace',
  GRAPH       = 'Microsoft Graph',
  SHAREPOINT  = 'SharePoint',
  SKILLFLOW   = 'SkillFlow IA'
}

export class IntegrationService {
  private static readonly LIST_NAME = 'IntegrationLogs';

  // ────────────── MAPPING DTO ──────────────

  /**
   * Mappe un item SharePoint brut vers IIntegrationLog
   */
  private static mapToLog(item: any): IIntegrationLog {
    const title = item.Title || '';
    let statut = item.Statut || item.Status || '';
    let system = item.System || '';
    let duration = Number(item.Duration) || 0;
    let userEmail = item.UserEmail || '';

    // Si nous n'avons que le Title concaténé, extraire les champs
    if (title.startsWith('[') && (!statut || statut === 'Unknown' || statut === '')) {
      try {
        const firstBracketEnd = title.indexOf(']');
        if (firstBracketEnd > 0) {
          const parsedStatut = title.substring(1, firstBracketEnd);
          if (['Success', 'Failed', 'Blocked', 'Warning', 'Pending'].indexOf(parsedStatut) > -1) {
            statut = parsedStatut;
          }
        }

        // Parse System
        const sysMatch = title.match(/\|\s*Sys:\s*([^|]+)/);
        if (sysMatch) {
          system = sysMatch[1].trim();
        }

        // Parse Duration
        const durMatch = title.match(/\|\s*Dur:\s*(\d+)ms/);
        if (durMatch) {
          duration = Number(durMatch[1]) || 0;
        }

        // Parse UserEmail
        const userMatch = title.match(/\|\s*User:\s*([^|]+)/);
        if (userMatch) {
          userEmail = userMatch[1].trim();
        }
      } catch (e) {
        console.warn('[IntegrationService] Error parsing log Title:', e);
      }
    }

    return {
      Id: item.Id,
      Title: title,
      Date: item.Date || item.Created || new Date().toISOString(),
      Statut: statut || 'Unknown',
      NbEmployes: Number(item.NbEmployes) || 0,
      System: system || '',
      Action: item.Action || '',
      Details: item.Details || '',
      UserEmail: userEmail || '',
      Duration: duration || 0,
      RequestHash: item.RequestHash || ''
    };
  }

  /**
   * Mappe un IIntegrationLog vers un payload SharePoint
   */
  private static mapToSPItem(log: Partial<IIntegrationLog>): any {
    const data: any = {};
    
    // STRATÉGIE DE SÉCURITÉ MAXIMALE :
    // On concatène TOUTES les infos dans le 'Title' car c'est la seule colonne 
    // GARANTIE d'exister dans n'importe quelle liste SharePoint.
    const fullMessage = `[${log.Statut}] ${log.Title} | Sys: ${log.System} | Dur: ${log.Duration}ms | User: ${log.UserEmail}`;
    data.Title = fullMessage.substring(0, 255);
    
    // Les autres colonnes sont omises pour éviter les erreurs "Property does not exist" 
    // si l'utilisateur n'a pas créé les colonnes personnalisées.
    
    return data;
  }

  // ────────────── LECTURE ──────────────

  /**
   * Récupère tous les logs d'intégration
   */
  public static async getAllLogs(): Promise<IIntegrationLog[]> {
    try {
      const items = await PnPService.queryList<any>(this.LIST_NAME, {
        orderBy: 'Id',
        ascending: false,
        top: 500
      });
      return items.map(item => this.mapToLog(item));
    } catch (error) {
      console.error('❌ [IntegrationService] Error fetching logs:', error);
      return [];
    }
  }

  /**
   * Récupère les logs filtrés par système
   */
  public static async getLogsBySystem(system: string): Promise<IIntegrationLog[]> {
    try {
      const all = await this.getAllLogs();
      return all.filter(l => l.System?.toLowerCase() === system.toLowerCase());
    } catch (error) {
      console.error('❌ [IntegrationService] Error filtering by system:', error);
      return [];
    }
  }

  /**
   * Récupère les logs filtrés par statut
   */
  public static async getLogsByStatut(statut: string): Promise<IIntegrationLog[]> {
    try {
      const all = await this.getAllLogs();
      return all.filter(l => l.Statut?.toLowerCase() === statut.toLowerCase());
    } catch (error) {
      console.error('❌ [IntegrationService] Error filtering by statut:', error);
      return [];
    }
  }

  // ────────────── ÉCRITURE ──────────────

  /**
   * ✅ Méthode principale: Enregistre une transaction dans le journal d'audit
   * Utilisée par AIService, DemandeService, SessionService, etc.
   */
  public static async logTransaction(
    action: AuditAction | string,
    system: AuditSystem | string,
    statut: 'Success' | 'Failed' | 'Blocked' | 'Warning' | 'Pending',
    options?: {
      nbEmployes?: number;
      details?: string;
      userEmail?: string;
      duration?: number;
      requestHash?: string;
    }
  ): Promise<IIntegrationLog | null> {
    try {
      const log: Partial<IIntegrationLog> = {
        Title: `[${system}] ${action}`,
        Date: new Date().toISOString(),
        Statut: statut,
        NbEmployes: options?.nbEmployes || 1,
        System: system,
        Action: action,
        Details: options?.details ? options.details.substring(0, 255) : '', // SharePoint text limit
        UserEmail: options?.userEmail || '',
        Duration: options?.duration || 0,
        RequestHash: options?.requestHash || ''
      };

      const spItem = this.mapToSPItem(log);
      const result = await PnPService.createListItem<any>(this.LIST_NAME, spItem);
      console.log(`📋 [IntegrationService] Transaction logged: ${log.Title} → ${statut}`);
      return this.mapToLog(result);
    } catch (error) {
      // Le logging ne doit JAMAIS bloquer l'application
      console.warn('⚠️ [IntegrationService] Failed to log transaction (non-blocking):', error);
      return null;
    }
  }

  /**
   * 🔐 Raccourci: Log une vérification Sentinel
   */
  public static async logSentinelCheck(
    userEmail: string,
    prompt: string,
    statut: 'Success' | 'Blocked' | 'Failed',
    duration: number,
    aiResponse?: string
  ): Promise<void> {
    const hash = await this.generateHash(prompt);
    await this.logTransaction(
      statut === 'Blocked' ? AuditAction.SENTINEL_BLOCKED : AuditAction.SENTINEL_CHECK,
      AuditSystem.SENTINEL,
      statut,
      {
        userEmail,
        duration,
        requestHash: hash,
        details: statut === 'Blocked'
          ? `Prompt bloqué: "${prompt.substring(0, 80)}..."`
          : `Réponse IA: ${(aiResponse || '').substring(0, 120)}...`
      }
    );
  }

  /**
   * 📊 Statistiques consolidées pour le Dashboard Admin
   */
  public static async getAuditStats(): Promise<{
    total: number;
    success: number;
    failed: number;
    blocked: number;
    bySystems: Record<string, number>;
    last24h: number;
    avgDuration: number;
  }> {
    try {
      const logs = await this.getAllLogs();
      const now = Date.now();
      const h24 = 24 * 60 * 60 * 1000;

      const bySystems: Record<string, number> = {};
      logs.forEach(l => {
        const sys = l.System || 'Autre';
        bySystems[sys] = (bySystems[sys] || 0) + 1;
      });

      const durations = logs.filter(l => l.Duration && l.Duration > 0).map(l => l.Duration!);
      const avgDuration = durations.length > 0
        ? Math.round(durations.reduce((a, b) => a + b, 0) / durations.length)
        : 0;

      return {
        total: logs.length,
        success: logs.filter(l => l.Statut === 'Success').length,
        failed: logs.filter(l => l.Statut === 'Failed').length,
        blocked: logs.filter(l => l.Statut === 'Blocked').length,
        bySystems,
        last24h: logs.filter(l => {
          const logDate = new Date(l.Date).getTime();
          return (now - logDate) < h24;
        }).length,
        avgDuration
      };
    } catch (error) {
      console.error('❌ [IntegrationService] Error computing stats:', error);
      return { total: 0, success: 0, failed: 0, blocked: 0, bySystems: {}, last24h: 0, avgDuration: 0 };
    }
  }

  // ────────────── UTILITAIRES ──────────────

  /**
   * Génère un hash SHA-256 simple pour la traçabilité des requêtes
   */
  private static async generateHash(input: string): Promise<string> {
    try {
      const encoder = new TextEncoder();
      const data = encoder.encode(input + Date.now().toString());
      const hashBuffer = await crypto.subtle.digest('SHA-256', data);
      const hashArray = Array.from(new Uint8Array(hashBuffer));
      return hashArray.map(b => b.toString(16).padStart(2, '0')).join('').substring(0, 16);
    } catch {
      // Fallback si crypto.subtle n'est pas disponible
      return Math.random().toString(36).substring(2, 18);
    }
  }

  /**
   * Nettoie les anciens logs (conservation: 90 jours)
   */
  public static async cleanupOldLogs(retentionDays: number = 90): Promise<number> {
    try {
      const all = await this.getAllLogs();
      const cutoff = Date.now() - (retentionDays * 24 * 60 * 60 * 1000);
      let deleted = 0;

      for (const log of all) {
        if (log.Id && new Date(log.Date).getTime() < cutoff) {
          await PnPService.deleteListItem(this.LIST_NAME, log.Id);
          deleted++;
        }
      }

      console.log(`🗑️ [IntegrationService] Cleaned up ${deleted} logs older than ${retentionDays} days`);
      return deleted;
    } catch (error) {
      console.error('❌ [IntegrationService] Cleanup error:', error);
      return 0;
    }
  }
}
