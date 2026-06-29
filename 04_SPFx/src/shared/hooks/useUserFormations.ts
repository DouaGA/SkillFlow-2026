/**
 * useUserFormations.ts - Hook partagé pour récupérer les formations d'un utilisateur
 * Utilisé par tous les portails (employeePortal, formateurPortal, etc.)
 */

import { useState, useEffect, useContext } from 'react';
import { SessionService, ISession } from '../services/SessionService';
import { CertificatService, ICertificat } from '../services/CertificatService';
import { EmployeService } from '../services/EmployeService';
import { SharePointContext } from '../context/SharePointContext';

export interface FormationProgrammee {
  Id: number;
  Title: string;
  DateDebut: string;
  DateFin: string;
  HeureDebut: string;
  HeureFin: string;
  Progression: number;
  Formateur: string;
  Salle?: string;
  Statut: string;
}

export interface FormationTerminee {
  Id: number;
  Title: string;
  DateFin: string;
  Note?: number; // OverallScore
  ComprehensionScore?: number;
  SkillAcquisitionScore?: number;
  ParticipationScore?: number;
  Feedback?: string;
  CertificatObtenu: boolean;
}

export interface Certificat {
  Id: number;
  Title: string;
  DateObtention: string;
  Organisme: string;
  Statut: string;
}

export interface UseUserFormationsResult {
  formationsProgrammees: FormationProgrammee[];
  formationsTerminees: FormationTerminee[];
  certificats: Certificat[];
  loading: boolean;
  error: string | null;
  refresh: () => void;
}

/**
 * Hook pour récupérer les formations et certificats d'un utilisateur
 * @param userEmail - Email de l'utilisateur
 * @returns {UseUserFormationsResult}
 */
export function useUserFormations(userEmail: string): UseUserFormationsResult {
  const [formationsProgrammees, setFormationsProgrammees] = useState<FormationProgrammee[]>([]);
  const [formationsTerminees, setFormationsTerminees] = useState<FormationTerminee[]>([]);
  const [certificats, setCertificats] = useState<Certificat[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const sharePointContext = useContext(SharePointContext);

  if (!sharePointContext) {
    throw new Error(
      'useUserFormations must be used within <SharePointProvider>. ' +
      'Wrap your component tree with SharePointProvider at the webpart level.'
    );
  }

  const { initialized } = sharePointContext;

  const fetchData = async () => {
    if (!initialized || !userEmail) return;

    // Si on n'a aucune donnée, on montre le loader initial
    if (formationsProgrammees.length === 0 && formationsTerminees.length === 0) {
      setLoading(true);
    }

    try {
      console.log(`🔍 [useUserFormations] Fetching formations for user: ${userEmail}`);

      const displayName = sharePointContext.userProfile?.Title || sharePointContext.graphUser?.displayName || "";
      const employe = await EmployeService.getEmployeByEmail(userEmail, displayName);
      if (!employe || !employe.Id) {
        console.warn(`⚠️ [useUserFormations] Employé non trouvé pour email: ${userEmail}`);
        setError('Profil utilisateur non trouvé');
        setLoading(false);
        return;
      }

      const employeId = employe.Id;
      console.log(`[useUserFormations] 👤 Employé ID: ${employeId}`);

      // 1. Sessions où l'employé est DÉJÀ inscrit (avec fallback email/nom)
      const enrolledSessions = await SessionService.getSessionsByParticipant(employeId, userEmail, employe.Title);
      console.log(`[useUserFormations] 📝 Enrolled sessions count: ${enrolledSessions.length}`);

      // 2. Récupérer les demandes acceptées pour cet employé
      const { DemandeService } = await import('../services/DemandeService');
      const allDemandes = await DemandeService.getDemandesByEmploye(employeId, userEmail);

      // 🔍 LOGIQUE FILTRE STRICTE:
      // - Inclure SEULEMENT les demandes de l'employé ET qui sont 'Acceptee'
      const userDemandes = allDemandes.filter(d =>
        (d.EmployeId === employeId || (d.EmployeEmail && d.EmployeEmail.toLowerCase() === userEmail.toLowerCase()))
      );

      console.log(`[useUserFormations] 📄 Total user demands: ${userDemandes.length}`);

      const acceptedDemandes = userDemandes.filter(d => d.Status === 'Acceptee');

      // Diagnostic: loguer les demandes refusées pour vérification
      const rejectedDemandes = userDemandes.filter(d => d.Status === 'Rejetee');
      if (rejectedDemandes.length > 0) {
        console.log(`[useUserFormations] ℹ️ ${rejectedDemandes.length} demande(s) refusée(s) détectée(s) pour cet utilisateur - non affichées dans "Mes Formations"`);
      }

      const approvedFormationIds = acceptedDemandes
        .map(d => d.FormationId)
        .filter(id => id !== undefined && id > 0);

      console.log(`[useUserFormations] ✅ ${acceptedDemandes.length} demande(s) acceptée(s) trouvée(s). IDs formations: ${approvedFormationIds.join(',')}`);

      // 3. Récupérer TOUTES les sessions pour voir s'il y en a pour ces formations approuvées
      const allSessions = await SessionService.getAllSessions();
      console.log(`[useUserFormations] 🔍 Checking ${allSessions.length} sessions against ${acceptedDemandes.length} accepted demands`);

      const approvedSessions = allSessions.filter(s => {
        // Match par ID ou par Titre (fallback si ID manquant)
        const matchesFormation = acceptedDemandes.some(d =>
          (d.FormationId !== undefined && d.FormationId > 0 && d.FormationId === s.FormationId) ||
          (d.FormationTitre && s.FormationTitre && d.FormationTitre.toLowerCase().trim() === s.FormationTitre.toLowerCase().trim())
        );

        if (!matchesFormation) return false;

        const statut = (s.Statut || '').toLowerCase();
        const isCorrectStatut =
          statut.includes('planifi') ||
          statut.includes('confirm') ||
          statut.includes('programm') ||
          statut.includes('en cours') ||
          statut.includes('accept');

        const hasFormateur = (s.FormateurId && s.FormateurId > 0) || (s.FormateurNom && s.FormateurNom.length > 1 && s.FormateurNom !== 'Non assigné');
        const notEnrolled = !enrolledSessions.some(es => es.Id === s.Id);

        if (!isCorrectStatut) console.log(`[useUserFormations] ⚠️ Session ${s.Id} matches but wrong status: ${s.Statut}`);
        if (isCorrectStatut && !hasFormateur) console.log(`[useUserFormations] ⚠️ Session ${s.Id} matches but no trainer assigned (FormateurNom: ${s.FormateurNom}).`);

        return isCorrectStatut && hasFormateur && notEnrolled;
      });

      console.log(`[useUserFormations] ✨ Final count: ${enrolledSessions.length} enrolled + ${approvedSessions.length} approved = ${enrolledSessions.length + approvedSessions.length}`);

      // Fusionner les sessions (déjà inscrit + approuvées mais pas encore inscrit)
      const totalSessions = [...enrolledSessions, ...approvedSessions];
      console.log(`[useUserFormations] 📦 totalSessions raw:`, totalSessions);

      // 4. Récupérer les évaluations réelles pour cet employé
      const { FormatorService } = await import('../services/FormatorService');
      const evaluations = await FormatorService.getEmployeeEvaluations(employeId);

      const programmees = totalSessions
        .filter((s: ISession) => {
          const stat = s.Statut || '';
          return stat !== 'Terminée' && stat !== 'Complétée' && stat !== 'Annulée' && stat !== 'Refusée';
        })
        .map((s: ISession) => ({
          Id: s.Id || 0,
          Title: s.FormationTitre || s.Title,
          DateDebut: s.DateDebut,
          DateFin: s.DateFin,
          HeureDebut: s.HeureDebut,
          HeureFin: s.HeureFin,
          Progression: (() => {
            const stat = (s.Statut || '').toLowerCase();
            if (stat.includes('confirm')) return 25;
            if (stat.includes('en cours') || stat.includes('progr')) return 50;
            if (stat.includes('éval')) return 80;
            if (stat.includes('termin') || stat.includes('clôtur') || stat.includes('fini') || stat.includes('complet')) return 100;
            return 10; // Inscrit/Planifié par défaut
          })(),
          Formateur: s.FormateurNom,
          Salle: s.Salle,
          Statut: s.Statut
        }));

      const terminees = totalSessions
        .filter((s: ISession) => s.Statut === 'Terminée' || s.Statut === 'Complétée')
        .map((s: ISession) => {
          // Trouver l'évaluation correspondante pour cette session
          const evalItem = evaluations.find(e => e.SessionId === s.Id);
          
          return {
            Id: s.Id || 0,
            Title: s.FormationTitre || s.Title,
            DateFin: s.DateFin,
            Note: evalItem ? evalItem.OverallScore : s.ParticipantEvaluation,
            ComprehensionScore: evalItem ? evalItem.ComprehensionScore : undefined,
            SkillAcquisitionScore: evalItem ? evalItem.SkillAcquisitionScore : undefined,
            ParticipationScore: evalItem ? evalItem.ParticipationScore : undefined,
            Feedback: evalItem ? evalItem.Feedback : s.ParticipantFeedback,
            CertificatObtenu: evalItem ? (evalItem.OverallScore >= 14) : false
          };
        });

      const certData = await CertificatService.getCertificatsByEmploye(employeId, userEmail, employe.Title);
      const mappedCertificats = certData.map((c: ICertificat) => ({
        Id: c.Id || 0,
        Title: c.Title,
        DateObtention: c.DateObtention,
        Organisme: c.OrganismeEmetteur,
        Statut: c.Statut
      }));

      setFormationsProgrammees(programmees);
      setFormationsTerminees(terminees);
      setCertificats(mappedCertificats);
      setError(null);
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : String(err);
      console.error('❌ [useUserFormations] Error fetching user formations:', errorMsg);
      setError('Impossible de charger vos formations');
    } finally {
      setLoading(false);
    }
  };

  const refresh = () => {
    if (initialized && userEmail) {
      void fetchData();
    }
  };

  useEffect(() => {
    void fetchData();
  }, [initialized, userEmail]);

  return { formationsProgrammees, formationsTerminees, certificats, loading, error, refresh };
}
