import { type IFormation } from '@/shared/types';

export interface IFormationListProps {
  formations: IFormation[];
  onEdit: (formation: IFormation) => void;
  onDelete: (id: number) => void;
  onApprove?: (id: number) => void;
}
