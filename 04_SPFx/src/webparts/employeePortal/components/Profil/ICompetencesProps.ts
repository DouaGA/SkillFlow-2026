export interface ICompetencesProps {
  competences: Array<{
    id: number;
    nom: string;
    niveau: number;
    categorie: string;
  }>;
}
