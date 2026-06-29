import * as React from 'react';
import FormationsList from './FormationsList';
import CertificatsList from './CertificatsList';
import { useState, useContext } from 'react';
import { useUserFormations } from '@/shared/hooks';
import { Calendar, CheckCircle, Award, BookOpen, Wand2, ArrowLeft } from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { SessionService } from '../../../../shared/services/SessionService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import styles from './MesFormationsTab.module.scss';

interface IMesFormationsTabProps {
  userId: string;
}

const tabs = [
  { id: 'programmees', label: 'Programmées', icon: Calendar },
  { id: 'terminees', label: 'Terminées', icon: CheckCircle },
  { id: 'certificats', label: 'Certificats', icon: Award }
];

export default function MesFormationsTab({ userId: spUserId }: IMesFormationsTabProps): JSX.Element {
  const { userProfile, context: spContext } = useContext(SharePointContext);
  // Le hook useUserFormations attend un EMAIL (il fait getEmployeByEmail en interne)
  const effectiveEmail = userProfile?.Email || spContext?.pageContext?.user?.email || spUserId;
  
  const [activeTab, setActiveTab] = useState('programmees');
  const { formationsProgrammees, formationsTerminees, certificats, loading, error, refresh } = useUserFormations(effectiveEmail);
  const [generating, setGenerating] = useState(false);
  const { popView } = usePortalFlow();

  const handleGenerateTestData = async () => {
    if (!userProfile?.Email) {
      alert("❌ Email utilisateur non trouvé dans le profile SharePoint.");
      return;
    }
    try {
      setGenerating(true);
      
      let employe = await EmployeService.getEmployeByEmail(userProfile.Email);
      if (!employe?.Id) {
        console.log("Employé non trouvé. Création de l'employé...");
        // Auto-créer l'employé s'il n'existe pas dans la liste SharePoint
        const newEmp = await EmployeService.createEmploye({
          Title: userProfile.Title || 'Employé Test',
          Email: userProfile.Email,
          Departement: 'IT',
          Manager: '',
          Role: 'Développeur'
        } as any);
        employe = newEmp as any;
        if (!employe?.Id) throw new Error("Échec lors de la création de l'employé dans la liste");
      }

      // Initialiser les listes Sessions si nécessaire
      try { await SessionService.initializeLists(); } 
      catch (e) { console.log("Lists already initialized or error ignored"); }

      // 0. Récupérer ou créer des formations valides dans CatalogueFormations pour les Lookups
      const { FormationService } = await import('../../../../shared/services/FormationService');
      try { await FormationService.initializeList(); }
      catch (e) { console.log("CatalogueFormations list already initialized or error ignored"); }

      let formations = await FormationService.getAll(false);
      if (formations.length < 2) {
        console.log("Moins de 2 formations trouvées dans le catalogue. Création de formations de test...");
        await FormationService.create({
          Title: 'Architecture Frontend avec React & TypeScript',
          Code: 'REACT-2026',
          Description: 'Concevoir des applications web modernes et performantes avec React et TypeScript.',
          Domaine: 'Informatique',
          DureeJours: 3,
          Niveau: 'Avancé',
          Prix: 1200,
          PlacesDisponibles: 15,
          Actif: true
        });
        await FormationService.create({
          Title: 'Certification Scrum Master (PSM I)',
          Code: 'AGILE-2025',
          Description: 'Maîtriser les principes agiles et le rôle de Scrum Master pour guider vos équipes.',
          Domaine: 'Management',
          DureeJours: 2,
          Niveau: 'Intermédiaire',
          Prix: 800,
          PlacesDisponibles: 20,
          Actif: true
        });
        formations = await FormationService.getAll(false);
      }

      const f1 = formations[0];
      const f2 = formations[1] || formations[0];

      const f1Id = f1.Id || 1;
      const f1Title = f1.Title || 'Architecture Frontend avec React & TypeScript';
      const f2Id = f2.Id || 2;
      const f2Title = f2.Title || 'Certification Scrum Master (PSM I)';

      // 1. Session Programmée
      const s1 = await SessionService.createSession({
        Title: 'S-REACT-2026',
        FormationId: f1Id,
        FormationTitre: f1Title,
        FormateurId: employe.Id,
        FormateurNom: userProfile.Title || 'Marie Durant',
        DateDebut: new Date(Date.now() + 86400000 * 5).toISOString(),
        DateFin: new Date(Date.now() + 86400000 * 7).toISOString(),
        HeureDebut: '09:00',
        HeureFin: '17:00',
        Salle: 'Salle Tokyo - 3ème étage',
        PlacesMax: 15,
        PlacesOccupees: 0,
        Statut: 'Programmée', 
      });

      // 2. Session Terminée
      const s2 = await SessionService.createSession({
        Title: 'S-AGILE-2025',
        FormationId: f2Id,
        FormationTitre: f2Title,
        FormateurId: employe.Id,
        FormateurNom: userProfile.Title || 'Luc Martin',
        DateDebut: new Date(Date.now() - 86400000 * 20).toISOString(),
        DateFin: new Date(Date.now() - 86400000 * 18).toISOString(),
        HeureDebut: '09:00',
        HeureFin: '16:00',
        Salle: 'Teams (Virtuel)',
        PlacesMax: 20,
        PlacesOccupees: 0,
        Statut: 'Terminée', 
      });

      // Inscription
      if (s1?.Id) {
        await SessionService.enrollParticipant(s1.Id, employe.Id, userProfile.Title, userProfile.Email);
      }
      if (s2?.Id) {
        await SessionService.enrollParticipant(s2.Id, employe.Id, userProfile.Title, userProfile.Email);
      }

      // 3. Certificat pour la session terminée
      try {
         const { CertificatService } = await import('../../../../shared/services/CertificatService');
         await CertificatService.createAutomaticCertificat({
             Title: `Certificat ${f2Title}`,
             FormationTitle: f2Title,
             EmployeId: employe.Id,
             EmployeNom: userProfile.Title,
             EmployeEmail: userProfile.Email,
             OrganismeEmetteur: 'SkillFlow Academy',
             Competences: ['Scrum', 'Agile']
         });
      } catch (certErr) {
         console.warn("La liste Certificats n'est peut-être pas initialisée:", certErr);
      }

      refresh(); // REFRESH THE UI DATA
      alert("🎉 Données de test générées avec succès ! L'interface s'est mise à jour.");
    } catch (err) {
      console.error(err);
      alert("❌ Erreur lors de la génération: " + String(err));
    } finally {
      setGenerating(false);
    }
  };

  if (loading) {
    return <div className={styles.loading}>Chargement de vos formations...</div>;
  }

  if (error) {
    return (
      <div className={styles.error}>
        <p>{error}</p>
        <button className={styles.retryButton} onClick={() => window.location.reload()}>
          Réessayer
        </button>
      </div>
    );
  }

  return (
    <div className={styles.container}>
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
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 className={styles.title}><BookOpen size={24} style={{display: 'inline-block', marginRight: '8px'}} /> Mes Formations</h2>
        
        {/* BOUTON TEMPORAIRE DE DEBUG POUR PEUPLER LES DONNÉES */}
        <button 
          onClick={handleGenerateTestData}
          disabled={generating}
          style={{ background: '#f59e0b', color: 'white', padding: '8px 16px', borderRadius: '8px', border: 'none', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px', fontSize: '13px', fontWeight: 600 }}
        >
          <Wand2 size={16} />
          {generating ? "Génération..." : "Générer données de test"}
        </button>
      </div>

      <div className={styles.nav}>
        {tabs.map(tab => {
          const IconComponent = tab.icon;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`${styles.tabButton} ${activeTab === tab.id ? styles.active : ''}`}
            >
              <IconComponent size={18} style={{display: 'inline-block', marginRight: '6px'}} /> {tab.label}
            </button>
          );
        })}
      </div>

      <div>
        {activeTab === 'programmees' && (
          <FormationsList
            formations={formationsProgrammees}
            type="programmee"
            emptyMessage="Vous n'avez aucune formation programmée"
          />
        )}
        {activeTab === 'terminees' && (
          <FormationsList
            formations={formationsTerminees}
            type="terminee"
            emptyMessage="Vous n'avez pas encore terminé de formation"
          />
        )}
        {activeTab === 'certificats' && (
          <CertificatsList
            certificats={certificats}
            emptyMessage="Vous n'avez pas encore de certificats"
          />
        )}
      </div>
    </div>
  );
}
