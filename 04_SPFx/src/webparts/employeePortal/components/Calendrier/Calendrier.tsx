import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { SessionService } from '../../../../shared/services/SessionService';
import { FormationService } from '../../../../shared/services/FormationService';
import MonthView from './MonthView';
import WeekView from './WeekView';
import { 
  ChevronLeft, 
  ChevronRight, 
  Calendar as CalendarIcon, 
  Grid, 
  List,
  Sparkles
} from 'lucide-react';
import styles from './Calendrier.module.scss';
import { type ISession } from '../../../../shared/services/SessionService';
import { type IFormation } from '../../../../shared/services/FormationService';

export default function Calendrier(): JSX.Element {
  const { initialized } = useContext(SharePointContext);
  const [view, setView] = useState<'month' | 'week'>('month');
  const [currentDate, setCurrentDate] = useState<Date>(new Date());
  const [sessions, setSessions] = useState<ISession[]>([]);
  const [formations, setFormations] = useState<IFormation[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadCalendarData = async (): Promise<void> => {
      if (!initialized) return;
      setLoading(true);
      try {
        const [allSessions, allFormations] = await Promise.all([
          SessionService.getAllSessions(),
          FormationService.getAll()
        ]);
        setSessions(allSessions || []);
        setFormations(allFormations || []);
      } catch (err) {
        console.error('❌ Erreur chargement calendrier:', err);
      } finally {
        setLoading(false);
      }
    };
    void loadCalendarData();
  }, [initialized]);

  const handlePrevMonth = (): void => {
    const newDate = new Date(currentDate);
    newDate.setMonth(currentDate.getMonth() - 1);
    setCurrentDate(newDate);
  };

  const handleNextMonth = (): void => {
    const newDate = new Date(currentDate);
    newDate.setMonth(currentDate.getMonth() + 1);
    setCurrentDate(newDate);
  };

  const handleToday = (): void => {
    setCurrentDate(new Date());
  };

  const formatMonthYear = (date: Date): string => {
    return date.toLocaleDateString('fr-FR', { month: 'long', year: 'numeric' });
  };

  // Enrichir les sessions avec les titres de formation
  const enrichedSessions = sessions.map(session => {
    const formation = formations.find(f => f.Id === session.FormationId);
    return {
      ...session,
      FormationTitre: formation?.Title || session.Title
    };
  });

  return (
    <div className={styles.calendrier} style={{ animation: 'fadeIn 0.5s ease-out' }}>
      {/* Header Grid */}
      <div className={styles.headerGrid}>
        <div className={styles.titleSection}>
          <h1><CalendarIcon size={24} style={{ display: 'inline', marginBottom: '-4px', marginRight: '8px' }} /> Calendrier des Sessions</h1>
          <p>Planifiez vos sessions de formation et suivez votre parcours SkillFlow 2026.</p>
        </div>
        <div className={styles.viewControls}>
          <button 
            className={`${styles.viewBtn} ${view === 'month' ? styles.active : ''}`}
            onClick={() => setView('month')}
          >
            <Grid size={16} /> Mois
          </button>
          <button 
            className={`${styles.viewBtn} ${view === 'week' ? styles.active : ''}`}
            onClick={() => setView('week')}
          >
            <List size={16} /> Semaine
          </button>
        </div>
      </div>

      {/* Navigation Bar */}
      <div className={styles.navigationBar}>
        <div className={styles.navGroup}>
          <button className={styles.navIconBtn} onClick={handlePrevMonth}><ChevronLeft size={20} /></button>
          <div className={styles.currentPeriod}>{formatMonthYear(currentDate)}</div>
          <button className={styles.navIconBtn} onClick={handleNextMonth}><ChevronRight size={20} /></button>
        </div>
        
        <div className={styles.navGroup}>
          <button className={styles.todayBtn} onClick={handleToday}>Aujourd'hui</button>
          <div className={styles.badgeInsight}><Sparkles size={14} /> {sessions.length} sessions prévues</div>
        </div>
      </div>

      {/* Content View */}
      {loading ? (
        <div className={styles.loadingOverlay}>
          <div className={styles.spinner}></div>
          <p>Récupération des sessions en cours...</p>
        </div>
      ) : (
        <div className={styles.calendarContainer}>
          {view === 'month' ? (
            <MonthView currentDate={currentDate} sessions={enrichedSessions} />
          ) : (
            <WeekView currentDate={currentDate} sessions={enrichedSessions} />
          )}
        </div>
      )}
    </div>
  );
}
