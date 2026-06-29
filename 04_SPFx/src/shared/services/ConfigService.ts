// ═══════════════════════════════════════════════════════════════════════════════
// ConfigService.ts - Gestion de la configuration globale
// ═══════════════════════════════════════════════════════════════════════════════

import { PnPService } from './PnPService';

export interface IConfig {
  Id?: number;
  ConfigKey: string;
  ConfigValue: string;
  Category?: string;
  Description?: string;
  LastModified?: string;
  ModifiedBy?: string;
}

export class ConfigService {
  private static readonly LIST_NAME = 'ConfigurationListes';

  public static async initializeList(): Promise<void> {
    try {
      await PnPService.createListIfNotExists(this.LIST_NAME, 'Global configuration');
    } catch (error) {
      console.error('Erreur initializeList:', error instanceof Error ? error.message : String(error));
    }
  }

  public static async getAllConfigs(): Promise<IConfig[]> {
    try {
      return await PnPService.getListItems(this.LIST_NAME);
    } catch (error: unknown) {
      console.error('Erreur getAllConfigs:', error instanceof Error ? error.message : String(error));
      return [];
    }
  }

  public static async getConfigByKey(key: string): Promise<string | null> {
    try {
      const configs = await PnPService.queryList(this.LIST_NAME, {filter: `ConfigKey eq '${key}'`});
      if (configs.length > 0) {
        return configs[0].ConfigValue || null;
      }
      return null;
    } catch (error: unknown) {
      console.error('Erreur getConfigByKey:', error instanceof Error ? error.message : String(error));
      return null;
    }
  }

  public static async setConfigByKey(key: string, value: string, category?: string): Promise<void> {
    try {
      const existing = await PnPService.queryList(this.LIST_NAME, {filter: `ConfigKey eq '${key}'`});
      if (existing.length > 0) {
        await PnPService.updateListItem(this.LIST_NAME, existing[0].Id, { ConfigValue: value, Category: category });
      } else {
        await PnPService.createListItem(this.LIST_NAME, { ConfigKey: key, ConfigValue: value, Category: category });
      }
    } catch (error: unknown) {
      console.error('Erreur setConfigByKey:', error instanceof Error ? error.message : String(error));
      throw error;
    }
  }
}


