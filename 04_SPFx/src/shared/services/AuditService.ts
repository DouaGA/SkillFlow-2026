// ═══════════════════════════════════════════════════════════════════════════════
// AuditService.ts - Gestion des audit formations
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface IAudit {
  Id?: number;
  Formation: string;
  Session: string;
  Attendees?: string[];
  ActuelAttendance?: number;
  Feedback?: number;
  CertificatesIssued?: number;
  DateAudit?: string;
  RemarquesAudit?: string;
  Conformite?: boolean;
}

export class AuditService {
  private static readonly LIST_NAME = 'AuditFormations';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Gestion des audits');
      
      const fieldsToAdd = [
        { name: 'Formation', type: 'lookup' },
        { name: 'Session', type: 'lookup' },
        { name: 'Attendees', type: 'text' },
        { name: 'ActuelAttendance', type: 'number' },
        { name: 'Feedback', type: 'number' },
        { name: 'CertificatesIssued', type: 'number' },
        { name: 'DateAudit', type: 'datetime' },
        { name: 'RemarquesAudit', type: 'text' },
        { name: 'Conformite', type: 'boolean' }
      ];

      for (const field of fieldsToAdd) {
        await PnPService.addFieldToList(this.LIST_NAME, field.name, field.type, false);
      }
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  public static async getAllAudits(): Promise<IAudit[]> {
    try {
      return await PnPService.getListItems('AuditFormations');
    } catch (error: unknown) {
      console.error('Erreur getAllAudits:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getAuditById(id: number): Promise<IAudit | null> {
    try {
      return await PnPService.getListItem<IAudit>(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur getAuditById:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async getAuditsByFormation(formationId: number): Promise<IAudit[]> {
    try {
      return await PnPService.queryList<IAudit>(this.LIST_NAME, {
        filter: `Formation eq '${formationId}'`
      });
    } catch (error: unknown) {
      console.error('Erreur getAuditsByFormation:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getAuditsBySession(sessionId: number): Promise<IAudit | null> {
    try {
      const items = await PnPService.queryList<IAudit>(this.LIST_NAME, {
        filter: `Session eq '${sessionId}'`
      });
      return items.length > 0 ? items[0] : null;
    } catch (error: unknown) {
      console.error('Erreur getAuditsBySession:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async createAudit(audit: IAudit): Promise<any> {
    try {
      return await PnPService.createListItem(this.LIST_NAME, {
        ...audit,
        DateAudit: new Date().toISOString()
      });
    } catch (error: unknown) {
      console.error('Erreur createAudit:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async updateAudit(id: number, audit: IAudit): Promise<any> {
    try {
      return await PnPService.updateListItem(this.LIST_NAME, id, audit);
    } catch (error: unknown) {
      console.error('Erreur updateAudit:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deleteAudit(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deleteAudit:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async getAuditStats(): Promise<any> {
    try {
      const audits = await this.getAllAudits();
      const conformes = audits.filter((a: IAudit) => a.Conformite).length;
      const nonConformes = audits.filter((a: IAudit) => !a.Conformite).length;
      
      return {
        totalAudits: audits.length,
        conformes: conformes,
        nonConformes: nonConformes,
        tauxConformite: audits.length > 0 ? ((conformes / audits.length) * 100).toFixed(2) : 0,
        feedbackMoyen: audits.length > 0 ? (audits.reduce((sum: number, a: IAudit) => sum + (a.Feedback || 0), 0) / audits.length).toFixed(2) : 0,
      };
    } catch (error: unknown) {
      console.error('Erreur getAuditStats:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }
}


