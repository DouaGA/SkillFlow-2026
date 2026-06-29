import { type ICertificat } from '@/shared/types';

export interface ICertificatValidationProps {
  certificat: ICertificat;
  onClose: () => void;
  onValidate: (id: number) => void;
  onReject: (id: number) => void;
}
