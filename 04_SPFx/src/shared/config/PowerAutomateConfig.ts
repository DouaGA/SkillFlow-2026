/**
 * PowerAutomateConfig.ts
 * Configuration centralisée des workflows Power Automate
 * 
 * ⚠️ CRITICAL: Configurez ces valeurs AVANT le déploiement
 * - Récupérez les Flow IDs depuis Power Automate > My Flows > View Details
 * - Le Trigger URL se trouve dans le trigger HTTP
 * - Environment ID depuis https://admin.powerplatform.microsoft.com
 */

export const POWER_AUTOMATE_CONFIG = {
  // Environnement et tenant
  // Récupérez via: Get-AdminPowerAppEnvironment (PowerShell)
  environment: 'default-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx',
  tenantId: 'your-organization-id',

  // Workflows
  workflows: {
    W1_SESSION_NOTIFICATION: {
      id: 'YOUR_W1_ID_HERE',  // TODO: Remplacer par ID réel
      name: 'Session Created - Notify Formateur',
      url: 'https://prod-XXX.logic.azure.com/flows/shared_W1/triggers/manual/paths/invoke',  // TODO: Remplacer par vrai URL
      description: 'Déclenché quand une nouvelle session est créée',
      triggerEvent: 'FormatorService.createSession()',
      status: 'TODO'  // PENDING CONFIGURATION
    },
    W2_ATTENDANCE_REMINDER: {
      id: 'YOUR_W2_ID_HERE',  // TODO: Remplacer par ID réel
      name: 'Attendance Marked - Email to Absents',
      url: 'https://prod-XXX.logic.azure.com/flows/shared_W2/triggers/manual/paths/invoke',  // TODO: Remplacer par vrai URL
      description: 'Envoie un email aux participants absents',
      triggerEvent: 'FormatorService.markAttendance(status=Absent)',
      status: 'TODO'  // PENDING CONFIGURATION
    },
    W3_CERTIFICATE_GENERATION: {
      id: 'YOUR_W3_ID_HERE',  // TODO: Remplacer par ID réel
      name: 'Evaluation Complete - Generate Certificate',
      url: 'https://prod-XXX.logic.azure.com/flows/shared_W3/triggers/manual/paths/invoke',  // TODO: Remplacer par vrai URL
      description: 'Génère un certificat PDF si score >= 70',
      triggerEvent: 'FormatorService.saveEvaluation(score >= 70)',
      status: 'TODO'  // PENDING CONFIGURATION
    },
    W4_CERTIFICATE_EMAIL: {
      id: 'YOUR_W4_ID_HERE',  // TODO: Remplacer par ID réel
      name: 'Score >= 70 - Send Certificate by Email',
      url: 'https://prod-XXX.logic.azure.com/flows/shared_W4/triggers/manual/paths/invoke',  // TODO: Remplacer par vrai URL
      description: 'Envoie le certificat par email à l\'employé',
      triggerEvent: 'FormatorService.generateCertificates(certificateCreated)',
      status: 'TODO'  // PENDING CONFIGURATION
    }
  },

  // Options globales
  options: {
    timeout: 30000,  // ms
    retryAttempts: 3,
    retryDelay: 1000,  // ms
    logDetails: true,
    ignoreErrors: false  // Set true si vous voulez continuer même si workflows échouent
  },

  // Authentification (utilisé pour appels backend)
  auth: {
    tokenEndpoint: 'https://login.microsoftonline.com/{tenantId}/oauth2/v2.0/token',
    scopes: ['https://logic.azure.com/.default'],
    clientId: 'YOUR_CLIENT_ID',  // Récupérer depuis Azure AD
    clientSecret: 'YOUR_CLIENT_SECRET'  // ⚠️ À ne JAMAIS committer - utiliser Key Vault
  },

  // Email recipients
  emails: {
    adminEmail: 'admin@company.com',
    supportEmail: 'support@company.com',
    hrEmail: 'hr@company.com'
  }
};

/**
 * Helper: Obtenir l'URL du workflow
 */
export function getWorkflowUrl(workflowKey: keyof typeof POWER_AUTOMATE_CONFIG.workflows): string {
  const workflow = POWER_AUTOMATE_CONFIG.workflows[workflowKey];
  if (!workflow.url.includes('prod-XXX')) {
    return workflow.url;
  }
  throw new Error(`❌ Workflow URL not configured: ${workflowKey}`);
}

/**
 * Helper: Obtenir l'ID du workflow
 */
export function getWorkflowId(workflowKey: keyof typeof POWER_AUTOMATE_CONFIG.workflows): string {
  const workflow = POWER_AUTOMATE_CONFIG.workflows[workflowKey];
  if (workflow.id !== 'YOUR_W1_ID_HERE' && 
      workflow.id !== 'YOUR_W2_ID_HERE' &&
      workflow.id !== 'YOUR_W3_ID_HERE' &&
      workflow.id !== 'YOUR_W4_ID_HERE') {
    return workflow.id;
  }
  throw new Error(`❌ Workflow ID not configured: ${workflowKey}`);
}

/**
 * Helper: Vérifier que tous les workflows sont configurés
 */
export function validateConfiguration(): { valid: boolean; errors: string[] } {
  const errors: string[] = [];

  Object.entries(POWER_AUTOMATE_CONFIG.workflows).forEach(([key, workflow]) => {
    if (workflow.id.includes('YOUR_')) {
      errors.push(`❌ ${key}: ID not configured`);
    }
    if (workflow.url.includes('prod-XXX')) {
      errors.push(`❌ ${key}: URL not configured`);
    }
  });

  return {
    valid: errors.length === 0,
    errors
  };
}

/**
 * Helper: Afficher la configuration
 */
export function printConfiguration(): void {
  console.log('=== Power Automate Configuration ===');
  console.log('Environment:', POWER_AUTOMATE_CONFIG.environment);
  console.log('Tenant:', POWER_AUTOMATE_CONFIG.tenantId);
  console.log('\nWorkflows:');

  Object.entries(POWER_AUTOMATE_CONFIG.workflows).forEach(([key, workflow]) => {
    const isConfigured = !workflow.id.includes('YOUR_');
    const status = isConfigured ? '✅' : '❌';
    console.log(`  ${status} ${key}: ${workflow.name}`);
  });

  const validation = validateConfiguration();
  if (!validation.valid) {
    console.log('\n⚠️ Configuration Errors:');
    validation.errors.forEach(err => console.log(`  ${err}`));
  }
}

export default POWER_AUTOMATE_CONFIG;
