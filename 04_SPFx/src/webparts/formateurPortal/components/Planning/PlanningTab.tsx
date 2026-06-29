import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { SessionService, ISession } from '../../../../shared/services/SessionService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import styles from './PlanningTab.module.scss';
import SessionDetailModal from './SessionDetailModal';
import SessionRequestCard from '../SessionRequest/SessionRequestCard';
import {
  Calendar,
  Clock,
  MapPin,
  Users,
  Loader2,
  CheckCircle,
  Briefcase,
  Star,
  Monitor,
  CalendarCheck,
  MousePointer2,
  ArrowLeft,
  AlertCircle,
  List,
  ChevronLeft,
  ChevronRight
} from 'lucide-react';

import { PnPService } from '../../../../shared/services/PnPService';

export default function PlanningTab({ context }: { context: any }): JSX.Element {
  const [sessions, setSessions] = useState<ISession[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedSession, setSelectedSession] = useState<ISession | null>(null);
  const [refreshKey, setRefreshKey] = useState(0);
  const { initialized, userProfile } = useContext(SharePointContext);
  const { pushView } = usePortalFlow();
  const [viewMode, setViewMode] = useState<'calendar' | 'list'>('calendar');
  const [calMonth, setCalMonth] = useState(new Date().getMonth());
  const [calYear, setCalYear] = useState(new Date().getFullYear());

  useEffect(() => {
    let isMounted = true;
    const loadSessions = async () => {
      if (!initialized) return;

      try {
        setLoading(true);

        // 1. Récupérer le profil complet de l'employé pour avoir l'ID SkillFlow
        const spUser = context.pageContext.user;
        
        let spUserId = 0;
        try {
          const currentSpUser = await PnPService.getCurrentUser();
          spUserId = currentSpUser?.Id || 0;
        } catch (e) {
          spUserId = (spUser as any).Id || (spUser as any).id || 0;
        }

        const { EmployeService } = await import('../../../../shared/services/EmployeService');
        let userEmail = spUser.email || (spUser as any).Email || spUser.loginName;
        let displayName = spUser.displayName;

        // Identity override for developer testing
        if (userEmail && userEmail.toLowerCase().trim() === 'd.galai@yml6b.onmicrosoft.com') {
          const simulatedRole = sessionStorage.getItem('SKILLFLOW_SIMULATED_ROLE');
          if (simulatedRole === 'Formateur') {
            userEmail = 'Training_User1@yml6b.onmicrosoft.com';
            displayName = 'doua galai';
          }
        }

        const profile = await EmployeService.getEmployeByEmail(userEmail);

        const mySkillFlowId = profile?.Id || 0;
        const myName = profile?.Title || displayName;

        console.log(`[PlanningTab] Fetching sessions for: ${myName} (SF ID: ${mySkillFlowId}, SP ID: ${spUserId})`);

        // 2. Récupérer toutes les sessions (getAllSessions true pour inclure les 'Proposée')
        const allSessions = await SessionService.getAllSessions(true);

        // 3. Filtrer par identité (SF ID, SP ID, Nom ou Email)
        const finalData = allSessions.filter(s => {
          const isMySFId = mySkillFlowId > 0 && ((s.FormateurId === mySkillFlowId) || ((s as any).TrainerId === mySkillFlowId));
          const isMySPId = spUserId > 0 && ((s.FormateurId === spUserId) || ((s as any).TrainerId === spUserId));

          const isMyName =
            (s.FormateurNom && s.FormateurNom.toLowerCase().includes(myName.toLowerCase())) ||
            (s.FormateurNom && s.FormateurNom === userProfile?.Title);

          // getAllSessions(true) a déjà filtré les 'Annulée' et 'Refusée'
          return isMySFId || isMySPId || isMyName;
        });

        if (isMounted) setSessions(finalData);
      } catch (err) {
        console.error('[PlanningTab] Error loading sessions:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    void loadSessions();
    return () => { isMounted = false; };
  }, [initialized, userProfile, context, refreshKey]);

  const refreshSessions = () => setRefreshKey(prev => prev + 1);

  const getStatusClass = (statut: string) => {
    const s = statut?.toLowerCase() || '';
    if (s.includes('terminée') || s.includes('completed')) return styles.confirmed;
    if (s.includes('préparation') || s.includes('preparing')) return styles.preparing;
    if (s.includes('ligne') || s.includes('online')) return styles.online;
    if (s.includes('planifiée')) return styles.scheduled;
    if (s.includes('refusée') || s.includes('rejetée')) return styles.rejected;
    if (s.includes('annulée') || s.includes('cancelled')) return styles.cancelled;
    return styles.confirmed;
  };

  const getStatusLabel = (statut: string) => {
    const s = statut?.toLowerCase() || '';
    if (s.includes('terminée')) return 'Terminée';
    if (s.includes('préparation')) return 'Préparation';
    if (s.includes('ligne')) return 'En ligne';
    if (s.includes('planifiée')) return 'Planifiée';
    if (s.includes('refusée')) return 'Refusée';
    return statut || 'Confirmée';
  };

  if (!initialized || (loading && !sessions.length)) {
    return (
      <div className={styles.loader}>
        <Loader2 className={styles.spin} size={48} color="#F5A623" />
        <p style={{ marginTop: '12px', fontWeight: 700, color: '#1B2559' }}>Synchronisation de l'agenda...</p>
      </div>
    );
  }

  // KPI Calculations
  const dateNow = new Date();
  const sessionsThisMonth = sessions.filter(s => s.DateDebut && new Date(s.DateDebut).getMonth() === dateNow.getMonth()).length;
  const sessionsCompleted = sessions.filter(s => {
    const st = s.Statut?.toLowerCase() || '';
    return st === 'terminée' || st === 'completed';
  }).length;
  const totalParticipants = sessions.reduce((acc, s) => acc + (s.PlacesOccupees || 0), 0);

  // ─── Calendar helpers ───
  const monthNames = ['Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin', 'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre'];
  const dayNames = ['DIM', 'LUN', 'MAR', 'MER', 'JEU', 'VEN', 'SAM'];

  const getDaysInMonth = (month: number, year: number) => new Date(year, month + 1, 0).getDate();
  const getFirstDayOfMonth = (month: number, year: number) => new Date(year, month, 1).getDay();

  const prevMonth = () => {
    if (calMonth === 0) { setCalMonth(11); setCalYear(calYear - 1); }
    else { setCalMonth(calMonth - 1); }
  };
  const nextMonth = () => {
    if (calMonth === 11) { setCalMonth(0); setCalYear(calYear + 1); }
    else { setCalMonth(calMonth + 1); }
  };

  const getSessionsForDate = (day: number) => {
    return sessions.filter(s => {
      if (!s.DateDebut) return false;
      const d = new Date(s.DateDebut);
      return d.getDate() === day && d.getMonth() === calMonth && d.getFullYear() === calYear;
    });
  };

  const daysInMonth = getDaysInMonth(calMonth, calYear);
  const firstDay = getFirstDayOfMonth(calMonth, calYear);

  const calendarCells: (number | null)[] = [];
  for (let i = 0; i < firstDay; i++) calendarCells.push(null);
  for (let d = 1; d <= daysInMonth; d++) calendarCells.push(d);

  const renderCalendar = () => (
    <div style={{ background: 'white', borderRadius: '24px', padding: '24px', border: '1px solid #E0E5F2', boxShadow: '0 4px 20px rgba(0,0,0,0.02)' }}>
      <h2 style={{ fontSize: '20px', fontWeight: 800, color: '#1B2559', margin: '0 0 16px 0' }}>Planning Mensuel</h2>

      {/* Month navigation */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <button
          onClick={prevMonth}
          style={{ background: '#F4F7FE', border: '1px solid #E0E5F2', borderRadius: '8px', padding: '8px 12px', cursor: 'pointer', color: '#1B2559', fontWeight: 700 }}
        >
          <ChevronLeft size={18} />
        </button>
        <h3 style={{ margin: 0, fontSize: '20px', fontWeight: 800, color: '#1B2559' }}>
          {monthNames[calMonth]} {calYear}
        </h3>
        <button
          onClick={nextMonth}
          style={{ background: '#F4F7FE', border: '1px solid #E0E5F2', borderRadius: '8px', padding: '8px 12px', cursor: 'pointer', color: '#1B2559', fontWeight: 700 }}
        >
          <ChevronRight size={18} />
        </button>
      </div>

      {/* Day headers */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: '1px', marginBottom: '4px' }}>
        {dayNames.map(d => (
          <div key={d} style={{ textAlign: 'center', fontWeight: 800, fontSize: '12px', color: '#A3AED0', padding: '8px 0', textTransform: 'uppercase' }}>
            {d}
          </div>
        ))}
      </div>

      {/* Calendar grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: '1px', border: '1px solid #E0E5F2', borderRadius: '12px', overflow: 'hidden' }}>
        {calendarCells.map((day, idx) => {
          const daySessions = day ? getSessionsForDate(day) : [];
          const isToday = day === dateNow.getDate() && calMonth === dateNow.getMonth() && calYear === dateNow.getFullYear();

          return (
            <div
              key={idx}
              style={{
                minHeight: '90px',
                background: day ? (isToday ? '#F4F7FE' : 'white') : '#FAFBFD',
                padding: '8px',
                borderRight: '1px solid #F0F2F7',
                borderBottom: '1px solid #F0F2F7',
                position: 'relative'
              }}
            >
              {day && (
                <>
                  <span style={{
                    fontWeight: isToday ? 800 : 600,
                    fontSize: '14px',
                    color: isToday ? '#4318FF' : '#1B2559',
                    display: 'inline-block',
                    marginBottom: '4px'
                  }}>
                    {day}
                  </span>
                  {daySessions.map(s => (
                    <div
                      key={s.Id}
                      onClick={() => setSelectedSession(s)}
                      style={{
                        background: s.Statut?.toLowerCase().includes('terminée') ? '#05CD99' : '#4318FF',
                        color: 'white',
                        borderRadius: '6px',
                        padding: '3px 6px',
                        fontSize: '11px',
                        fontWeight: 700,
                        marginBottom: '3px',
                        cursor: 'pointer',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: 'nowrap'
                      }}
                    >
                      {s.HeureDebut || '09:00'} - {(s.FormationTitre || s.Title || '').substring(0, 12)}...
                    </div>
                  ))}
                </>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );

  return (
    <div className={styles.planningWrapper}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '24px' }}>
        <button
          onClick={pushView.bind(null, 'accueil')}
          style={{
            display: 'flex', alignItems: 'center', gap: '8px', padding: '8px 16px',
            background: 'white', border: '1px solid #E0E5F2', borderRadius: '8px',
            color: '#1B2559', fontWeight: 600, cursor: 'pointer', boxShadow: '0 2px 4px rgba(0,0,0,0.02)'
          }}
        >
          <ArrowLeft size={16} /> Retour
        </button>
      </div>

      {/* Premium Dashboard Header */}
      <div className={styles.headerDashboard} style={{ marginBottom: '32px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <div>
            <h2 style={{ fontSize: '28px', fontWeight: 800, color: '#1B2559', margin: 0 }}>
              Bonjour, {sessions.length > 0 && sessions[0].FormateurNom ? sessions[0].FormateurNom.split(' ')[0] : (userProfile?.Title?.split(' ')[0] || 'Expert')}
            </h2>
            <p style={{ color: '#A3AED0', fontSize: '15px', fontWeight: 500 }}>Voici votre vue globale de pilotage pédagogique.</p>
          </div>

          {/* Toggle Calendrier / Liste */}
          <div style={{ display: 'flex', background: '#F4F7FE', borderRadius: '12px', padding: '4px', gap: '4px' }}>
            <button
              onClick={() => setViewMode('calendar')}
              style={{
                display: 'flex', alignItems: 'center', gap: '8px', padding: '10px 16px',
                background: viewMode === 'calendar' ? 'white' : 'transparent',
                border: viewMode === 'calendar' ? '1px solid #E0E5F2' : 'none',
                borderRadius: '10px', fontWeight: 700, fontSize: '14px',
                color: viewMode === 'calendar' ? '#4318FF' : '#A3AED0',
                cursor: 'pointer', boxShadow: viewMode === 'calendar' ? '0 2px 8px rgba(0,0,0,0.05)' : 'none',
                transition: 'all 0.2s ease'
              }}
            >
              <Calendar size={16} /> Calendrier
            </button>
            <button
              onClick={() => setViewMode('list')}
              style={{
                display: 'flex', alignItems: 'center', gap: '8px', padding: '10px 16px',
                background: viewMode === 'list' ? 'white' : 'transparent',
                border: viewMode === 'list' ? '1px solid #E0E5F2' : 'none',
                borderRadius: '10px', fontWeight: 700, fontSize: '14px',
                color: viewMode === 'list' ? '#4318FF' : '#A3AED0',
                cursor: 'pointer', boxShadow: viewMode === 'list' ? '0 2px 8px rgba(0,0,0,0.05)' : 'none',
                transition: 'all 0.2s ease'
              }}
            >
              <List size={16} /> Liste
            </button>
          </div>
        </div>
      </div>

      <div className={styles.kpiGrid}>
        <div className={styles.kpiCard}>
          <div className={`${styles.kpiIcon} ${styles.gold}`}><CalendarCheck size={22} /></div>
          <div className={styles.kpiData}>
            <div className={styles.kpiValue}>{sessionsThisMonth}</div>
            <div className={styles.kpiLabel}>Sessions du mois</div>
          </div>
        </div>
        <div className={styles.kpiCard}>
          <div className={`${styles.kpiIcon} ${styles.green}`}><CheckCircle size={22} /></div>
          <div className={styles.kpiData}>
            <div className={styles.kpiValue}>{sessionsCompleted}</div>
            <div className={styles.kpiLabel}>Sessions terminées</div>
          </div>
        </div>
        <div className={styles.kpiCard}>
          <div className={`${styles.kpiIcon} ${styles.yellow}`}><Users size={22} /></div>
          <div className={styles.kpiData}>
            <div className={styles.kpiValue}>{totalParticipants}</div>
            <div className={styles.kpiLabel}>Apprenants suivis</div>
          </div>
        </div>
        <div className={styles.kpiCard}>
          <div className={`${styles.kpiIcon} ${styles.navy}`}><Star size={22} /></div>
          <div className={styles.kpiData}>
            <div className={styles.kpiValue}>
              {sessions.length > 0
                ? `${(sessions.reduce((acc, s) => acc + (s.PlacesOccupees || 0), 0) > 0 ? 4.9 : 0).toFixed(1)}/5`
                : '—'
              }
            </div>
            <div className={styles.kpiLabel}>Score d'expertise</div>
          </div>
        </div>
      </div>

      {/* Calendar or List view */}
      {viewMode === 'calendar' ? (
        <div style={{ marginBottom: '32px' }}>
          <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: '12px' }}>
            <span style={{ fontSize: '13px', fontWeight: 600, color: '#707EAE' }}>{sessions.length} sessions au total</span>
          </div>
          {renderCalendar()}
        </div>
      ) : (
        <div className={styles.listSection}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
            <h2 style={{ fontSize: '20px', fontWeight: 800, color: '#1B2559', margin: 0 }}>Calendrier des Sessions</h2>
            <span style={{ fontSize: '13px', fontWeight: 600, color: '#707EAE' }}>{sessions.length} sessions au total</span>
          </div>

          <div className={styles.sessionList}>
            {sessions.filter(s => s.Statut === 'Proposée').length > 0 && (
              <div style={{ marginBottom: '24px' }}>
                <h3 style={{ fontSize: '16px', fontWeight: 800, color: '#EE5D50', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <AlertCircle size={18} /> Demandes en attente
                </h3>
                {sessions.filter(s => s.Statut === 'Proposée').map(session => (
                  <SessionRequestCard
                    key={session.Id}
                    session={session}
                    formateurId={userProfile?.Id || 0}
                    onAccepted={refreshSessions}
                    onRejected={refreshSessions}
                  />
                ))}
              </div>
            )}

            {sessions.filter(s => s.Statut !== 'Proposée').length === 0 ? (
              <div style={{ textAlign: 'center', padding: '100px 40px', color: '#A3AED0', background: 'white', borderRadius: '32px', border: '1px dashed #E2E8F0' }}>
                <div style={{ width: '80px', height: '80px', background: '#F4F7FE', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 20px' }}>
                  <Calendar size={40} style={{ opacity: 0.3 }} />
                </div>
                <h3 style={{ color: '#1B2559', fontWeight: 800, marginBottom: '8px' }}>Aucun agenda actif</h3>
                <p style={{ maxWidth: '300px', margin: '0 auto', fontSize: '14px' }}>Vous n'avez pas encore de sessions assignées. Consultez le catalogue pour en prendre une en charge.</p>
                <button
                  className={styles.primaryBtn}
                  style={{ marginTop: '24px' }}
                  onClick={() => pushView('catalogue')}
                >
                  Explorer le catalogue
                </button>
              </div>
            ) : (
              sessions.filter(s => s.Statut !== 'Proposée').map(session => (
                <div key={session.Id} className={styles.horizontalCard} onClick={() => setSelectedSession(session)} style={{ cursor: 'pointer' }}>
                  <div className={styles.cardIcon}>
                    {session.Statut === 'En ligne' ? <Monitor size={28} /> : <Briefcase size={28} />}
                  </div>

                  <div className={styles.cardMainInfo}>
                    <div className={styles.titleRow}>
                      <h3 className={styles.sessionTitle}>{session.FormationTitre || session.Title}</h3>
                      <span className={`${styles.statusBadge} ${getStatusClass(session.Statut)}`}>
                        {getStatusLabel(session.Statut)}
                      </span>
                    </div>
                    <div className={styles.metaRow}>
                      <div className={styles.metaItem}>
                        <Calendar size={15} />
                        <span>{session.DateDebut ? new Date(session.DateDebut).toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' }) : 'Date à définir'}</span>
                      </div>
                      <div className={styles.metaItem}>
                        <Clock size={15} />
                        <span>{session.HeureDebut} – {session.HeureFin}</span>
                      </div>
                      <div className={styles.metaItem}>
                        <MapPin size={15} />
                        <span>{session.Salle || (session.Statut === 'En ligne' ? 'Virtuelle (Teams)' : 'Salle A-01')}</span>
                      </div>
                      <div className={styles.metaItem}>
                        <Users size={15} />
                        <span style={{ fontWeight: 800, color: '#1B2559' }}>{session.PlacesOccupees || 0} / {session.PlacesMax || 15}</span>
                      </div>
                    </div>
                  </div>

                  <div className={styles.cardActions}>
                    <button
                      className={styles.manageBtn}
                    >
                      <MousePointer2 size={16} />
                      {session.Statut === 'Terminée' ? 'Archives' : 'Détails'}
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {selectedSession && (
        <SessionDetailModal
          session={selectedSession}
          onClose={() => setSelectedSession(null)}
          context={context}
        />
      )}
    </div>
  );
}
