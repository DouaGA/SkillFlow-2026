import * as React from 'react';
import CalendarEvent from './CalendarEvent';
import styles from './Calendrier.module.scss';
import { type ISession } from '../../../../shared/services/SessionService';

interface IMonthViewProps {
  currentDate: Date;
  sessions: ISession[];
}

export default function MonthView({ currentDate, sessions }: IMonthViewProps): JSX.Element {
  const weekDays = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche'];
  
  const getDaysInMonth = (date: Date): Date[] => {
    const year = date.getFullYear();
    const month = date.getMonth();
    
    // Premier jour du mois
    const firstDay = new Date(year, month, 1);
    // Dernier jour du mois
    const lastDay = new Date(year, month + 1, 0);
    
    const days: Date[] = [];
    
    // Calculer le décalage (Lundi = 1, Dimanche = 0 en JS, On veut Lundi = 0)
    let firstDayOfWeek = firstDay.getDay();
    if (firstDayOfWeek === 0) firstDayOfWeek = 7; // Dimanche devient 7
    const prefixDays = firstDayOfWeek - 1; // Nombre de jours du mois précédent à afficher
    
    // Jours du mois précédent
    const prevMonthLastDay = new Date(year, month, 0).getDate();
    for (let i = prefixDays - 1; i >= 0; i--) {
      days.push(new Date(year, month - 1, prevMonthLastDay - i));
    }
    
    // Jours du mois courant
    for (let i = 1; i <= lastDay.getDate(); i++) {
      days.push(new Date(year, month, i));
    }
    
    // Jours du mois suivant pour compléter à 42 cases (6 semaines)
    const remainingDays = 42 - days.length;
    for (let i = 1; i <= remainingDays; i++) {
      days.push(new Date(year, month + 1, i));
    }
    
    return days;
  };

  const getSessionsForDay = (date: Date): ISession[] => {
    const dateStr = date.toISOString().split('T')[0];
    return sessions.filter(s => {
       if (!s.DateDebut) return false;
       return s.DateDebut.startsWith(dateStr);
    });
  };

  const isSameDay = (d1: Date, d2: Date): boolean => {
    return d1.getDate() === d2.getDate() &&
           d1.getMonth() === d2.getMonth() &&
           d1.getFullYear() === d2.getFullYear();
  };

  const days = getDaysInMonth(currentDate);
  const today = new Date();

  return (
    <div className={styles.calendarGrid}>
      {/* Week Days Headers */}
      <div className={styles.weekDaysRow}>
        {weekDays.map(day => (
          <div key={day} className={styles.weekDayHeader}>{day}</div>
        ))}
      </div>

      {/* Days Grid */}
      <div className={styles.daysGrid}>
        {days.map((day, index) => {
          const daySessions = getSessionsForDay(day);
          const isCurrentMonth = day.getMonth() === currentDate.getMonth();
          const isToday = isSameDay(day, today);
          
          return (
            <div 
              key={index} 
              className={`${styles.dayCell} ${!isCurrentMonth ? styles.otherMonth : ''} ${isToday ? styles.isToday : ''}`}
            >
              <div className={styles.dayHeader}>
                <div className={styles.dayNum}>{day.getDate()}</div>
              </div>
              <div className={styles.eventsList}>
                {daySessions.map((session, idx) => (
                  <CalendarEvent key={session.Id || idx} session={session} compact={true} />
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
