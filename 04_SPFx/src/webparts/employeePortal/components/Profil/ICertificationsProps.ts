export interface ICertificationsProps {
  certifications: Array<{
    id: number;
    nom: string;
    organisme: string;
    dateObtention: string;
    dateExpiration: string;
    estValide: boolean;
    fichierUrl?: string;
  }>;
}
