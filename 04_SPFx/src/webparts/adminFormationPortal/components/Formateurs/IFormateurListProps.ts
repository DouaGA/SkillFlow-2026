import { type IEmploye } from '@/shared/types';

export interface IFormateurListProps {
  formateurs: IEmploye[];
  onEdit: (formateur: IEmploye) => void;
  onDelete: (id: number) => void;
}
