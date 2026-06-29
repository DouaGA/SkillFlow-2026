import * as React from 'react';
import { IUpcomingEventsProps } from './IUpcomingEventsProps';
import styles from './UpcomingEvents.module.scss';

export default function UpcomingEvents({ events }: IUpcomingEventsProps): JSX.Element {
  return (
    <div className={styles.card}>
      <h3 className={styles.title}>Vos prochaines sessions</h3>
      {events.length === 0 ? (
        <p className={styles.empty}>Aucune session à venir</p>
      ) : (
        <div>
          {events.map(event => (
            <div key={event.id} className={styles.eventItem}>
              <div>
                <div className={styles.eventTitle}>{event.titre}</div>
                <div className={styles.eventMeta}>
                  {event.date} à {event.heure} • Salle {event.salle}
                </div>
              </div>
              <button className={styles.viewButton}>Voir</button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
