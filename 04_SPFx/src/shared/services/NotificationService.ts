// ═══════════════════════════════════════════════════════════════════════════════
// NotificationService.ts - Gestion de la notification queue
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface INotification {
  Id?: number;
  Recipient: string;
  NotificationType: string;
  Subject: string;
  Body: string;
  RelatedEntity?: string;
  RelatedEntityID?: string;
  Status?: string;
  CreatedAt?: string;
  SentAt?: string;
  RetryCount?: number;
}

export class NotificationService {
  private static readonly LIST_NAME = 'NotificationQueue';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Gestion des notifications');
      
      const fieldsToAdd = [
        { name: 'Recipient', type: 'lookup' },
        { name: 'NotificationType', type: 'choice' },
        { name: 'Subject', type: 'text' },
        { name: 'Body', type: 'text' },
        { name: 'RelatedEntity', type: 'text' },
        { name: 'RelatedEntityID', type: 'text' },
        { name: 'Status', type: 'choice' },
        { name: 'CreatedAt', type: 'datetime' },
        { name: 'SentAt', type: 'datetime' },
        { name: 'RetryCount', type: 'number' }
      ];

      for (const field of fieldsToAdd) {
        await PnPService.addFieldToList(this.LIST_NAME, field.name, field.type, false);
      }
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }



  public static async getAllNotifications(): Promise<INotification[]> {
    try {
      return await PnPService.getListItems('NotificationQueue');
    } catch (error: unknown) {
      console.error('Erreur getAllNotifications:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getNotificationsByRecipient(recipientId: string): Promise<INotification[]> {
    try {
      return await PnPService.queryList<INotification>(this.LIST_NAME, {
        filter: `Recipient eq '${recipientId}'`
      });
    } catch (error: unknown) {
      console.error('Erreur getNotificationsByRecipient:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getNotificationsByStatus(status: string): Promise<INotification[]> {
    try {
      return await PnPService.queryList<INotification>(this.LIST_NAME, {
        filter: `Status eq '${status}'`
      });
    } catch (error: unknown) {
      console.error('Erreur getNotificationsByStatus:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getPendingNotifications(): Promise<INotification[]> {
    try {
      return await this.getNotificationsByStatus('Pending');
    } catch (error: unknown) {
      console.error('Erreur getPendingNotifications:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async queueNotification(notification: INotification): Promise<any> {
    try {
      const itemData = {
        Recipient: notification.Recipient,
        NotificationType: notification.NotificationType,
        Subject: notification.Subject,
        Body: notification.Body,
        RelatedEntity: notification.RelatedEntity,
        RelatedEntityID: notification.RelatedEntityID,
        Status: 'Pending',
        CreatedAt: new Date().toISOString(),
        RetryCount: 0
      };
      return await PnPService.createListItem(this.LIST_NAME, itemData);
    } catch (error: unknown) {
      console.error('Erreur queueNotification:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async markNotificationAsSent(id: number): Promise<void> {
    try {
      const notification = await PnPService.getListItem<INotification>(this.LIST_NAME, id);
      if (notification) {
        await PnPService.updateListItem(this.LIST_NAME, id, {
          Status: 'Sent',
          SentAt: new Date().toISOString()
        });
      }
    } catch (error: unknown) {
      console.error('Erreur markNotificationAsSent:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async markNotificationAsFailed(id: number): Promise<void> {
    try {
      const notification = await PnPService.getListItem<INotification>(this.LIST_NAME, id);
      if (notification) {
        await PnPService.updateListItem(this.LIST_NAME, id, {
          Status: 'Failed',
          RetryCount: (notification.RetryCount || 0) + 1
        });
      }
    } catch (error: unknown) {
      console.error('Erreur markNotificationAsFailed:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async deleteNotification(id: number): Promise<void> {
    try {
      await PnPService.deleteListItem(this.LIST_NAME, id);
    } catch (error: unknown) {
      console.error('Erreur deleteNotification:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }

  public static async getNotificationStats(): Promise<any> {
    try {
      const notifications = await this.getAllNotifications();
      return {
        total: notifications.length,
        pending: notifications.filter((n: INotification) => n.Status === 'Pending').length,
        sent: notifications.filter((n: INotification) => n.Status === 'Sent').length,
        failed: notifications.filter((n: INotification) => n.Status === 'Failed').length,
        avgRetries: notifications.length > 0
          ? notifications.reduce((sum: number, n: INotification) => sum + (n.RetryCount || 0), 0) / notifications.length
          : 0,
      };
    } catch (error: unknown) {
      console.error('Erreur getNotificationStats:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }
}


