import { WebPartContext } from '@microsoft/sp-webpart-base';
import { PnPService } from './PnPService';
import { formatDateForSharePoint } from './SessionService';
import { MSGraphService } from './MSGraphService';
import PowerAutomateIntegrationService from './PowerAutomateIntegrationService';

export class BackendInitializer {
  private static initialized: boolean = false;

  private static readonly LISTS_SCHEMA = [
    {
      name: 'CatalogueFormations',
      description: 'Catalogue des formations disponibles',
      fields: [
        { name: 'Code', type: 'text' },
        { name: 'Description', type: 'multiline' },
        { name: 'Domaine', type: 'choice', options: ['IT', 'Management', 'Finance', 'Sales', 'Technique', 'Soft Skills'] },
        { name: 'DureeJours', type: 'number' },
        { name: 'Niveau', type: 'choice', options: ['Beginner', 'Intermediate', 'Advanced', 'Expert', 'Débutant', 'Avancé'] },
        { name: 'Prix', type: 'number' },
        { name: 'PlacesDisponibles', type: 'number' },
        { name: 'Actif', type: 'boolean' },
        { name: 'Prerequis', type: 'multiline' },
        { name: 'Objectifs', type: 'multiline' },
        { name: 'Programme', type: 'multiline' },
        { name: 'MotifRejet', type: 'multiline' }
      ]
    },
    {
      name: 'Employes',
      description: 'Profils des employés',
      fields: [
        { name: 'Email', type: 'text', required: true },
        { name: 'EmployeeNumber', type: 'text' },
        { name: 'DepartementId', type: 'number' },
        { name: 'Departement', type: 'choice', options: ['RH', 'IT', 'Finance', 'Ventes', 'Marketing', 'Opérations'] }, // Retained for compatibility
        { name: 'ManagerId', type: 'number' },
        { name: 'StartDate', type: 'datetime' },
        { name: 'JobTitle', type: 'text' },
        { name: 'Actif', type: 'boolean' },
        { name: 'HashedPassword', type: 'text' },
        { name: 'Photo', type: 'text' },
        { name: 'Phone', type: 'text' },
        { name: 'BudgetAnnuel', type: 'number' }, // Retained for compatibility
        { name: 'BudgetConsomme', type: 'number' }, // Retained for compatibility
        { name: 'BudgetRecompense', type: 'number' }, // Virtual Wallet (Expert)
        { name: 'Role', type: 'choice', options: ['Employe', 'Manager', 'RH', 'Formateur', 'Admin'] },
        { name: 'IsFormateur', type: 'boolean' }, // Retained for compatibility
        { name: 'CVUrl', type: 'url' },
        { name: 'LinkedIn', type: 'text' },
        { name: 'ProfilResume', type: 'multiline' },
        { name: 'Experiences', type: 'multiline' },
        { name: 'Formations', type: 'multiline' },
        { name: 'Projets', type: 'multiline' },
        { name: 'Langues', type: 'multiline' }
      ]
    },
    {
      name: 'DemandesFormation',
      description: 'Suivi des demandes de formation avec historique complet',
      fields: [
        { name: 'EmployeId', type: 'number' },
        { name: 'EmployeEmail', type: 'text' },
        { name: 'EmployeNom', type: 'text' },
        { name: 'ManagerId', type: 'number' },
        { name: 'ManagerNom', type: 'text' },
        { name: 'ManagerEmail', type: 'text' },
        { name: 'FormationId', type: 'number' },
        { name: 'FormationTitre', type: 'text' },
        { name: 'DateDebut', type: 'datetime' },
        { name: 'DateSouhaitee', type: 'datetime' },
        { name: 'Justification', type: 'multiline' },
        { name: 'Statut', type: 'choice', options: ['Soumise', 'En attente Manager', 'En attente RH', 'Validée RH', 'Refusée', 'Annulée'] },
        { name: 'StatusApp', type: 'text' }, // Champ technique de secours (Text)
        { name: 'Priorite', type: 'choice', options: ['Basse', 'Normale', 'Haute', 'Critique'] },
        { name: 'DateSoumission', type: 'datetime' },
        { name: 'BudgetDemande', type: 'number' },
        { name: 'ManagerComment', type: 'multiline' },
        { name: 'ManagerApprovalDate', type: 'datetime' },
        { name: 'RHComment', type: 'multiline' },
        { name: 'RHApprovalDate', type: 'datetime' },
        { name: 'RejectionReason', type: 'multiline' },
        { name: 'RejectionDate', type: 'datetime' },
        { name: 'ApprovedBy', type: 'text' },
        { name: 'Projet', type: 'text' },
        { name: 'Departement', type: 'text' },
        { name: 'FormationLookup', type: 'lookup', lookupList: 'CatalogueFormations', lookupField: 'Title' },
        { name: 'EmployeLookup', type: 'lookup', lookupList: 'Employes', lookupField: 'Title' },
        { name: 'ManagerLookup', type: 'lookup', lookupList: 'Employes', lookupField: 'Title' }
      ]
    },
    {
      name: 'Sessions',
      description: 'Sessions de formations',
      fields: [
        { name: 'FormationId', type: 'number', required: true },
        { name: 'FormationTitre', type: 'text' },
        { name: 'FormateurId', type: 'number' },
        { name: 'FormateurNom', type: 'text' },
        { name: 'TrainerId', type: 'number' }, // Fallback PnP
        { name: 'DateDebut', type: 'datetime' },
        { name: 'DateFin', type: 'datetime' },
        { name: 'SessionStartDate', type: 'datetime' }, // Fallback PnP
        { name: 'SessionEndDate', type: 'datetime' }, // Fallback PnP
        { name: 'HeureDebut', type: 'text' },
        { name: 'HeureFin', type: 'text' },
        { name: 'PlacesMax', type: 'number' },
        { name: 'MaxParticipants', type: 'number' }, // Fallback PnP
        { name: 'PlacesOccupees', type: 'number' },
        { name: 'Statut', type: 'choice', options: ['Programmée', 'Confirmée', 'Annulée', 'Terminée', 'Scheduled', 'In Progress', 'Completed', 'Cancelled'] },
        { name: 'Status', type: 'choice', options: ['Scheduled', 'In Progress', 'Completed', 'Cancelled'] }, // Fallback PnP
        { name: 'Salle', type: 'text' },
        { name: 'Lieu', type: 'text' },
        { name: 'Location', type: 'text' } // Fallback PnP
      ]
    },
    {
      name: 'SessionParticipants',
      description: 'Participants aux sessions',
      fields: [
        { name: 'EmployeId', type: 'number', required: true },
        { name: 'SessionId', type: 'number', required: true },
        { name: 'EnrollmentDate', type: 'datetime' },
        { name: 'Status', type: 'choice', options: ['Enrolled', 'Attended', 'Completed', 'Cancelled', 'NoShow'] },
        { name: 'AttendanceHours', type: 'number' },
        { name: 'EvaluationScore', type: 'number' },
        { name: 'EvaluationComments', type: 'multiline' },
        { name: 'CertificateEarned', type: 'boolean' },
        { name: 'CompletionDate', type: 'datetime' }
      ]
    },
    {
      name: 'Departements',
      description: 'Départements de l\'organisation',
      fields: [
        { name: 'Manager', type: 'number' },
        { name: 'BudgetFormationAnnuel', type: 'number' },
        { name: 'BudgetConsomme', type: 'number' },
        { name: 'Description', type: 'multiline' },
        { name: 'Actif', type: 'boolean' },
        { name: 'DateCreation', type: 'datetime' }
      ]
    },
    {
      name: 'Competences',
      description: 'Référentiel des compétences',
      fields: [
        { name: 'Description', type: 'multiline' },
        { name: 'Category', type: 'choice', options: ['Technical', 'Soft', 'Management'] },
        { name: 'RequiredLevel', type: 'number' },
        { name: 'AssessmentMethod', type: 'text' },
        { name: 'IsActive', type: 'boolean' }
      ]
    },
    {
      name: 'Certifications',
      description: 'Gestion des certificats',
      fields: [
        { name: 'EmployeId', type: 'number', required: true },
        { name: 'FormationId', type: 'number' },
        { name: 'FormationTitle', type: 'text' },
        { name: 'EmployeNom', type: 'text' },
        { name: 'EmployeEmail', type: 'text' },
        { name: 'IssueDate', type: 'datetime' },
        { name: 'ExpiryDate', type: 'datetime' },
        { name: 'DateObtention', type: 'datetime' },
        { name: 'DateExpiration', type: 'datetime' },
        { name: 'CertificateFile', type: 'text' },
        { name: 'LienCertificat', type: 'text' },
        { name: 'CertificateNumber', type: 'text' },
        { name: 'NumeroCertificat', type: 'text' },
        { name: 'ConfianceIA', type: 'number' },
        { name: 'Verifie', type: 'boolean' },
        { name: 'Competences', type: 'multiline' },
        { name: 'ApercuCertificat', type: 'image' },
        { name: 'Statut', type: 'choice', options: ['Approuve', 'Expire', 'Rejete', 'En_Attente_Validation', 'Issued'] },
        { name: 'Status', type: 'choice', options: ['Issued', 'Expired', 'Renewed'] }
      ]
    },
    {
      name: 'Avancements',
      description: 'Évolution professionnelle',
      fields: [
        { name: 'EmployeId', type: 'number', required: true },
        { name: 'PreviousTitle', type: 'text' },
        { name: 'NewTitle', type: 'text' },
        { name: 'AdvancementDate', type: 'datetime', required: true },
        { name: 'TrainingCompleted', type: 'number' },
        { name: 'Reason', type: 'multiline' },
        { name: 'TrainerApproved', type: 'boolean' }
      ]
    },
    {
      name: 'EmployeeCompetencies',
      description: 'Compétences par employé',
      fields: [
        { name: 'EmployeId', type: 'number', required: true },
        { name: 'CompetencyId', type: 'number', required: true },
        { name: 'CurrentLevel', type: 'number' },
        { name: 'TargetLevel', type: 'number' },
        { name: 'LastAssessmentDate', type: 'datetime' },
        { name: 'NextReviewDate', type: 'datetime' }
      ]
    },
    {
      name: 'Equipes',
      description: 'Équipes de projets',
      fields: [
        { name: 'DepartmentId', type: 'lookup', lookupList: 'Departements', lookupField: 'Title' },
        { name: 'ManagerId', type: 'lookup', lookupList: 'Employes', lookupField: 'Title' },
        { name: 'Members', type: 'multiline' },
        { name: 'BudgetEquipe', type: 'number' },
        { name: 'BudgetConsomme', type: 'number' },
        { name: 'ObjectifsAnnuel', type: 'multiline' },
        { name: 'DateCreation', type: 'datetime' },
        { name: 'Actif', type: 'boolean' }
      ]
    },
    {
      name: 'PostesTravail',
      description: 'Postes de travail',
      fields: [
        { name: 'Description', type: 'multiline' },
        { name: 'DepartmentId', type: 'number' },
        { name: 'Niveau', type: 'choice', options: ['Junior', 'Senior', 'Lead', 'Manager'] },
        { name: 'SkillsRequis', type: 'multiline' },
        { name: 'Salaire', type: 'text' },
        { name: 'DateCreation', type: 'datetime' }
      ]
    },
    {
      name: 'BudgetsFormation',
      description: 'Budgets de formation',
      fields: [
        { name: 'DepartmentId', type: 'number', required: true },
        { name: 'AnnualBudget', type: 'number', required: true },
        { name: 'Spent', type: 'number' },
        { name: 'Forecast', type: 'number' },
        { name: 'FiscalYear', type: 'number' },
        { name: 'AlertThreshold', type: 'number' },
        { name: 'DepartmentLookup', type: 'lookup', lookupList: 'Departements', lookupField: 'Title' }
      ]
    },
    {
      name: 'FacturesFournisseurs',
      description: 'Factures de fournisseurs',
      fields: [
        { name: 'NumeroFacture', type: 'text', required: true },
        { name: 'Fournisseur', type: 'text', required: true },
        { name: 'Amount', type: 'number', required: true },
        { name: 'Sessions', type: 'multiline' },
        { name: 'DateFacturation', type: 'datetime' },
        { name: 'DatePaiement', type: 'datetime' },
        { name: 'Statut', type: 'choice', options: ['New', 'Validated', 'Paid', 'Disputed'] },
        { name: 'Justificatif', type: 'text' }
      ]
    },
    {
      name: 'ConfigurationListes',
      description: 'Configuration et paramètres',
      fields: [
        { name: 'ConfigKey', type: 'text', required: true },
        { name: 'ConfigValue', type: 'text', required: true },
        { name: 'Category', type: 'choice', options: ['Budget', 'Workflow', 'Email', 'UI'] },
        { name: 'Description', type: 'multiline' },
        { name: 'LastModified', type: 'datetime' },
        { name: 'ModifiedBy', type: 'text' }
      ]
    },
    {
      name: 'Ressources',
      description: 'Matériels et ressources pédagogiques',
      fields: [
        { name: 'Title', type: 'text', required: true },
        { name: 'FormationId', type: 'number' },
        { name: 'Category', type: 'choice', options: ['PDF', 'Video', 'Link', 'Document'] },
        { name: 'ResourceType', type: 'text' },
        { name: 'FileUrl', type: 'text' },
        { name: 'ResourcePath', type: 'text' },
        { name: 'ResourceSize', type: 'text' },
        { name: 'CreatedDate', type: 'datetime' },
        { name: 'Description', type: 'multiline' }
      ]
    },
    {
      name: 'Evaluations',
      description: 'Évaluations des stagiaires',
      fields: [
        { name: 'SessionId', type: 'number', required: true },
        { name: 'EmployeId', type: 'number', required: true },
        { name: 'FormateurId', type: 'number' },
        { name: 'DateEvaluation', type: 'datetime' },
        { name: 'ComprehensionScore', type: 'number' },
        { name: 'SkillAcquisitionScore', type: 'number' },
        { name: 'ParticipationScore', type: 'number' },
        { name: 'OverallScore', type: 'number' },
        { name: 'Feedback', type: 'multiline' },
        { name: 'Strengths', type: 'multiline' },
        { name: 'Improvements', type: 'multiline' }
      ]
    },
    {
      name: 'SessionFeedback',
      description: 'Feedback global sur la session (Formateur)',
      fields: [
        { name: 'SessionId', type: 'number', required: true },
        { name: 'FormateurId', type: 'number', required: true },
        { name: 'DateFeedback', type: 'datetime' },
        { name: 'MoyenneComprehension', type: 'number' },
        { name: 'MoyenneEngagement', type: 'number' },
        { name: 'DifficultyLevel', type: 'text' },
        { name: 'TempsAdjustment', type: 'text' },
        { name: 'MaterialQuality', type: 'text' },
        { name: 'ParticipantFeedback', type: 'multiline' }
      ]
    },
    {
      name: 'Talent9Box',
      description: 'Matrice des talents (Performance vs Potentiel)',
      fields: [
        { name: 'EmployeId', type: 'number', required: true },
        { name: 'Performance', type: 'number' }, // 1-3
        { name: 'Potential', type: 'number' },   // 1-3
        { name: 'FiscalYear', type: 'number' },
        { name: 'Notes', type: 'multiline' },
        { name: 'EmployeLookup', type: 'lookup', lookupList: 'Employes', lookupField: 'Title' }
      ]
    },
    {
      name: 'TalentMatrixCompetences',
      description: 'Matrice de compétences et gap analysis',
      fields: [
        { name: 'Competence', type: 'text', required: true },
        { name: 'NiveauRequisPoste', type: 'number' },
        { name: 'EmployesPresents', type: 'multiline' },
        { name: 'EmployesManquants', type: 'multiline' },
        { name: 'Gap', type: 'number' },
        { name: 'RecommandationsFormation', type: 'multiline' }
      ]
    },
    {
      name: 'CertificatsAssets',
      description: 'Stockage des fichiers de certificats',
      baseTemplate: 101,
      fields: []
    }
  ];

  /**
   * Initialise tout le backend (listes, champs, données de base)
   */
  public static async initialize(context: WebPartContext): Promise<InitializationResult> {
    if (this.initialized) {
      return { success: true, message: '✅ Backend déjà prêt' };
    }

    try {
      console.log('🚀 [BackendInitializer] Démarrage de la stabilisation...');
      
      // 1. Initialiser PnP (essentiel pour les appels suivants)
      await PnPService.init(context);

      // 1b. Initialiser les services d'infrastructure (Graph, Power Automate)
      MSGraphService.init(context);
      PowerAutomateIntegrationService.init();

      // 2. Création de l'infrastructure (Listes + Colonnes) - Mode Résilient (Non-Blocking)
      console.log('🏗️ [BackendInitializer] Syncing infrastructure non-blocking...');
      this.ensureInfrastructure()
        .then(async () => {
          console.log('💎 [BackendInitializer] Initializing Approbations workflow list...');
          const { ApprobationService } = await import('./ApprobationService');
          await ApprobationService.initializeList();

          console.log('🌱 [BackendInitializer] Check and Seed initial data...');
          return this.seedInitialData(context);
        })
        .catch(infraError => {
          console.warn('⚠️ [BackendInitializer] Semi-critical infra error:', infraError);
        });
 
       this.initialized = true;
       return {
         success: true,
         message: '✅ Infrastructure SkillFlow initialisée rapidement (Mode Résilient)'
       };
    } catch (error: any) {
      console.error('❌ [BackendInitializer] Échec critique:', error);
      return {
        success: false,
        message: `Échec: ${error.message || 'Erreur inconnue'}`,
        error
      };
    }
  }

  /**
   * Crée les listes et les champs si manquants
   */
  private static async ensureInfrastructure(): Promise<void> {
    for (const listDef of this.LISTS_SCHEMA) {
      console.log(`🔍 [BackendInitializer] Checking list: ${listDef.name}...`);
      const exists = await PnPService.listExists(listDef.name);
      
      if (!exists) {
        console.log(`✨ [BackendInitializer] Création de la liste/bibliothèque ${listDef.name}...`);
        await PnPService.createListIfNotExists(listDef.name, listDef.description, (listDef as any).baseTemplate);
      } else {
        console.log(`✅ [BackendInitializer] Liste ${listDef.name} existante. Vérification du schéma...`);
      }

      // Optimisation: Récupérer tous les champs de la liste en une seule fois
      const existingFields = await PnPService.getListFields(listDef.name);
      
      // Synchroniser les colonnes
      for (const field of listDef.fields) {
        try {
          if ((field as any).type === 'lookup') {
            await PnPService.addLookupFieldToList(
              listDef.name,
              field.name,
              (field as any).lookupList,
              (field as any).lookupField || 'Title',
              (field as any).required || false
            );
          } else {
            await PnPService.addFieldToList(
              listDef.name, 
              field.name, 
              (field as any).type, 
              (field as any).required || false, 
              (field as any).options,
              existingFields
            );
          }
        } catch (fieldError) {
          console.warn(`⚠️ Erreur sur le champ ${field.name} de ${listDef.name}:`, fieldError);
        }
      }

      // Petit délai pour soulager l'API SharePoint entre deux listes
      await new Promise(resolve => setTimeout(resolve, 200));
    }
    console.log('✅ [BackendInitializer] Infrastructure SharePoint synchronisée et optimisée.');
  }

  /**
   * Injecte des données de test pour éviter l'écran vide au premier run
   */
  private static async seedInitialData(context: WebPartContext): Promise<void> {
    // 1. Seed Employes (Le premier employé est l'utilisateur actuel)
    try {
      const empCount = await PnPService.getListItemCount('Employes');
      if (empCount === 0) {
        console.log('🌱 Seeding Employes...');
      const currentUser = context.pageContext.user;
      
      await PnPService.createListItem('Employes', {
        Title: currentUser.displayName,
        Email: currentUser.email,
        Departement: 'RH',
        BudgetAnnuel: 5000,
        BudgetConsomme: 0,
        Role: 'Admin', // L'utilisateur actuel devient Admin par défaut pour les tests
        Actif: true
      });

      // Ajout d'un Manager type
      await PnPService.createListItem('Employes', {
        Title: 'Jean Manager',
        Email: 'j.manager@' + currentUser.email.split('@')[1],
        Departement: 'IT',
        BudgetAnnuel: 8000,
        Role: 'Manager',
        Actif: true
      });

      // Ajout d'un Formateur type
      await PnPService.createListItem('Employes', {
        Title: 'Sophie Formateur',
        Email: 's.formateur@' + currentUser.email.split('@')[1],
        Departement: 'Formation',
        Role: 'Formateur',
        IsFormateur: true,
        Actif: true
      });
      }
    } catch (e) { console.error('Erreur seed Employes:', e); }

    // 2. Seed Catalogue
    try {
      const catCount = await PnPService.getListItemCount('CatalogueFormations');
      if (catCount === 0) {
        console.log('🌱 Seeding Catalogue...');
      const formations = [
        { Title: 'React Expert 2024', Domaine: 'Technique', Niveau: 'Avancé', Prix: 1500, Description: 'Maîtrisez les hooks et le state management.', Actif: true },
        { Title: 'Management Agile', Domaine: 'Management', Niveau: 'Intermédiaire', Prix: 1200, Description: 'Devenir un leader serviteur.', Actif: true },
        { Title: 'Communication Non-Violente', Domaine: 'Soft Skills', Niveau: 'Débutant', Prix: 800, Description: 'Améliorer les relations d\'équipe.', Actif: true },
        { Title: 'Azure Cloud Architecture', Domaine: 'Technique', Niveau: 'Expert', Prix: 2500, Description: 'Conception de solutions cloud complexes.', Actif: true }
      ];

      for (const f of formations) {
        await PnPService.createListItem('CatalogueFormations', f);
      }
      }
    } catch (e) { console.error('Erreur seed Catalogue:', e); }

    // 3. Seed Equipes (Pour voir des données dans Manager Portal)
    try {
      const equipeCount = await PnPService.getListItemCount('Equipes');
      if (equipeCount === 0) {
        console.log('🌱 [BackendInitializer] Seeding Equipes...');
      const currentUser = context.pageContext.user;
      const meAsEmployee = await PnPService.queryList('Employes', { filter: `Email eq '${currentUser.email}'` });
      const myId = meAsEmployee.length > 0 ? meAsEmployee[0].Id : 1;

        await PnPService.createListItem('Equipes', {
          Title: 'Équipe Innovation & Digitale',
          DepartmentId: 1,
          ManagerId: myId,
          Actif: true
        });
      }
    } catch (e) {
      console.error('Erreur seed Equipes (ignorée) :', e);
    }

    // 4. Seed Budgets (Pour voir des données dans RH Portal)
    try {
      const budgetCount = await PnPService.getListItemCount('BudgetsFormation');
      if (budgetCount === 0) {
        console.log('🌱 [BackendInitializer] Seeding Budgets...');
      await PnPService.createListItem('BudgetsFormation', {
        DepartmentId: 1,
        AnnualBudget: 50000,
        Spent: 12500,
          Forecast: 15000,
          FiscalYear: 2024
        });
      }
    } catch (e) { console.error('Erreur seed Budgets:', e); }

    // 5. Seed Sessions assignées (Pour voir des données dans Formateur Portal)
    try {
      const sessCount = await PnPService.getListItemCount('Sessions');
      if (sessCount === 0) {
        console.log('🌱 [BackendInitializer] Seeding Sessions...');
      const currentUser = context.pageContext.user;
      const meAsEmployee = await PnPService.queryList('Employes', { filter: `Email eq '${currentUser.email}'` });
      const myId = meAsEmployee.length > 0 ? meAsEmployee[0].Id : 1;

      await PnPService.createListItem('Sessions', {
        Title: 'S-REACT-2024-001',
        FormationId: 1,
        FormationTitre: 'React Expert 2024',
        FormateurId: myId, // On s'assigne comme formateur
        TrainerId: myId,
        DateDebut: formatDateForSharePoint(new Date().toISOString()),
        SessionStartDate: formatDateForSharePoint(new Date().toISOString()),
        PlacesMax: 15,
        MaxParticipants: 15,
        Statut: 'Scheduled',
          Status: 'Scheduled'
        });
      }
    } catch (e) { console.error('Erreur seed Sessions:', e); }

    // 6. Seed Ressources (Pour Formateur Portal)
    try {
      const resCount = await PnPService.getListItemCount('Ressources');
      if (resCount === 0) {
        console.log('🌱 [BackendInitializer] Seeding Ressources...');
      await PnPService.createListItem('Ressources', {
        Title: 'Guide React Expert PDF',
        Category: 'PDF',
          FileUrl: 'https://example.com/guide-react.pdf',
          Description: 'Manuel complet du stagiaire'
        });
      }
    } catch (e) { console.error('Erreur seed Ressources:', e); }

    // 7. Seed Évaluations initiales
    try {
      const evalCount = await PnPService.getListItemCount('Evaluations');
      if (evalCount === 0) {
        const spUser = context.pageContext.user;
      const meAsEmployee = await PnPService.queryList('Employes', { filter: `Email eq '${spUser.email}'` });
      const myId = meAsEmployee.length > 0 ? meAsEmployee[0].Id : 1;

      console.log('🌱 [BackendInitializer] Seeding Evaluations...');
      await PnPService.createListItem('Evaluations', {
        SessionId: 1,
        EmployeId: 1,
        FormateurId: myId,
        ComprehensionScore: 90,
        SkillAcquisitionScore: 85,
        ParticipationScore: 95,
          OverallScore: 90,
          Feedback: 'Excellent travail, très engagé.'
        });
      }
    } catch (e) { console.error('Erreur seed Evaluations:', e); }

    // 8. Seed Talent9Box (Pour la Matrice 9-Box)
    try {
      const talentCount = await PnPService.getListItemCount('Talent9Box');
      if (talentCount === 0) {
        console.log('🌱 [BackendInitializer] Seeding Talent9Box...');
        const currentUser = context.pageContext.user;
        const meAsEmployee = await PnPService.queryList('Employes', { filter: `Email eq '${currentUser.email}'` });
        const myId = meAsEmployee.length > 0 ? meAsEmployee[0].Id : 1;

        // On crée quelques talents fictifs pour le manager actuel
        const talents = [
          { EmployeId: myId, Performance: 3, Potential: 3, FiscalYear: 2024, Notes: 'Top Performer' },
          { EmployeId: 2, Performance: 2, Potential: 3, FiscalYear: 2024, Notes: 'High Potential' },
          { EmployeId: 3, Performance: 1, Potential: 2, FiscalYear: 2024, Notes: 'Needs Coaching' }
        ];

        for (const t of talents) {
          await PnPService.createListItem('Talent9Box', t);
        }
      }
    } catch (e) { console.error('Erreur seed Talent9Box:', e); }
  }
}

export interface InitializationResult {
  success: boolean;
  message: string;
  error?: any;
}

