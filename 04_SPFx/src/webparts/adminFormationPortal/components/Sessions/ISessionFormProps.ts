import { type ISession, type IFormation } from '@/shared/types';

export interface ISessionFormProps {
  session: ISession | null;
  formations: IFormation[];
  formateurs: any[];
  onSave: (session: ISession) => Promise<void>;
  onCancel: () => void;
}
