import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { Calendar, Users, Loader2, ChevronDown, ArrowLeft } from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import { SessionService, ISession } from '../../../../shared/services/SessionService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import ParticipantsList from './ParticipantsList';
import styles from './PresenceTab.module.scss';

import { PnPService } from '../../../../shared/services/PnPService';

export default function PresenceTab({ context }: { context: any }): JSX.Element {
  const [sessions, setSessions] = useState<ISession[]>([]);
  const [selectedSession, setSelectedSession] = useState<ISession | null>(null);
  const [loading, setLoading] = useState(true);
  const { initialized } = useContext(SharePointContext);
  const { popView } = usePortalFlow();

  useEffect(() => {
    let isMounted = true;
    const loadSessions = async () => {
      if (!initialized) return;
      try {
        setLoading(true);
        
        // 1. Get complete employee profile with SkillFlow ID
        const spUser = context.pageContext.user;
        
        let spUserId = 0;
        try {
          const currentSpUser = await PnPService.getCurrentUser();
          spUserId = currentSpUser?.Id || 0;
        } catch (e) {
          spUserId = (spUser as any).Id || (spUser as any).id || 0;
        }
        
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
        
        console.log(`[PresenceTab] Fetching sessions for: ${myName} (SF ID: ${mySkillFlowId}, SP ID: ${spUserId})`);
        
        // 2. Fetch ALL sessions (getAllSessions(true) includes 'Proposée' status)
        const allSessions = await SessionService.getAllSessions(true);
        
        // 3. Filter by formateur identity (same logic as PlanningTab)
        const activeSessions = allSessions.filter(s => {
          const isMySFId = mySkillFlowId > 0 && ((s.FormateurId === mySkillFlowId) || ((s as any).TrainerId === mySkillFlowId));
          const isMySPId = spUserId > 0 && ((s.FormateurId === spUserId) || ((s as any).TrainerId === spUserId));
          
          const isMyName =
            (s.FormateurNom && s.FormateurNom.toLowerCase().includes(myName.toLowerCase())) ||
            (s.FormateurNom && s.FormateurNom === profile?.Title);
          
          // getAllSessions(true) has already filtered out 'Annulée' and 'Refusée'
          return isMySFId || isMySPId || isMyName;
        });
        
        if (isMounted) {
          setSessions(activeSessions);
          if (activeSessions.length > 0) setSelectedSession(activeSessions[0]);
        }
      } catch (err) {
        console.error('❌ Error loading sessions for presence:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    void loadSessions();
    return () => { isMounted = false; };
  }, [initialized, context]);

  if (!initialized || loading) {
    return (
      <div className={styles.loader}>
        <Loader2 className={styles.spin} size={40} />
        <p>Synchronisation des sessions...</p>
      </div>
    );
  }

  return (
    <div className={styles.presenceWrapper}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '24px' }}>
         <button 
           onClick={popView}
           style={{ 
             display: 'flex', alignItems: 'center', gap: '8px', padding: '8px 16px', 
             background: 'white', border: '1px solid #E0E5F2', borderRadius: '8px', 
             color: '#1B2559', fontWeight: 600, cursor: 'pointer', boxShadow: '0 2px 4px rgba(0,0,0,0.02)' 
           }}
         >
           <ArrowLeft size={16} /> Retour
         </button>
      </div>
      <div className={styles.headerCard}>
        <div className={styles.sessionInfo}>
          <div className={styles.iconBox}>
            <Calendar size={28} />
          </div>
          <div className={styles.texts}>
            <label>SESSION ACTIVE</label>
            <div style={{ position: 'relative', display: 'flex', alignItems: 'center' }}>
              <select
                className={styles.sessionSelect}
                value={selectedSession?.Id || ''}
                onChange={(e) => setSelectedSession(sessions.find(s => s.Id === Number(e.target.value)) || null)}
              >
                {sessions.length === 0 && <option value="">Aucune session</option>}
                {sessions.map(s => (
                  <option key={s.Id} value={s.Id}>{s.FormationTitre || s.Title}</option>
                ))}
              </select>
              <ChevronDown size={18} style={{ color: '#4318FF', marginLeft: '8px' }} />
            </div>
          </div>
        </div>

        {selectedSession && (
          <div className={styles.statsBadge}>
            <Users size={18} />
            <span>{selectedSession.PlacesOccupees || 0} Participants inscrits</span>
          </div>
        )}
      </div>

      {sessions.length === 0 ? (
        <div className={styles.emptyState}>
          <p>Vous n'avez aucune session assignée pour le moment.</p>
        </div>
      ) : selectedSession ? (
        <ParticipantsList session={selectedSession} />
      ) : (
        <div className={styles.emptyState}>
          <p>Veuillez sélectionner une session dans la liste ci-dessus.</p>
        </div>
      )}
    </div>
  );
}

