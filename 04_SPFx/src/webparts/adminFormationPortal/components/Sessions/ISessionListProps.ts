import { type ISession } from '@/shared/types';

export interface ISessionListProps {
  sessions: ISession[];
  onEdit: (session: ISession) => void;
  onDelete: (id: number) => void;
}
