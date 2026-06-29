import { useState, useEffect, useContext } from 'react';
import { SessionService, ISession } from '../../../../shared/services/SessionService';
import { CertificatService, ICertificat } from '../../../../shared/services/CertificatService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';

export interface FormationProgrammee {
  Id: number;
  Title: string;
  DateDebut: string;
  Progression: number;
  Formateur: string;
  Salle?: string;
  Statut: string;
}

export interface FormationTerminee {
  Id: number;
  Title: string;
  DateFin: string;
  Note?: number;
  CertificatObtenu: boolean;
}

export interface Certificat {
  Id: number;
  Title: string;
  DateObtention: string;
  Organisme: string;
  Statut: string;
}

export const useUserFormations = (userEmail: string) => {
  const [formationsProgrammees, setFormationsProgrammees] = useState<FormationProgrammee[]>([]);
  const [formationsTerminees, setFormationsTerminees] = useState<FormationTerminee[]>([]);
  const [certificats, setCertificats] = useState<Certificat[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const { initialized } = useContext(SharePointContext);

  useEffect(() => {
    const fetchData = async () => {
      if (!initialized || !userEmail) return;
      
      setLoading(true);
      try {
        console.log(`🔍 Fetching formations for user: ${userEmail}`);
        
        // 1. Trouver l'ID de l'employé à partir de son email
        const employe = await EmployeService.getEmployeByEmail(userEmail);
        if (!employe || !employe.Id) {
          console.warn('Employé non trouvé dans la liste SharePoint');
          setLoading(false);
          return;
        }

        const employeId = employe.Id;

        // 2. Récupérer les sessions du participant
        const sessions = await SessionService.getSessionsByParticipant(employeId);
        
        // Séparer les sessions programmées et terminées
        const programmees = sessions
          .filter((s: ISession) => s.Statut !== 'Terminée' && s.Statut !== 'Annulée')
          .map((s: ISession) => ({
            Id: s.Id || 0,
            Title: s.FormationTitre || s.Title,
            DateDebut: s.DateDebut,
            Progression: 0, // À calculer plus tard si possible
            Formateur: s.FormateurNom,
            Salle: s.Salle,
            Statut: s.Statut
          }));

        const terminees = sessions
          .filter((s: ISession) => s.Statut === 'Terminée')
          .map((s: ISession) => ({
            Id: s.Id || 0,
            Title: s.FormationTitre || s.Title,
            DateFin: s.DateFin,
            Note: 5, // Simulation
            CertificatObtenu: true
          }));

        // 3. Récupérer les certificats de l'employé
        const certData = await CertificatService.getCertificatsByEmploye(employeId);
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
        console.error('❌ Error fetching user formations:', err);
        setError("Impossible de charger vos formations. Vérifiez votre connexion.");
      } finally {
        setLoading(false);
      }
    };

    void fetchData();
  }, [initialized, userEmail]);

  return { formationsProgrammees, formationsTerminees, certificats, loading, error };
};
