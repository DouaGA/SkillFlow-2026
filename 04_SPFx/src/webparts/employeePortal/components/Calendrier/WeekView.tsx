import * as React from 'react';
import CalendarEvent from './CalendarEvent';
import { type ISession } from '../../../../shared/services/SessionService';

interface IWeekViewProps {
  currentDate: Date;
  sessions: ISession[];
}

const containerStyle: React.CSSProperties = {
  backgroundColor: 'white',
  borderRadius: '8px',
  boxShadow: '0 2px 8px rgba(0,0,0,0.05)',
  overflow: 'hidden'
};

const headerStyle: React.CSSProperties = {
  display: 'grid',
  gridTemplateColumns: '80px repeat(7, 1fr)',
  backgroundColor: '#f8f9fa',
  borderBottom: '1px solid #e0e0e0'
};

const timeColumnHeaderStyle: React.CSSProperties = {
  padding: '15px',
  fontWeight: 500,
  color: '#666',
  borderRight: '1px solid #e0e0e0'
};

const dayHeaderStyle: React.CSSProperties = {
  padding: '15px',
  textAlign: 'center',
  fontWeight: 500,
  color: '#666',
  borderRight: '1px solid #e0e0e0'
};

const gridStyle: React.CSSProperties = {
  display: 'grid',
  gridTemplateColumns: '80px repeat(7, 1fr)'
};

const timeSlotStyle: React.CSSProperties = {
  padding: '10px',
  borderRight: '1px solid #e0e0e0',
  borderBottom: '1px solid #e0e0e0',
  fontSize: '12px',
  color: '#999'
};

const cellStyle: React.CSSProperties = {
  minHeight: '60px',
  borderRight: '1px solid #e0e0e0',
  borderBottom: '1px solid #e0e0e0',
  padding: '5px'
};

export default function WeekView({ currentDate, sessions }: IWeekViewProps): JSX.Element {
  const weekDays = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche'];
  const hours = Array.from({ length: 9 }, (_, i) => i + 9); // 9h à 17h

  // ✅ FONCTION CORRIGÉE
  const getWeekDates = (date: Date): Date[] => {
    const day = date.getDay(); // 0 = Dimanche
    const diff = day === 0 ? 6 : day - 1; // Ajuster pour commencer le lundi
    const monday = new Date(date);
    monday.setDate(date.getDate() - diff);
    
    const week: Date[] = [];
    for (let i = 0; i < 7; i++) {
      const d = new Date(monday);
      d.setDate(monday.getDate() + i);
      week.push(d);
    }
    return week;
  };

  // ✅ FONCTION CORRIGÉE
  const getSessionsForDayAndHour = (date: Date, hour: number): typeof sessions => {
    const dateStr = date.toISOString().split('T')[0];
    const hourStr = `${hour.toString().padStart(2, '0')}:00`;
    
    return sessions.filter(s => 
      s.DateDebut && s.DateDebut.startsWith(dateStr) && 
      s.HeureDebut && s.HeureDebut <= hourStr && 
      s.HeureFin && s.HeureFin > hourStr
    );
  };

  const weekDates = getWeekDates(currentDate);

  return (
    <div style={containerStyle}>
      {/* En-tête avec jours */}
      <div style={headerStyle}>
        <div style={timeColumnHeaderStyle}></div>
        {weekDates.map((date, index) => (
          <div key={index} style={dayHeaderStyle}>
            <div>{weekDays[index]}</div>
            <div style={{ fontSize: '12px', color: '#999' }}>
              {date.getDate()}/{date.getMonth() + 1}
            </div>
          </div>
        ))}
      </div>

      {/* Grille horaire */}
      {hours.map(hour => (
        <div key={hour} style={gridStyle}>
          <div style={timeSlotStyle}>{hour}:00</div>
          {weekDates.map((date, dayIndex) => (
            <div key={dayIndex} style={cellStyle}>
              {getSessionsForDayAndHour(date, hour).map(session => (
                <CalendarEvent key={session.Id} session={session} compact />
              ))}
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}
