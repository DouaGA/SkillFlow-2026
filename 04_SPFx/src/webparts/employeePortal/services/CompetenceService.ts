import { PnPService } from '../../../shared/services/PnPService';

export interface ICompetence {
  Id?: number;
  Title?: string;
  Description?: string;
}

export const CompetenceService = {
  LIST_NAME: 'Competences',

  getAll: async (): Promise<ICompetence[]> => {
    try {
      const items = await PnPService.queryList<any>(CompetenceService.LIST_NAME, { orderBy: 'Title' });
      return items.map((i: any) => ({ Id: i.Id, Title: i.Title, Description: i.Description }));
    } catch (error) {
      console.error('Error fetching competences:', error);
      return [];
    }
  },

  create: async (payload: Partial<ICompetence>): Promise<ICompetence> => {
    try {
      const result = await PnPService.createListItem<any>(CompetenceService.LIST_NAME, {
        Title: payload.Title,
        Description: payload.Description
      });
      return { Id: result.Id, Title: result.Title, Description: result.Description } as ICompetence;
    } catch (error) {
      console.error('Error creating competence:', error);
      throw error;
    }
  },

  delete: async (id: number) => {
    try {
      await PnPService.deleteListItem(CompetenceService.LIST_NAME, id);
    } catch (error) {
      console.error('Error deleting competence:', error);
      throw error;
    }
  }
};
