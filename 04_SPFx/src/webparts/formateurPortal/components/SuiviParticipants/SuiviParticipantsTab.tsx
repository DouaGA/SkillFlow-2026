import * as React from 'react';
import { useState, useEffect, useContext } from 'react';
import { 
  CheckCircle, XCircle, Loader2, Send, Award, User, Users,
  Save, ArrowLeft, Calendar, ChevronDown, AlertCircle
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { SessionService, ISession } from '../../../../shared/services/SessionService';
import { FormatorService } from '../../../../shared/services/FormatorService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { PnPService } from '../../../../shared/services/PnPService';
import styles from './SuiviParticipantsTab.module.scss';

interface IEnrichedParticipant {
  inscriptionId: number;
  employeeId: number;
  employeeName: string;
  employeeEmail: string;
  present: boolean;
  qcm: number;
  practise: number;
  participation: number;
  final: number;
  evalId?: number;
  feedback: string;
  certificateEarned: boolean;
  isEligible: boolean;
  saving?: boolean;
  sendingCert?: boolean;
  initials: string;
}

export default function SuiviParticipantsTab({ context }: { context: any }): JSX.Element {
  const [sessions, setSessions] = useState<ISession[]>([]);
  const [selectedSession, setSelectedSession] = useState<ISession | null>(null);
  const [participants, setParticipants] = useState<IEnrichedParticipant[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingParticipants, setLoadingParticipants] = useState(false);
  const [formateurId, setFormateurId] = useState<number>(0);
  
  const [eligibleEmployees, setEligibleEmployees] = useState<{ Id: number; Title: string; Email: string }[]>([]);
  const [selectedEligibleEmpId, setSelectedEligibleEmpId] = useState<number | 'none'>('none');
  const [addingParticipant, setAddingParticipant] = useState(false);
  
  const { initialized } = useContext(SharePointContext);
  const { popView } = usePortalFlow();

  // ─── 1. CHARGER LES SESSIONS ACCEPTÉES DU FORMATEUR ───
  useEffect(() => {
    let isMounted = true;
    const loadInitialData = async () => {
      if (!initialized) return;
      try {
        setLoading(true);
        let userEmail = context.pageContext.user.email || context.pageContext.user.loginName;
        let userName = context.pageContext.user.displayName;
        try {
          const spUser = await PnPService.getCurrentUser();
          if (spUser) {
            if (spUser.Email) userEmail = spUser.Email;
            if (spUser.Title) userName = spUser.Title;
          }
        } catch (currentUserErr) {
          console.warn('⚠️ [SuiviParticipantsTab] Failed to fetch current SP user, falling back to context:', currentUserErr);
        }

        const formateur = await EmployeService.getEmployeByEmail(userEmail, userName);

        const fId = formateur?.Id;
        if (!fId) {
          console.warn('⚠️ Formateur non identifié dans la liste Employés.');
          if (isMounted) {
            setSessions([]);
            setLoading(false);
          }
          return;
        }
        if (isMounted) setFormateurId(fId);

        const data = await SessionService.getSessionsByFormateur(fId, userEmail, userName);
        if (isMounted) {
          // Afficher les sessions actives/confirmées/complétées du formateur
          // Exclure les propositions non acceptées (Proposée), les refusées et les annulées
          console.log(`\n🔍 [DEBUG] Sessions Loading for Trainer ${userName} (ID: ${fId})`);
          console.log(`   Total sessions from service: ${data?.length || 0}`);
          
          if (data && data.length > 0) {
            console.log(`   📋 All sessions by status:`);
            data.forEach(s => {
              console.log(`      → Session ${s.Id}: "${s.Title}" - Statut: "${s.Statut}" - Formation: ${s.FormationTitre || 'N/A'}`);
            });
          }
          
          const acceptedSessions = (data || []).filter(s => {
            const status = (s.Statut || '').toLowerCase().trim();
            const isAccepted = status.includes('planifi') || 
                               status.includes('confirm') || 
                               status.includes('programm');
            if (!isAccepted) {
              console.log(`      ❌ FILTERED OUT: "${s.Title}" (Status: "${s.Statut}" is excluded)`);
            }
            return isAccepted;
          });

          console.log(`   ✅ Filtered to accepted sessions: ${acceptedSessions.length}`);
          acceptedSessions.forEach(s => {
            console.log(`      → ${s.Id}: "${s.Title}" (${s.Statut})`);
          });
          console.log(`\n`);

          console.log(`📊 [DEBUG DROPDOWN] About to set ${acceptedSessions.length} sessions to state:`);
          acceptedSessions.forEach((s, idx) => {
            console.log(`    ${idx + 1}. "${s.FormationTitre || s.Title}" (ID: ${s.Id}, Status: ${s.Statut})`);
          });
          
          setSessions(acceptedSessions);
          
          console.log(`✅ [DEBUG DROPDOWN] Sessions state updated. Rendering dropdown with ${acceptedSessions.length} items.`);
          
          if (acceptedSessions.length > 0) {
            console.log(`🎯 [DEBUG DROPDOWN] Auto-selecting first session: "${acceptedSessions[0].Title}" (ID: ${acceptedSessions[0].Id})`);
            setSelectedSession(acceptedSessions[0]);
            await loadSessionDetails(acceptedSessions[0], fId);
          }
        }
      } catch (err) {
        console.error('❌ Error loading sessions for participants tracking:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    void loadInitialData();
    return () => { isMounted = false; };
  }, [initialized, context]);

  // ─── 2. CHARGER LES PARTICIPANTS ET ÉVALUATIONS DE LA SESSION SÉLECTIONNÉE ───
  const loadSessionDetails = async (session: ISession, fId: number = formateurId) => {
    if (!session || !session.Id) return;
    try {
      setLoadingParticipants(true);
      console.log(`\n🔍 [SuiviParticipantsTab] ════════════════════════════════════════`);
      console.log(`   Loading session details for: "${session.Title}" (ID: ${session.Id})`);
      console.log(`   FormationId: ${session.FormationId}, FormationTitre: ${session.FormationTitre}`);
      console.log(`   Statut: ${session.Statut}`);
      
      const parts = await FormatorService.getSessionParticipants(session.Id, session.FormationTitre || session.Title);
      console.log(`   📝 Participants loaded: ${parts?.length || 0}`);
      if (parts && parts.length > 0) {
        parts.forEach(p => {
          console.log(`      → ${p.employeeId}: ${p.employeeName} (${p.employeeEmail})`);
        });
      }
      
      const evals = await FormatorService.getSessionEvaluations(session.Id);
      console.log(`   📊 Evaluations loaded: ${evals?.length || 0}`);
      if (evals && evals.length > 0) {
        evals.forEach(e => {
          console.log(`      → Employee ${e.EmployeId}: QCM=${e.ComprehensionScore}, Practise=${e.SkillAcquisitionScore}, Participation=${e.ParticipationScore}, Final=${e.OverallScore}`);
        });
      }
      
      const enriched = parts.map(p => {
        const ev = evals.find(e => e.EmployeId === p.employeeId);
        
        // Presence check: support multiple variants
        const isPresent = p.status === 'Present' || p.status === 'Completed' || (p as any).present === true || (p as any).Present === true || (p.status as string) === 'Attended';
        
        const qcm = ev?.ComprehensionScore ?? p.score ?? 0;
        const practise = ev?.SkillAcquisitionScore ?? p.score ?? 0;
        const participation = ev?.ParticipationScore ?? p.score ?? 0;
        const final = ev?.OverallScore ?? p.score ?? 0;
        const certificateEarned = p.certificateEarned || false;

        return {
          ...p,
          present: isPresent,
          qcm,
          practise,
          participation,
          final,
          evalId: ev?.Id,
          feedback: ev?.Feedback || '',
          certificateEarned,
          isEligible: final >= 14,
          initials: (p.employeeName || '??').split(' ').map((n: string) => n[0]).join('').toUpperCase().slice(0, 2),
          saving: false,
          sendingCert: false
        };
      });
      
      setParticipants(enriched);

      // Charger les collaborateurs éligibles : INTERSECTION entre
      // 1. DemandesFormation acceptées par RH (Acceptee/Approuvee_RH)
      // 2. La session sélectionnée (liée à la même formation)
      
      // IMPORTANT: Check if session exists and has FormationId or FormationTitre
      if (!session || !session.Id) {
        console.log(`\n⚠️ [DEBUG] Session object is null or missing ID - skipping eligible employees loading`);
        setEligibleEmployees([]);
        return;
      }

      if (session.FormationId || session.FormationTitre) {
        console.log(`\n🔍 [DEBUG] Loading eligible employees for session:`);
        console.log(`   Session ID: ${session.Id}`);
        console.log(`   Session Title: ${session.Title || 'N/A'}`);
        console.log(`   Formation ID: ${session.FormationId || 'NOT SET'}`);
        console.log(`   Formation Title: ${session.FormationTitre || 'NOT SET'}`);
        
        const { DemandeService } = await import('../../../../shared/services/DemandeService');
        const allDemandes = await DemandeService.getAllDemandes();
        console.log(`   📦 Total demandes loaded: ${allDemandes.length}`);
        
        // Show breakdown of all demandes
        if (allDemandes.length > 0) {
          const demandsByStatus = allDemandes.reduce((acc: any, d) => {
            const status = d.Status || 'UNKNOWN';
            acc[status] = (acc[status] || 0) + 1;
            return acc;
          }, {});
          console.log(`   📊 Demandes by status:`, demandsByStatus);
        }
        
        // 1. Filtrer les demandes approuvées par RH pour CETTE formation
        const approvedDemandes = allDemandes.filter(d => {
          // Vérifier le statut : doit être acceptée/approuvée RH
          const isApproved = d.Status === 'Acceptee' || d.Status === 'Approuvee_RH';
          if (!isApproved) {
            console.log(`   ❌ [FILTERED OUT] Demande ID ${d.Id} (${d.EmployeNom}): Status="${d.Status}" (not Acceptee/Approuvee_RH)`);
            return false;
          }
          if (!d.EmployeId) {
            console.log(`   ❌ [FILTERED OUT] Demande ID ${d.Id}: No EmployeId`);
            return false;
          }

          // Match par FormationId (prioritaire)
          if (session.FormationId && session.FormationId > 0 &&
              d.FormationId && Number(d.FormationId) === Number(session.FormationId)) {
            console.log(`   ✅ [MATCHED] Demande ID ${d.Id} (${d.EmployeNom}): FormationId match (${d.FormationId} == ${session.FormationId})`);
            return true;
          }

          // Fallback: match par titre de formation (quand FormationId = 0 ou absent)
          if (session.FormationTitre && d.FormationTitre) {
            const sessionTitle = session.FormationTitre.toLowerCase().trim();
            const demandeTitle = d.FormationTitre.toLowerCase().trim();
            const isTitleMatch = sessionTitle === demandeTitle || sessionTitle.includes(demandeTitle) || demandeTitle.includes(sessionTitle);
            if (isTitleMatch) {
              console.log(`   ✅ [MATCHED] Demande ID ${d.Id} (${d.EmployeNom}): FormationTitre match ("${d.FormationTitre}" ~ "${session.FormationTitre}")`);
              return true;
            } else {
              console.log(`   ❌ [FILTERED OUT] Demande ID ${d.Id} (${d.EmployeNom}): FormationTitre mismatch ("${d.FormationTitre}" ≠ "${session.FormationTitre}")`);
              return false;
            }
          }

          if (!session.FormationId && !session.FormationTitre) {
            console.log(`   ⚠️ [FILTERED OUT] Demande ID ${d.Id}: Session has no FormationId or FormationTitre to match against`);
          }
          return false;
        });

        console.log(`   🔗 APPROVED & MATCHED demandes: ${approvedDemandes.length}`);
        approvedDemandes.forEach(d => {
          console.log(`      → Demande ${d.Id}: ${d.EmployeNom} (${d.EmployeEmail}) - Formation: ${d.FormationTitre}`);
        });

        // 2. Récupérer les ID des participants déjà inscrits
        const enrolledEmpIds = new Set(enriched.map(p => Number(p.employeeId)));
        console.log(`   👥 Already enrolled employees: ${enrolledEmpIds.size}`);
        if (enrolledEmpIds.size > 0) {
          Array.from(enrolledEmpIds).forEach(empId => {
            const p = enriched.find(x => Number(x.employeeId) === empId);
            console.log(`      → Employee ${empId}: ${p?.employeeName} (${p?.employeeEmail})`);
          });
        }
        
        // 3. Créer une liste unique des employés éligibles non inscrits
        const uniqueEligible = Array.from(new Map(approvedDemandes.map(d => [
          Number(d.EmployeId),
          { 
            Id: Number(d.EmployeId)!, 
            Title: d.EmployeNom || d.EmployeEmail || `Employé #${d.EmployeId}`, 
            Email: d.EmployeEmail || '' 
          }
        ])).values()).filter(emp => {
          const isAlreadyEnrolled = enrolledEmpIds.has(Number(emp.Id));
          if (isAlreadyEnrolled) {
            console.log(`   ⚠️ [DUPLICATE] Employee ${emp.Id} (${emp.Title}) already enrolled - filtered out`);
          }
          return !isAlreadyEnrolled;
        });

        console.log(`   ✅ FINAL ELIGIBLE (not yet enrolled): ${uniqueEligible.length}`);
        uniqueEligible.forEach(emp => {
          console.log(`      → ${emp.Id}: ${emp.Title} (${emp.Email})`);
        });
        console.log(`\n`);

        setEligibleEmployees(uniqueEligible);
        setSelectedEligibleEmpId('none');
      } else {
        console.log(`\n⚠️ [DEBUG] Session "${session.Title}" has NO FormationId (${session.FormationId}) AND NO FormationTitre (${session.FormationTitre}) → Cannot match eligible employees\n`);
        setEligibleEmployees([]);
      }
    } catch (err) {
      console.error('❌ Error loading participants/evals details:', err);
    } finally {
      setLoadingParticipants(false);
    }
  };

  // ─── 3. CHANGEMENT DE SESSION ───
  const handleSessionChange = async (sessionId: number) => {
    const session = sessions.find(s => s.Id === sessionId);
    if (session) {
      setSelectedSession(session);
      await loadSessionDetails(session);
    }
  };

  // ─── 4. ENREGISTRER LA PRÉSENCE (IMMEDIATE TOGGLE) ───
  const handlePresenceToggle = async (p: IEnrichedParticipant) => {
    const newPresence = !p.present;
    
    // Optimistic UI Update
    setParticipants(prev => prev.map(item => 
      item.inscriptionId === p.inscriptionId ? { ...item, present: newPresence } : item
    ));

    try {
      await PnPService.updateListItem('SessionParticipants', p.inscriptionId, {
        Status: newPresence ? 'Present' : 'Absent',
        Present: newPresence
      });
      console.log(`✅ Presence toggled to ${newPresence} for participant ${p.employeeName}`);
    } catch (err) {
      console.error('❌ Error saving presence to SharePoint:', err);
      // Rollback on error
      setParticipants(prev => prev.map(item => 
        item.inscriptionId === p.inscriptionId ? { ...item, present: p.present } : item
      ));
      alert('Une erreur est survenue lors de la sauvegarde de la présence.');
    }
  };

  // ─── 5. MODIFICATION D'UNE NOTE ───
  const handleScoreChange = (participantId: number, field: 'qcm' | 'practise' | 'participation', val: number) => {
    const safeValue = Math.min(20, Math.max(0, val));
    setParticipants(prev => prev.map(p => {
      if (p.employeeId === participantId) {
        const updated = { ...p, [field]: safeValue };
        updated.final = Math.round((updated.qcm + updated.practise + updated.participation) / 3);
        updated.isEligible = updated.final >= 14;
        return updated;
      }
      return p;
    }));
  };

  // ─── 6. MODIFICATION DU COMMENTAIRE ───
  const handleFeedbackChange = (participantId: number, val: string) => {
    setParticipants(prev => prev.map(p => {
      if (p.employeeId === participantId) {
        return { ...p, feedback: val };
      }
      return p;
    }));
  };

  // ─── 7. SAUVEGARDE INDIVIDUELLE (PERSONNE PAR PERSONNE) ───
  const handleSaveIndividual = async (p: IEnrichedParticipant) => {
    if (!selectedSession || !selectedSession.Id) return;
    
    // Set saving loading state
    setParticipants(prev => prev.map(item => 
      item.inscriptionId === p.inscriptionId ? { ...item, saving: true } : item
    ));

    try {
      if (p.evalId) {
        // Mettre à jour l'évaluation existante
        await PnPService.updateListItem('Evaluations', p.evalId, {
          ComprehensionScore: p.qcm,
          SkillAcquisitionScore: p.practise,
          ParticipationScore: p.participation,
          OverallScore: p.final,
          DateEvaluation: new Date().toISOString(),
          Feedback: p.feedback,
          FormateurId: formateurId
        });
        
        // Mettre à jour l'inscription
        await PnPService.updateListItem('SessionParticipants', p.inscriptionId, {
          Evaluation: p.final,
          Feedback: p.feedback
        });
      } else {
        // Créer une nouvelle évaluation
        const newEv = await FormatorService.saveEvaluation({
          SessionId: selectedSession.Id,
          EmployeId: p.employeeId,
          ComprehensionScore: p.qcm,
          SkillAcquisitionScore: p.practise,
          ParticipationScore: p.participation,
          OverallScore: p.final,
          Feedback: p.feedback,
          FormateurId: formateurId
        }, p.inscriptionId);

        // Mettre à jour l'evalId local pour les prochaines modifs
        setParticipants(prev => prev.map(item => 
          item.inscriptionId === p.inscriptionId ? { ...item, evalId: newEv.Id } : item
        ));
      }

      console.log(`✅ Evaluation saved for ${p.employeeName}`);
      alert(`Notes et feedback enregistrés pour ${p.employeeName} !`);
    } catch (err) {
      console.error('❌ Error saving individual evaluation:', err);
      alert('Une erreur est survenue lors de la sauvegarde.');
    } finally {
      setParticipants(prev => prev.map(item => 
        item.inscriptionId === p.inscriptionId ? { ...item, saving: false } : item
      ));
    }
  };

  // ─── 8. ENVOYER LE CERTIFICAT INDIVIDUELLEMENT ───
  const handleSendCertificate = async (p: IEnrichedParticipant) => {
    if (!selectedSession || !selectedSession.Id) return;

    setParticipants(prev => prev.map(item => 
      item.inscriptionId === p.inscriptionId ? { ...item, sendingCert: true } : item
    ));

    try {
      console.log(`🚀 [SuiviParticipantsTab] Sending certificate for ${p.employeeName}...`);
      await FormatorService.resendCertificate(
        selectedSession.Id,
        {
          employeeId: p.employeeId,
          employeeName: p.employeeName,
          employeeEmail: p.employeeEmail,
          score: p.final
        },
        selectedSession.FormationTitre || selectedSession.Title
      );
      
      // Update local state to show it was sent
      setParticipants(prev => prev.map(item => 
        item.inscriptionId === p.inscriptionId ? { ...item, certificateEarned: true } : item
      ));
      
      alert(`✅ Certificat généré et envoyé avec succès à ${p.employeeName} !`);
    } catch (err) {
      console.error('❌ Error sending certificate:', err);
      alert("Une erreur est survenue lors de la génération/l'envoi du certificat.");
    } finally {
      setParticipants(prev => prev.map(item => 
        item.inscriptionId === p.inscriptionId ? { ...item, sendingCert: false } : item
      ));
    }
  };

  // ─── 9. INSCRIRE UN COLLABORATEUR MANUELLEMENT ───
  const handleAddParticipant = async () => {
    if (!selectedSession || !selectedSession.Id || selectedEligibleEmpId === 'none') return;
    
    const empToAdd = eligibleEmployees.find(e => e.Id === Number(selectedEligibleEmpId));
    if (!empToAdd) return;

    try {
      setAddingParticipant(true);
      await SessionService.enrollParticipant(
        selectedSession.Id,
        empToAdd.Id,
        empToAdd.Title,
        empToAdd.Email
      );
      alert(`🎉 ${empToAdd.Title} a été inscrit à la session avec succès !`);
      await loadSessionDetails(selectedSession);
    } catch (err) {
      console.error('❌ Error enrolling participant:', err);
      alert("Une erreur est survenue lors de l'inscription du participant.");
    } finally {
      setAddingParticipant(false);
    }
  };

  // ─── 10. RETIRER UN PARTICIPANT DE LA SESSION ───
  const handleRemoveParticipant = async (p: IEnrichedParticipant) => {
    if (!selectedSession || !selectedSession.Id) return;
    if (!window.confirm(`Voulez-vous vraiment retirer ${p.employeeName} de cette session ?`)) return;

    try {
      setParticipants(prev => prev.map(item => 
        item.inscriptionId === p.inscriptionId ? { ...item, saving: true } : item
      ));

      await SessionService.unenrollParticipant(p.inscriptionId, selectedSession.Id);
      alert(`👋 ${p.employeeName} a été retiré de la session.`);
      await loadSessionDetails(selectedSession);
    } catch (err) {
      console.error('❌ Error unenrolling participant:', err);
      alert("Une erreur est survenue lors du retrait du participant.");
    }
  };

  // ─── RENDU LOADER GÉNÉRAL ───
  if (!initialized || loading) {
    return (
      <div className={styles.loader}>
        <Loader2 className={styles.spin} size={40} />
        <p>Récupération des sessions acceptées...</p>
      </div>
    );
  }

  return (
    <div className={styles.suiviWrapper}>
      {/* Bouton Retour */}
      <div className={styles.actionRow}>
         <button className={styles.backBtn} onClick={popView}>
           <ArrowLeft size={16} /> Retour à l'accueil
         </button>
      </div>

      {/* Sélecteur de session et infos */}
      <div className={styles.headerCard}>
        <div className={styles.sessionSelectorSection}>
          <div className={styles.iconBox}>
            <Calendar size={28} />
          </div>
          <div className={styles.selectorTexts}>
            <span className={styles.label}>SESSION DE FORMATION ACTIVE</span>
            <div className={styles.selectContainer}>
              <select
                className={styles.sessionSelect}
                value={selectedSession?.Id || ''}
                onChange={(e) => void handleSessionChange(Number(e.target.value))}
              >
                {sessions.length === 0 && <option value="">Aucune session acceptée</option>}
                {sessions.map(s => (
                  <option key={s.Id} value={s.Id}>
                    {s.FormationTitre || s.Title || `Session #${s.Id}`}
                  </option>
                ))}
              </select>
              <ChevronDown size={18} className={styles.dropdownIcon} />
            </div>
          </div>
        </div>

        {selectedSession && (
          <div className={styles.sessionDetailsBadge}>
            <div className={styles.detailItem}>
              <strong>Statut :</strong> <span>{selectedSession.Statut}</span>
            </div>
            <div className={styles.detailItem}>
              <strong>Salle :</strong> <span>{selectedSession.Salle || 'Non définie'}</span>
            </div>
            <div className={styles.detailItem}>
              <strong>Inscrits :</strong> <span>{participants.length}</span>
            </div>
          </div>
        )}
      </div>

      {/* Section d'inscription manuelle par participant (Gérer user par user) */}
      {selectedSession && sessions.length > 0 && (
        <div style={{
          background: 'white',
          borderRadius: '20px',
          padding: '20px 24px',
          border: '1px solid #F1F5F9',
          boxShadow: '0 4px 20px rgba(0,0,0,0.01)',
          display: 'flex',
          alignItems: 'center',
          gap: '16px',
          flexWrap: 'wrap',
          marginBottom: '20px'
        }}>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', flex: 1, minWidth: '250px' }}>
            <span style={{ fontSize: '11px', fontWeight: 800, color: '#A3AED0', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
              Inscrire un collaborateur approuvé (Gérer user par user)
            </span>
            {eligibleEmployees.length === 0 ? (
              <span style={{ fontSize: '14px', fontWeight: 700, color: '#A3AED0', padding: '10px 0' }}>
                Aucun collaborateur approuvé supplémentaire à inscrire pour cette formation.
              </span>
            ) : (
              <select
                value={selectedEligibleEmpId}
                onChange={(e) => setSelectedEligibleEmpId(e.target.value === 'none' ? 'none' : Number(e.target.value))}
                style={{
                  padding: '10px 14px',
                  borderRadius: '10px',
                  border: '1px solid #E0E5F2',
                  fontSize: '14px',
                  fontWeight: 700,
                  color: '#1B2559',
                  outline: 'none',
                  cursor: 'pointer',
                  backgroundColor: 'white',
                  width: '100%',
                  minHeight: '40px'
                }}
              >
                <option value="none">Choisir un collaborateur éligible...</option>
                {eligibleEmployees.map(emp => (
                  <option key={emp.Id} value={emp.Id}>
                    {emp.Title} ({emp.Email})
                  </option>
                ))}
              </select>
            )}
          </div>
          {eligibleEmployees.length > 0 && (
            <button
              onClick={() => void handleAddParticipant()}
              disabled={selectedEligibleEmpId === 'none' || addingParticipant}
              style={{
                padding: '12px 24px',
                backgroundColor: '#4318FF',
                color: 'white',
                border: 'none',
                borderRadius: '10px',
                fontWeight: 800,
                fontSize: '14px',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                alignSelf: 'flex-end',
                boxShadow: '0 4px 12px rgba(67, 24, 255, 0.15)',
                transition: 'all 0.2s',
                opacity: (selectedEligibleEmpId === 'none' || addingParticipant) ? 0.6 : 1,
                minHeight: '40px'
              }}
            >
              {addingParticipant ? <Loader2 className={styles.spin} size={16} /> : <Users size={16} />}
              Inscrire à la session
            </button>
          )}
        </div>
      )}

      {/* État vide si aucune session */}
      {sessions.length === 0 ? (
        <div className={styles.emptyState}>
          <AlertCircle size={48} className={styles.emptyIcon} />
          <h3>Aucune session acceptée</h3>
          <p>Vous n'avez pas de session confirmée ou programmée actuellement. Veuillez accepter des propositions dans votre planning.</p>
        </div>
      ) : loadingParticipants ? (
        <div className={styles.loader}>
          <Loader2 className={styles.spin} size={30} />
          <p>Récupération des participants...</p>
        </div>
      ) : (
        /* Tableau Principal */
        <div className={styles.tableContainer}>
          <table className={styles.trackingTable}>
            <thead>
              <tr>
                <th>Participant</th>
                <th style={{ textAlign: 'center' }}>Présence</th>
                <th style={{ textAlign: 'center' }}>Validation</th>
                <th>Notes /20</th>
                <th>Résultat</th>
                <th>Feedback / Commentaire</th>
                <th style={{ textAlign: 'center' }}>Certificat</th>
              </tr>
            </thead>
            <tbody>
              {participants.length === 0 ? (
                <tr>
                  <td colSpan={7} className={styles.noParticipantsCell}>
                    <User size={32} style={{ opacity: 0.3, marginBottom: '8px' }} />
                    <p>Aucun participant n'est encore inscrit à cette session.</p>
                  </td>
                </tr>
              ) : (
                participants.map((p) => (
                  <tr key={p.inscriptionId} className={!p.present ? styles.absentRow : undefined}>
                    {/* Identité */}
                    <td className={styles.participantCell}>
                      <button
                        className={styles.removeParticipantBtn}
                        onClick={() => void handleRemoveParticipant(p)}
                        title="Retirer ce participant de la session"
                        style={{
                          background: 'none',
                          border: 'none',
                          color: '#EE5D50',
                          cursor: 'pointer',
                          padding: '4px',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          borderRadius: '6px',
                          transition: 'all 0.2s',
                          marginRight: '8px'
                        }}
                        onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = '#FFEEED')}
                        onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = 'transparent')}
                      >
                        <XCircle size={18} />
                      </button>
                      <div className={`${styles.avatar} ${p.present ? styles.avatarPresent : ''}`}>
                        {p.initials}
                      </div>
                      <div className={styles.participantMeta}>
                        <span className={styles.name}>{p.employeeName}</span>
                        <span className={styles.email}>{p.employeeEmail}</span>
                      </div>
                    </td>

                    {/* Présence Toggle */}
                    <td style={{ textAlign: 'center' }}>
                      <div 
                        className={`${styles.presenceToggle} ${p.present ? styles.active : ''}`}
                        onClick={() => void handlePresenceToggle(p)}
                        title={p.present ? "Marquer comme absent" : "Marquer comme présent"}
                      >
                        <div className={`${styles.toggleKnob} ${p.present ? styles.active : ''}`} />
                      </div>
                      <span className={styles.presenceLabel}>
                        {p.present ? 'Présent' : 'Absent'}
                      </span>
                    </td>

                    {/* Enregistrer (Validation Individuelle) */}
                    <td style={{ textAlign: 'center' }}>
                      <button
                        className={styles.saveIndividualBtn}
                        onClick={() => void handleSaveIndividual(p)}
                        disabled={p.saving || !p.present}
                        title="Enregistrer pour ce participant uniquement"
                      >
                        {p.saving ? (
                          <Loader2 className={styles.spin} size={16} />
                        ) : (
                          <Save size={16} />
                        )}
                        <span>Enregistrer</span>
                      </button>
                    </td>

                    {/* Évaluations */}
                    <td>
                      <div className={styles.scoresGrid}>
                        <div className={styles.scoreInputWrapper}>
                          <label>QCM</label>
                          <input
                            type="number"
                            disabled={!p.present}
                            className={styles.scoreInput}
                            value={p.qcm}
                            onChange={(e) => handleScoreChange(p.employeeId, 'qcm', Number(e.target.value))}
                          />
                        </div>
                        <div className={styles.scoreInputWrapper}>
                          <label>Pratique</label>
                          <input
                            type="number"
                            disabled={!p.present}
                            className={styles.scoreInput}
                            value={p.practise}
                            onChange={(e) => handleScoreChange(p.employeeId, 'practise', Number(e.target.value))}
                          />
                        </div>
                        <div className={styles.scoreInputWrapper}>
                          <label>Assiduité</label>
                          <input
                            type="number"
                            disabled={!p.present}
                            className={styles.scoreInput}
                            value={p.participation}
                            onChange={(e) => handleScoreChange(p.employeeId, 'participation', Number(e.target.value))}
                          />
                        </div>
                        <div className={styles.finalScoreWrapper}>
                          <label>Finale</label>
                          <span className={styles.finalScoreValue}>{p.final}/20</span>
                        </div>
                      </div>
                    </td>

                    {/* Résultat Badge */}
                    <td>
                      {p.present ? (
                        <span className={`${styles.resultBadge} ${p.isEligible ? styles.pass : styles.fail}`}>
                          {p.isEligible ? 'Admis' : 'Non-admis'}
                        </span>
                      ) : (
                        <span className={`${styles.resultBadge} ${styles.fail}`}>
                          Absent
                        </span>
                      )}
                    </td>

                    {/* Feedback / Commentaire */}
                    <td>
                      <textarea
                        disabled={!p.present}
                        placeholder="Ex: Excellent travail..."
                        className={styles.feedbackTextarea}
                        value={p.feedback}
                        onChange={(e) => handleFeedbackChange(p.employeeId, e.target.value)}
                      />
                    </td>

                    {/* Certificat */}
                    <td style={{ textAlign: 'center' }}>
                      {!p.present ? (
                        <span className={styles.certNotEligible}>Absent</span>
                      ) : p.certificateEarned ? (
                        <div className={styles.certDoneWrapper}>
                          <span className={styles.certSentLabel}><CheckCircle size={14} /> Envoyé</span>
                          <button
                            className={styles.resendBtn}
                            onClick={() => void handleSendCertificate(p)}
                            disabled={p.sendingCert}
                            title="Renvoyer le certificat par email"
                          >
                            {p.sendingCert ? <Loader2 className={styles.spin} size={12} /> : <Send size={12} />}
                            Renvoyer
                          </button>
                        </div>
                      ) : p.isEligible ? (
                        <button
                          className={styles.sendCertBtn}
                          onClick={() => void handleSendCertificate(p)}
                          disabled={p.sendingCert}
                          title="Générer & envoyer le certificat"
                        >
                          {p.sendingCert ? (
                            <Loader2 className={styles.spin} size={14} />
                          ) : (
                            <Award size={14} />
                          )}
                          <span>Émettre</span>
                        </button>
                      ) : (
                        <span className={styles.certNotEligible}><XCircle size={14} /> Requis ≥ 14</span>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
