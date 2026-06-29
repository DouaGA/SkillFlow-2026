export interface IMonthViewProps {
  currentDate: Date;
  sessions: Array<{
    id: number;
    titre: string;
    date: string;
    heureDebut: string;
    heureFin: string;
    formateur: string;
    salle: string;
    participants: number;
    maxParticipants: number;
  }>;
}
