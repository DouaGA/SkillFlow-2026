export interface IFormationCardProps {
  formation: {
    id: number;
    titre: string;
    description: string;
    duree: string;
    prix: number;
    niveau: string;
    domaine: string;
    formateur: string;
    placesDisponibles: number;
    note: number;
  };
  onClick: () => void;
}
