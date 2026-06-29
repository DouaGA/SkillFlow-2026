import { IDemande } from '../../../../shared/services/DemandeService';

export interface IValidationCardProps {
  validation: IDemande;
  onValider: (id: number) => void;
  onRefuser: (id: number) => void;
}
