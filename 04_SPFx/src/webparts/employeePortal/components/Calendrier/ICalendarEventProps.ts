export interface ICalendarEventProps {
  session: {
    id: number;
    titre: string;
    date: string;
    heureDebut: string;
    heureFin: string;
    formateur: string;
    salle: string;
    participants: number;
    maxParticipants: number;
  };
  compact?: boolean;
}
