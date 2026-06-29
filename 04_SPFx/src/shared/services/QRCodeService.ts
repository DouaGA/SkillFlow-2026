/**
 * QRCodeService - Structure pour la présence aux sessions (QR code placeholder)
 * PLACEHOLDER - Power Automate gérera la génération du QR code
 */

import { PnPService } from './PnPService';
import { SessionService } from './SessionService';

export interface IQRCodeData {
  sessionId: number;
  sessionTitle: string;
  dateDebut: string;
  code?: string;
}

export interface IPresenceRecord {
  Id?: number;
  SessionId: number;
  EmployeId: number;
  EmployeEmail: string;
  EmployeNom: string;
  TimeIn: string;
  TimeOut?: string;
  Present: boolean;
  QRCodeValidated?: boolean;
  Duree?: number;
}

export class QRCodeService {
  private static readonly PRESENCE_LIST = 'PresenceSessions';

  /**
   * Initialise la liste de présence
   */
  public static async initializePresenceList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(
        this.PRESENCE_LIST,
        'Enregistrement de la présence aux sessions'
      );

      const fieldsToAdd = [
        { name: 'SessionId', type: 'number' },
        { name: 'EmployeId', type: 'number' },
        { name: 'EmployeEmail', type: 'text' },
        { name: 'EmployeNom', type: 'text' },
        { name: 'TimeIn', type: 'datetime' },
        { name: 'TimeOut', type: 'datetime' },
        { name: 'Present', type: 'boolean' },
        { name: 'QRCode', type: 'text' },
        { name: 'QRCodeValidated', type: 'boolean' },
        { name: 'Duree', type: 'number' }
      ];

      for (const field of fieldsToAdd) {
        await PnPService.addFieldToList(this.PRESENCE_LIST, field.name, field.type as any, false);
      }

      console.log('✅ Presence list initialized');
    } catch (error) {
      console.error('❌ Error initializing presence list:', error);
      throw error;
    }
  }

  /**
   * Enregistre la présence d'un employé
   */
  public static async recordPresence(
    sessionId: number,
    employeId: number,
    employeEmail: string,
    employeNom: string
  ): Promise<IPresenceRecord | null> {
    try {
      const timeIn = new Date().toISOString();

      const itemData = {
        Title: `${employeNom} - Session ${sessionId}`,
        SessionId: sessionId,
        EmployeId: employeId,
        EmployeEmail: employeEmail,
        EmployeNom: employeNom,
        TimeIn: timeIn,
        Present: true
      };

      const result = await PnPService.createListItem<any>(this.PRESENCE_LIST, itemData);
      return result ? this.mapToIPresenceRecord(result) : null;
    } catch (error) {
      console.error('❌ Error recording presence:', error);
      return null;
    }
  }

  /**
   * Récupère la présence par session et employé
   */
  public static async getPresenceBySessionAndEmploye(
    sessionId: number,
    employeId: number
  ): Promise<IPresenceRecord | null> {
    try {
      const items = await PnPService.queryList<any>(this.PRESENCE_LIST, {
        filter: `SessionId eq ${sessionId} and EmployeId eq ${employeId}`
      });
      return items.length > 0 ? this.mapToIPresenceRecord(items[0]) : null;
    } catch (error) {
      console.error('❌ Error getting presence:', error);
      return null;
    }
  }

  /**
   * Récupère toutes les présences pour une session
   */
  public static async getPresencesBySession(sessionId: number): Promise<IPresenceRecord[]> {
    try {
      const items = await PnPService.queryList<any>(this.PRESENCE_LIST, {
        filter: `SessionId eq ${sessionId}`,
        orderBy: 'TimeIn'
      });
      return items.map(item => this.mapToIPresenceRecord(item));
    } catch (error) {
      console.error('❌ Error getting presences by session:', error);
      return [];
    }
  }

  /**
   * Récupère toutes les présences d'un employé
   */
  public static async getPresencesByEmploye(employeId: number): Promise<IPresenceRecord[]> {
    try {
      const items = await PnPService.queryList<any>(this.PRESENCE_LIST, {
        filter: `EmployeId eq ${employeId}`,
        orderBy: 'TimeIn',
        ascending: false
      });
      return items.map(item => this.mapToIPresenceRecord(item));
    } catch (error) {
      console.error('❌ Error getting presences by employe:', error);
      return [];
    }
  }

  /**
   * Récupère une présence par ID
   */
  public static async getPresenceById(presenceId: number): Promise<IPresenceRecord | null> {
    try {
      const item = await PnPService.getListItem<any>(this.PRESENCE_LIST, presenceId);
      return item ? this.mapToIPresenceRecord(item) : null;
    } catch (error) {
      console.error(`❌ Error getting presence ${presenceId}:`, error);
      return null;
    }
  }

  /**
   * Calcule le taux de présence pour une session
   */
  public static async getSessionAttendanceRate(sessionId: number): Promise<number> {
    try {
      const session = await SessionService.getSessionById(sessionId);
      if (!session) return 0;

      const presences = await this.getPresencesBySession(sessionId);
      const presentCount = presences.filter(p => p.Present).length;

      return session.PlacesMax > 0 ? Math.round((presentCount / session.PlacesMax) * 100) : 0;
    } catch (error) {
      console.error('❌ Error calculating attendance rate:', error);
      return 0;
    }
  }

  /**
   * Génère un rapport de présence pour une session
   */
  public static async getAttendanceReport(sessionId: number): Promise<{
    sessionId: number;
    totalPlaces: number;
    presents: number;
    absents: number;
    tauxPresence: number;
    details: IPresenceRecord[];
  } | null> {
    try {
      const session = await SessionService.getSessionById(sessionId);
      if (!session) return null;

      const presences = await this.getPresencesBySession(sessionId);
      const presents = presences.filter(p => p.Present).length;
      const absents = session.PlacesMax - presents;

      return {
        sessionId,
        totalPlaces: session.PlacesMax,
        presents,
        absents,
        tauxPresence: Math.round((presents / session.PlacesMax) * 100),
        details: presences
      };
    } catch (error) {
      console.error('❌ Error generating attendance report:', error);
      return null;
    }
  }

  // ────────────── PRIVATE METHODS ──────────────

  private static mapToIPresenceRecord(item: any): IPresenceRecord {
    return {
      Id: item.Id,
      SessionId: item.SessionId,
      EmployeId: item.EmployeId,
      EmployeEmail: item.EmployeEmail || '',
      EmployeNom: item.EmployeNom || '',
      TimeIn: item.TimeIn || '',
      TimeOut: item.TimeOut,
      Present: item.Present !== false,
      QRCodeValidated: item.QRCodeValidated,
      Duree: item.Duree
    };
  }
}
