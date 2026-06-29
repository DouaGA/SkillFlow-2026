/**
 * IFormateurFormProps - Props pour le formulaire formateur
 * Utilise IEmploye depuis @/shared/types (source de vérité unique)
 */
import { type IEmploye } from '@/shared/types';

export interface IFormateurFormProps {
  formateur: IEmploye | null;
  onSave: (formateur: IEmploye) => Promise<void>;
  onCancel: () => void;
}
