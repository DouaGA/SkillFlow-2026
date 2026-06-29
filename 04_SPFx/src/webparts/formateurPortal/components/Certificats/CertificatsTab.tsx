import * as React from 'react';
import { useState, useEffect } from 'react';
import { CheckCircle, XCircle, Loader2, Send, Award, User } from 'lucide-react';
import { FormatorService } from '../../../../shared/services/FormatorService';
import { SessionService, ISession } from '../../../../shared/services/SessionService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import styles from './CertificatsTab.module.scss';

import { PnPService } from '../../../../shared/services/PnPService';

export default function CertificatsTab({ context }: { context: any }): JSX.Element {
  const [sessions, setSessions] = useState<ISession[]>([]);
  const [selectedSession, setSelectedSession] = useState<ISession | null>(null);
  const [participants, setParticipants] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [formateurId, setFormateurId] = useState<number>(0);

  useEffect(() => {
    let isMounted = true;
    const loadInitialData = async () => {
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

        const formateur = await EmployeService.getEmployeByEmail(userEmail);
        const mySkillFlowId = formateur?.Id || 0;
        const myName = formateur?.Title || displayName;
        
        console.log(`[CertificatsTab] Fetching sessions for: ${myName} (SF ID: ${mySkillFlowId}, SP ID: ${spUserId})`);
        
        if (!mySkillFlowId) {
          console.warn('⚠️ Formateur non identifié dans la liste Employés.');
          if (isMounted) {
            setSessions([]);
            setLoading(false);
          }
          return;
        }
        
        if (isMounted) setFormateurId(mySkillFlowId);
        
        // 2. Fetch ALL sessions (getAllSessions(true) includes 'Proposée' status)
        const allSessions = await SessionService.getAllSessions(true);
        
        // 3. Filter by formateur identity (same logic as PlanningTab)
        const activeSessions = allSessions.filter(s => {
          const isMySFId = mySkillFlowId > 0 && ((s.FormateurId === mySkillFlowId) || ((s as any).TrainerId === mySkillFlowId));
          const isMySPId = spUserId > 0 && ((s.FormateurId === spUserId) || ((s as any).TrainerId === spUserId));
          
          const isMyName =
            (s.FormateurNom && s.FormateurNom.toLowerCase().includes(myName.toLowerCase())) ||
            (s.FormateurNom && s.FormateurNom === formateur?.Title);
          
          return isMySFId || isMySPId || isMyName;
        });
        
        if (isMounted) {
          setSessions(activeSessions);
          if (activeSessions.length > 0) {
            setSelectedSession(activeSessions[0]);
            await loadParticipants(activeSessions[0].Id as number, activeSessions[0].FormationTitre || activeSessions[0].Title);
          }
        }
      } catch (err) {
        console.error('Error loading certificates data:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    void loadInitialData();
    return () => { isMounted = false; };
  }, [context]);

  async function loadParticipants(sessionId: number, sessionTitle?: string) {
    try {
      console.log(`🔍 [DEBUG] Loading participants for session ${sessionId}, Title: ${sessionTitle}...`);
      const parts = await FormatorService.getSessionParticipants(sessionId, sessionTitle);
      console.log(`👥 [DEBUG] Found ${parts.length} participants:`, parts);
      const enrichedParts = parts.map(p => {
        let status = 'Non éligible';
        if (p.certificateEarned) {
          status = 'Déjà envoyé';
        } else if ((p.score || 0) >= 14) {
          status = 'Prêt à l\'envoi';
        }

        return {
          ...p,
          isEligible: (p.score || 0) >= 14,
          certStatus: status,
          initials: (p.employeeName || '??').split(' ').map((n: string) => n[0]).join('').toUpperCase().slice(0, 2)
        };
      });
      setParticipants(enrichedParts);
    } catch (err) {
      console.error('Error loading participants:', err);
    }
  }

  const handleSessionChange = async (sessionId: number) => {
    const session = sessions.find(s => s.Id === sessionId);
    if (session) {
      setSelectedSession(session);
      await loadParticipants(sessionId, session.FormationTitre || session.Title);
    }
  };

  const handleSendSingle = async (participant: any) => {
    alert(`Clic détecté pour ${participant.employeeName}`);
    console.log('🚀 [DEBUG] handleSendSingle clicked for:', participant);
    if (!selectedSession || !selectedSession.Id) {
      console.warn('⚠️ No session selected or ID missing');
      return;
    }
    try {
      // On appelle spécifiquement le renvoi pour ce participant
      await FormatorService.resendCertificate(
        selectedSession.Id, 
        participant, 
        selectedSession.FormationTitre || selectedSession.Title
      );
      alert(`✅ Certificat renvoyé à ${participant.employeeName}`);
      await loadParticipants(selectedSession.Id, selectedSession.FormationTitre || selectedSession.Title);
    } catch (err) {
      console.error('Error sending certificate:', err);
    }
  };

  const handleSendAll = async () => {
    if (!selectedSession || !selectedSession.Id) return;
    setSubmitting(true);
    try {
      await FormatorService.generateCertificatesForSession(selectedSession.Id, formateurId);
      alert('✅ Tous les certificats éligibles ont été générés et envoyés !');
      await loadParticipants(selectedSession.Id, selectedSession.FormationTitre || selectedSession.Title);
    } catch (err) {
      console.error('Erreur génération certificats:', err);
      alert('Une erreur est survenue lors de la génération.');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className={styles.loader}>
        <Loader2 className={styles.spin} size={40} />
        <p>Préparation de l'espace certification...</p>
      </div>
    );
  }

  return (
    <div className={styles.wrapper}>
      <div className={styles.tableCard}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <h3>Émission des Certificats</h3>
            <p style={{ fontSize: '14px', color: '#A3AED0', fontWeight: 600, marginTop: '4px' }}>
              {selectedSession?.FormationTitre || selectedSession?.Title || `Session #${selectedSession?.Id}`}
            </p>
          </div>

          <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
            <span style={{ fontSize: '13px', color: '#707EAE', fontWeight: 700 }}>SESSION :</span>
            <select
              style={{ padding: '10px 16px', borderRadius: '12px', border: '1px solid #E9EDF7', fontWeight: 700, color: '#1B2559', outline: 'none' }}
              value={selectedSession?.Id}
              onChange={(e) => void handleSessionChange(Number(e.target.value))}
            >
              {sessions.map(s => <option key={s.Id} value={s.Id}>{s.FormationTitre || s.Title || `Session #${s.Id}`}</option>)}
            </select>
          </div>
        </div>

        {participants.length === 0 ? (
          <div style={{ padding: '60px 0', textAlign: 'center', color: '#A3AED0' }}>
            <User size={48} style={{ opacity: 0.1, marginBottom: '16px' }} />
            <p>Aucun participant trouvé pour cette session.</p>
          </div>
        ) : (
          <table className={styles.table}>
            <thead>
              <tr>
                <th>PARTICIPANT</th>
                <th>SCORE OBTENU</th>
                <th>ÉLIGIBILITÉ</th>
                <th>ÉTAT</th>
                <th>ACTIONS</th>
              </tr>
            </thead>
            <tbody>
              {participants.map((p, idx) => (
                <tr key={idx}>
                  <td className={styles.participantCell}>
                    <div className={styles.avatar}>{p.initials || '??'}</div>
                    <span>{p.employeeName}</span>
                  </td>
                  <td>
                    <span style={{ fontSize: '16px', fontWeight: 800, color: '#1B2559' }}>{p.score || 0}/20</span>
                  </td>
                  <td>
                    {p.certificateEarned ? (
                      <span className={styles.badgeEligible} style={{ background: '#E6F6EC', color: '#05CD99' }}>
                        <CheckCircle size={14} /> Certificat Émis
                      </span>
                    ) : (p.score || 0) >= 14 ? (
                      <span className={styles.badgeEligible}><CheckCircle size={14} /> Éligible</span>
                    ) : (
                      <span className={styles.badgeNotEligible}><XCircle size={14} /> Requis ≥ 14</span>
                    )}
                  </td>
                  <td>
                    <span className={p.certificateEarned ? styles.statusReady : ((p.score || 0) >= 14 ? styles.statusReady : styles.statusNA)}>
                      {p.certificateEarned ? 'Envoyé' : ((p.score || 0) >= 14 ? 'Prêt' : 'En attente')}
                    </span>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: '8px' }}>
                      {(p.score || 0) >= 14 ? (
                        <button
                          className={styles.sendBtn}
                          onClick={() => void handleSendSingle(p)}
                          style={{ 
                            background: '#4318FF', 
                            color: 'white', 
                            padding: '8px 16px', 
                            borderRadius: '8px',
                            border: 'none',
                            cursor: 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px',
                            fontWeight: 700
                          }}
                        >
                          <Send size={14} /> {p.certificateEarned ? 'RENVOYER (TEST)' : 'ENVOYER'}
                        </button>
                      ) : (
                        <span style={{ color: '#A3AED0', fontSize: '12px' }}>Score insuffisant</span>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {participants.some(p => p.isEligible) && (
        <div className={styles.footer}>
          <button
            className={styles.sendAllBtn}
            onClick={handleSendAll}
            disabled={submitting}
          >
            {submitting ? <Loader2 className={styles.spin} size={20} /> : <Award size={20} />}
            Envoi Groupé des Certificats
          </button>
        </div>
      )}
    </div>
  );
}

