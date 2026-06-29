import { PnPService } from '../../../shared/services/PnPService';

export interface IPortfolioItem {
  Id?: number;
  Title?: string;
  FileUrl?: string;
  EmployeId?: number;
}

export const PortfolioService = {
  LIST_NAME: 'Portfolios',

  getAll: async (): Promise<IPortfolioItem[]> => {
    try {
      const items = await PnPService.queryList<any>(PortfolioService.LIST_NAME, { orderBy: 'Id' });
      return items.map((i: any) => ({ Id: i.Id, Title: i.Title, FileUrl: i.FileUrl, EmployeId: i.EmployeId }));
    } catch (error) {
      console.error('Error fetching portfolio items:', error);
      return [];
    }
  },

  create: async (payload: Partial<IPortfolioItem>): Promise<IPortfolioItem> => {
    try {
      const item = {
        Title: payload.Title,
        FileUrl: payload.FileUrl,
        EmployeId: payload.EmployeId
      };
      const result = await PnPService.createListItem<any>(PortfolioService.LIST_NAME, item);
      return { Id: result.Id, Title: result.Title, FileUrl: result.FileUrl } as IPortfolioItem;
    } catch (error) {
      console.error('Error creating portfolio item:', error);
      throw error;
    }
  },

  delete: async (id: number) => {
    try {
      await PnPService.deleteListItem(PortfolioService.LIST_NAME, id);
    } catch (error) {
      console.error('Error deleting portfolio item:', error);
      throw error;
    }
  }
};
