// ═══════════════════════════════════════════════════════════════════════════════
// LogService.ts - Gestion de l'audit trail
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface ILogEntry {
  Id?: number;
  Action: string;
  Entity: string;
  EntityID: string;
  ChangedBy?: string;
  Timestamp?: string;
  OldValues?: string;
  NewValues?: string;
  IPAddress?: string;
}

export class LogService {
  private static readonly LIST_NAME = 'LogEntries';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Audit trail logging');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  public static async getAllLogs(): Promise<ILogEntry[]> {
    try {
      return await PnPService.getListItems(this.LIST_NAME);
    } catch (error: unknown) {
      console.error('Erreur getAllLogs:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getLogsByEntity(entity: string): Promise<ILogEntry[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `Entity eq '${entity}'`});
    } catch (error: unknown) {
      console.error('Erreur getLogsByEntity:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getLogsByEntityID(entityId: string): Promise<ILogEntry[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `EntityID eq '${entityId}'`});
    } catch (error: unknown) {
      console.error('Erreur getLogsByEntityID:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getLogsByUser(userId: string): Promise<ILogEntry[]> {
    try {
      return await PnPService.queryList(this.LIST_NAME, {filter: `ChangedBy eq '${userId}'`});
    } catch (error: unknown) {
      console.error('Erreur getLogsByUser:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async logAction(log: ILogEntry): Promise<any> {
    try {
      log.Timestamp = new Date().toISOString();
      return await PnPService.createListItem(this.LIST_NAME, log);
    } catch (error: unknown) {
      console.error('Erreur logAction:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async getAuditTrail(entityId: string): Promise<ILogEntry[]> {
    try {
      return await this.getLogsByEntityID(entityId);
    } catch (error: unknown) {
      console.error('Erreur getAuditTrail:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getLogStats(): Promise<any> {
    try {
      const logs = await this.getAllLogs();
      return {
        totalLogs: logs.length,
        creates: logs.filter((l: ILogEntry) => l.Action === 'Create').length,
        updates: logs.filter((l: ILogEntry) => l.Action === 'Update').length,
        deletes: logs.filter((l: ILogEntry) => l.Action === 'Delete').length,
        archives: logs.filter((l: ILogEntry) => l.Action === 'Archive').length,
      };
    } catch (error: unknown) {
      console.error('Erreur getLogStats:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }
}

