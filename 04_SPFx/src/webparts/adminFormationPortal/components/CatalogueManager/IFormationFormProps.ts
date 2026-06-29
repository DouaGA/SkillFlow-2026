import { type IFormation } from '@/shared/types';

export interface IFormationFormProps {
  formation: IFormation | null;
  onSave: (formation: IFormation) => Promise<void>;
  onCancel: () => void;
}
