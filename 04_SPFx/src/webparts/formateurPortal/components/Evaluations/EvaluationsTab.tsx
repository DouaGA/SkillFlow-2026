import * as React from 'react';
import { useState, useEffect } from 'react';
import { ChevronRight, Loader2, ArrowLeft, Star, ClipboardCheck, User, CheckCircle } from 'lucide-react';
import { FormatorService } from '../../../../shared/services/FormatorService';
import { SessionService, ISession } from '../../../../shared/services/SessionService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import styles from './EvaluationsTab.module.scss';

import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import { PnPService } from '@/shared/services';

export default function EvaluationsTab({ context }: { context: any }): JSX.Element {
  const [sessions, setSessions] = useState<ISession[]>([]);
  const [selectedSession, setSelectedSession] = useState<ISession | null>(null);
  const [participants, setParticipants] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const { popView } = usePortalFlow();

  useEffect(() => {
    let isMounted = true;
    const loadSessions = async () => {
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
        
        console.log(`[EvaluationsTab] Fetching sessions for: ${myName} (SF ID: ${mySkillFlowId}, SP ID: ${spUserId})`);
        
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
        
        if (isMounted) setSessions(activeSessions);
      } catch (err) {
        console.error('❌ Error loading sessions for evaluations:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    void loadSessions();
    return () => { isMounted = false; };
  }, [context]);

  const handleSelectSession = async (session: ISession) => {
    if (!session.Id) return;
    setSelectedSession(session);
    setLoading(true);
    try {
      const parts = await FormatorService.getSessionParticipants(session.Id, session.FormationTitre || session.Title);
      const evals = await FormatorService.getSessionEvaluations(session.Id);
      
      const enrichedParts = parts.map(p => {
        const ev = evals.find(e => e.EmployeId === p.employeeId);
        return {
          ...p,
          qcm: ev?.ComprehensionScore || 0,
          practise: ev?.SkillAcquisitionScore || 0,
          participation: ev?.ParticipationScore || 0,
          final: ev?.OverallScore || 0,
          evalId: ev?.Id
        };
      });
      setParticipants(enrichedParts);
    } catch (err) {
      console.error('Error loading session details:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleScoreChange = (participantId: number, field: string, value: number) => {
    const safeValue = Math.min(20, Math.max(0, value));
    setParticipants(prev => prev.map(p => {
      if (p.employeeId === participantId) {
        const updated = { ...p, [field]: safeValue };
        updated.final = Math.round((updated.qcm + updated.practise + updated.participation) / 3);
        return updated;
      }
      return p;
    }));
  };

  const handleSaveParticipant = async (participant: any) => {
    if (!selectedSession || !selectedSession.Id) return;
    
    try {
      setSaving(true);
      
      if (participant.evalId) {
        await PnPService.updateListItem('Evaluations', participant.evalId, {
           ComprehensionScore: participant.qcm,
           SkillAcquisitionScore: participant.practise,
           ParticipationScore: participant.participation,
           OverallScore: participant.final,
           DateEvaluation: new Date().toISOString(),
           Feedback: 'Note mise à jour par le formateur'
        });
        await PnPService.updateListItem('SessionParticipants', participant.inscriptionId, {
           EvaluationScore: participant.final,
           EvaluationComments: 'Note mise à jour par le formateur'
        });
      } else {
        await FormatorService.saveEvaluation({
          SessionId: selectedSession.Id,
          EmployeId: participant.employeeId,
          ComprehensionScore: participant.qcm,
          SkillAcquisitionScore: participant.practise,
          ParticipationScore: participant.participation,
          OverallScore: participant.final,
          DateEvaluation: new Date() as any,
          Feedback: 'Évaluation initiale'
        }, participant.inscriptionId);
      }
      
      alert(`✅ Les notes de ${participant.employeeName} ont été validées !`);
    } catch (err) {
       console.error('Error saving participant evaluation:', err);
       alert(`❌ Erreur lors de l'enregistrement des notes de ${participant.employeeName}`);
    } finally {
      setSaving(false);
    }
  };

  const handleSaveAll = async () => {
    if (!selectedSession || !selectedSession.Id) return;
    setSaving(true);
    try {
      for (const p of participants) {
        if (p.evalId) {
          await PnPService.updateListItem('Evaluations', p.evalId, {
             ComprehensionScore: p.qcm,
             SkillAcquisitionScore: p.practise,
             ParticipationScore: p.participation,
             OverallScore: p.final,
             DateEvaluation: new Date().toISOString(),
             Feedback: 'Note mise à jour par le formateur'
          });
          await PnPService.updateListItem('SessionParticipants', p.inscriptionId, {
             EvaluationScore: p.final,
             EvaluationComments: 'Note mise à jour par le formateur'
          });
        } else {
          await FormatorService.saveEvaluation({
            SessionId: selectedSession.Id,
            EmployeId: p.employeeId,
            ComprehensionScore: p.qcm,
            SkillAcquisitionScore: p.practise,
            ParticipationScore: p.participation,
            OverallScore: p.final,
            DateEvaluation: new Date() as any,
            Feedback: 'Évaluation initiale'
          }, p.inscriptionId);
        }
      }
      alert('✅ Toutes les notes ont été validées avec succès !');
    } catch (err) {
       console.error('Error saving evaluations:', err);
       alert('Une erreur est survenue lors de l\'enregistrement.');
    } finally {
      setSaving(false);
    }
  };

  const handleCompleteSession = async () => {
    if (!selectedSession || !selectedSession.Id) return;
    
    const confirmClose = window.confirm("Êtes-vous sûr de vouloir clôturer cette session ? Cela va passer son statut à 'Terminée', générer les certificats pour les participants admis (note >= 14) et déduire le budget.");
    if (!confirmClose) return;

    try {
      setSaving(true);
      // Enregistrer les notes d'abord
      await handleSaveAll();
      
      // Clôturer la session
      await SessionService.completeSession(selectedSession.Id);
      
      alert("🎉 La session a été clôturée avec succès ! Les certificats ont été générés.");
      setSelectedSession(null);
      
      if (typeof window !== 'undefined') {
        window.location.reload();
      }
    } catch (err) {
      console.error('Error completing session:', err);
      alert("❌ Une erreur est survenue lors de la clôture de la session.");
    } finally {
      setSaving(false);
    }
  };

  if (loading && !selectedSession) {
    return (
      <div className={styles.loader}>
        <Loader2 className={styles.spin} size={40} />
        <p>Chargement de vos sessions...</p>
      </div>
    );
  }

  if (selectedSession) {
    return (
      <div className={styles.evalWrapper}>
        <div className={styles.pageHeader}>
          <button className={styles.backBtn} onClick={() => setSelectedSession(null)}>
            <ArrowLeft size={18} /> Retour au tableau
          </button>
          <h2>{selectedSession.FormationTitre || selectedSession.Title}</h2>
          <p>{new Date(selectedSession.DateDebut).toLocaleDateString()} • {participants.length} Participants éligibles</p>
        </div>

        <div className={styles.matrixCard}>
          <table className={styles.matrixTable}>
            <thead>
              <tr>
                <th>PARTICIPANT</th>
                <th>ACTIONS</th>
                <th>QCM /20</th>
                <th>PRATIQUE /20</th>
                <th>ASSIDUITÉ /20</th>
                <th>SCORE FINAL</th>
                <th>RÉSULTAT</th>
              </tr>
            </thead>
            <tbody>
              {participants.map((p, idx) => {
                const initials = p.employeeName?.split(' ').map((n: string) => n[0]).join('').toUpperCase().slice(0, 2);
                return (
                  <tr key={idx}>
                    <td className={styles.participantCell}>
                      <div className={styles.avatar}>{initials}</div>
                      <span>{p.employeeName}</span>
                    </td>
                    <td>
                      <button 
                        className={styles.validateBtn}
                        onClick={() => handleSaveParticipant(p)}
                        disabled={saving}
                        title="Valider les notes pour ce participant"
                      >
                        {saving ? <Loader2 className={styles.spin} size={16} /> : <CheckCircle size={16} />}
                        Valider
                      </button>
                    </td>
                    <td>
                      <input 
                        type="number" 
                        className={styles.scoreInput} 
                        value={p.qcm} 
                        onChange={(e) => handleScoreChange(p.employeeId, 'qcm', Number(e.target.value))}
                      />
                    </td>
                    <td>
                      <input 
                        type="number" 
                        className={styles.scoreInput} 
                        value={p.practise} 
                        onChange={(e) => handleScoreChange(p.employeeId, 'practise', Number(e.target.value))}
                      />
                    </td>
                    <td>
                      <input 
                        type="number" 
                        className={styles.scoreInput} 
                        value={p.participation} 
                        onChange={(e) => handleScoreChange(p.employeeId, 'participation', Number(e.target.value))}
                      />
                    </td>
                    <td className={styles.finalScore}>{p.final}/20</td>
                    <td>
                      <span className={`${styles.resultBadge} ${p.final >= 14 ? styles.pass : styles.fail}`}>
                        {p.final >= 14 ? 'Admis' : 'Non-admis'}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className={styles.footerActions} style={{ display: 'flex', gap: '16px', justifyContent: 'center', marginTop: '24px' }}>
          <button className={styles.saveBtn} onClick={handleSaveAll} disabled={saving}>
            {saving ? <Loader2 className={styles.spin} size={20} /> : <ClipboardCheck size={20} />}
            Valider et Enregistrer les Notes
          </button>
          {selectedSession.Statut !== 'Terminée' && (
            <button 
              className={styles.saveBtn} 
              onClick={handleCompleteSession} 
              disabled={saving}
              style={{
                background: '#10B981',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                padding: '10px 20px',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px'
              }}
            >
              {saving ? <Loader2 className={styles.spin} size={20} /> : <CheckCircle size={20} />}
              Clôturer la Session
            </button>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className={styles.evalWrapper}>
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
      <div className={styles.sessionGrid}>
        {sessions.length === 0 ? (
           <div className={styles.emptyState} style={{ gridColumn: '1 / -1' }}>
             <User size={48} style={{ opacity: 0.1, marginBottom: '16px' }} />
             <p>Aucune session à évaluer pour le moment.</p>
           </div>
        ) : (
          sessions.map(session => (
            <div key={session.Id} className={styles.sessionCard}>
              <div className={styles.sessionInfo}>
                <h3>{session.FormationTitre || session.Title}</h3>
                <p>{new Date(session.DateDebut).toLocaleDateString()} • {session.PlacesOccupees} Inscrits</p>
                <button className={styles.detailsBtn} onClick={() => handleSelectSession(session)}>
                  Accéder à l'évaluation <ChevronRight size={16} />
                </button>
              </div>
              
              <div className={styles.scoreBadge}>
                <div className={styles.scoreValue}><Star size={24} fill="#E8610A" /></div>
                <div className={styles.scoreLabel}>Moyenne</div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}



