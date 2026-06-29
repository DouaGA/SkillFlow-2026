import { type ICertificat } from '@/shared/types';

export interface ICertificatListProps {
  certificats: ICertificat[];
  onValidate: (id: number) => void;
  onReject: (id: number) => void;
  onView: (certificat: ICertificat) => void;
}
