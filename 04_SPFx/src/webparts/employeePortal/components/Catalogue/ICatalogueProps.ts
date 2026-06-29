// Au lieu de :
// import { IFormation } from './data/types';

// Écris simplement :
export interface ICatalogueProps {
  onDemanderClick: (formationId: number) => void;
  userEmail?: string;
}
