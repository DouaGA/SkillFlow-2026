export interface IFormationHistoryProps {
  historique: Array<{
    id: number;
    formationTitre: string;
    date: string;
    duree: string;
    formateur: string;
    note: number;
    certificatObtenu: boolean;
  }>;
}
