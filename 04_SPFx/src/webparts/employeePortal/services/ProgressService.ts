export interface IProgress {
  Id?: number;
  FormationId?: number;
  FormationTitre?: string;
  Statut?: string;
  ProgressPercentage?: number;
}

export const ProgressService = {
  getMyProgress: async (): Promise<IProgress[]> => {
    // TODO: implement retrieval
    return [];
  }
};
