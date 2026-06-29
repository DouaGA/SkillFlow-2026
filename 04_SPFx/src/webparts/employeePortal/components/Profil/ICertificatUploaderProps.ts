export interface ICertificatUploaderProps {
  onClose: () => void;
  onUploadSuccess: (file: File) => void;
  mode?: 'cert' | 'cv';
  employeListId: number;
}
