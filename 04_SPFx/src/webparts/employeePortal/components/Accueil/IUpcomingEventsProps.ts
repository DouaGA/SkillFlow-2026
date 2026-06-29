export interface IUpcomingEventsProps {
  events: Array<{
    id: number;
    titre: string;
    date: string;
    heure: string;
    salle: string;
  }>;
}
