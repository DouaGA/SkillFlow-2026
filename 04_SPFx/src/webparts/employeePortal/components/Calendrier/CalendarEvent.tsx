import * as React from 'react';
import { 
  Clock, 
  MapPin
} from 'lucide-react';
import styles from './Calendrier.module.scss';
import { type ISession } from '../../../../shared/services/SessionService';

interface ICalendarEventProps {
  session: ISession;
  compact?: boolean;
}

export default function CalendarEvent({ session, compact = false }: ICalendarEventProps): JSX.Element {
  // Déterminer la catégorie pour le style
  const categoryClass = styles.eventTech; // Par défaut tech pour le style

  if (compact) {
    return (
      <div 
        className={`${styles.event} ${categoryClass}`} 
        title={`${session.FormationTitre || session.Title} - ${session.HeureDebut}h à ${session.HeureFin}h`}
      >
        <div className={styles.eventTitle}>{session.FormationTitre || session.Title}</div>
        <div className={styles.eventTime}>
          <Clock size={10} /> {session.HeureDebut}h
        </div>
      </div>
    );
  }

  return (
    <div className={`${styles.event} ${categoryClass}`}>
      <div className={styles.eventTitle}>{session.FormationTitre || session.Title}</div>
      <div className={styles.eventDetails}>
        <div className={styles.eventTime}>
          <Clock size={12} /> {session.HeureDebut} - {session.HeureFin}
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '4px', marginTop: '2px', opacity: 0.8 }}>
          <MapPin size={12} /> {session.Salle || 'Distanciel'}
        </div>
      </div>
    </div>
  );
}
