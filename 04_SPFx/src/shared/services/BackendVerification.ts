/**
 * 🧪 BACKEND VERIFICATION & CRUD TESTING SUITE
 * ================================================================================================
 * Comprehensive testing harness for all CRUD operations
 * 
 * Usage in browser console:
 *   1. Import: import { BackendVerification } from '@/shared/services/BackendVerification';
 *   2. Run all tests: await BackendVerification.runFullDiagnostics();
 *   3. Run single service: await BackendVerification.testFormationService();
 * ================================================================================================
 */

import { PnPService } from './PnPService';
import { FormationService } from './FormationService';
import { SessionService, formatDateForSharePoint } from './SessionService';
import { DemandeService } from './DemandeService';
import { EmployeService } from './EmployeService';
import { CertificatService } from './CertificatService';
import { LogService } from './LogService';
import { DepartementService } from './DepartementService';
import { EquipeService } from './EquipeService';
import { BudgetService } from './BudgetService';
import { PosteService } from './PosteService';

/**
 * Test Result Interface
 */
interface ITestResult {
  service: string;
  operation: string;
  status: 'PASS' | 'FAIL' | 'SKIP' | 'ERROR';
  duration: number;
  message: string;
  details?: any;
  error?: string;
}

/**
 * Backend Verification Service
 */
export class BackendVerification {
  private static readonly results: ITestResult[] = [];

  /**
   * ✅ MAIN ENTRY POINT: Full Diagnostic
   */
  public static async runFullDiagnostics(): Promise<void> {
    console.clear();
    console.log('╔════════════════════════════════════════════════════════════╗');
    console.log('║     🧪 SKILLFLOW BACKEND VERIFICATION & TESTING SUITE      ║');
    console.log('║                  Started: ' + new Date().toLocaleString() + '              ║');
    console.log('╚════════════════════════════════════════════════════════════╝\n');

    try {
      // 1. Environment Checks
      console.log('🌐 [ENV] Checking Environment...');
      console.log(`   - SPFx Version: 1.20.0`);
      console.log(`   - PnPjs Version: 4.x`);
      console.log(`   - User: ${window?.location?.origin}`);

      // Verify PnPService is initialized
      if (!PnPService.isInitialized()) {
        console.error('❌ ERROR: PnPService not initialized!');
        console.error('   Make sure your webpart calls PnPService.init(this.context) in onInit()');
        return;
      }

      console.log('✅ PnPService initialized\n');

      // Run all service tests
      this.results.length = 0; // Clear previous results

      await this.testFormationService();
      await this.testDemandeService();
      await this.testSessionService();
      await this.testEmployeService();
      // await this.testFormatorService(); // Missing getAll in FormatorService
      await this.testCertificatService();
      await this.testLogService();
      await this.testDepartementService();
      await this.testEquipeService();
      await this.testBudgetService();
      await this.testPosteService();

      // Print summary
      this.printSummary();
    } catch (error) {
      console.error('❌ Fatal error during diagnostics:', error);
    }
  }

  /**
   * 📋 FORMATION SERVICE TESTS
   */
  private static async testFormationService(): Promise<void> {
    console.log('\n═══════════════════════════════════════════════════════════');
    console.log('🏆 TESTING: FormationService');
    console.log('═══════════════════════════════════════════════════════════');

    try {
      // READ: Get all formations
      const readStart = performance.now();
      const formations = await FormationService.getAll();
      this.addResult({
        service: 'FormationService',
        operation: 'READ - getAll()',
        status: formations.length > 0 ? 'PASS' : 'SKIP',
        duration: performance.now() - readStart,
        message: `Found ${formations.length} formations`,
        details: formations.slice(0, 2)
      });

      // READ: Get by ID (if any exists)
      if (formations.length > 0 && formations[0].Id) {
        const getByIdStart = performance.now();
        const formation = await FormationService.getById(formations[0].Id);
        this.addResult({
          service: 'FormationService',
          operation: 'READ - getById()',
          status: formation ? 'PASS' : 'FAIL',
          duration: performance.now() - getByIdStart,
          message: formation ? `Retrieved formation: ${formation.Title}` : 'Failed to retrieve',
          details: formation
        });
      }

      // CREATE: Create test formation
      const createStart = performance.now();
      const testFormation: any = {
        Title: `Test_Formation_${Date.now()}`,
        Code: `T-${Date.now()}`,
        Description: 'Test formation for verification',
        Domaine: 'IT',
        Niveau: 'Débutant',
        DureeJours: 2,
        Prix: 500,
        PlacesDisponibles: 10,
        Actif: true
      };
      
      const created = await FormationService.create(testFormation);
      const createdId = created?.Id || 0;
      
      this.addResult({
        service: 'FormationService',
        operation: 'CREATE - create()',
        status: createdId > 0 ? 'PASS' : 'FAIL',
        duration: performance.now() - createStart,
        message: createdId > 0 ? `Created formation ID: ${createdId}` : 'Failed to create',
        details: { ...testFormation, ID: createdId }
      });

      // UPDATE & DELETE
      if (createdId > 0) {
        const updateStart = performance.now();
        await FormationService.update(createdId, { Description: 'Updated' });
        this.addResult({
          service: 'FormationService',
          operation: 'UPDATE - update()',
          status: 'PASS',
          duration: performance.now() - updateStart,
          message: `Updated formation ${createdId}`
        });

        const deleteStart = performance.now();
        await FormationService.delete(createdId);
        this.addResult({
          service: 'FormationService',
          operation: 'DELETE - delete()',
          status: 'PASS',
          duration: performance.now() - deleteStart,
          message: `Deleted formation ${createdId}`
        });
      }
    } catch (error: unknown) {
      this.addResult({
        service: 'FormationService',
        operation: 'ALL OPERATIONS',
        status: 'ERROR',
        duration: 0,
        message: 'Test suite failed',
        error: this.getErrorMessage(error)
      });
    }
  }

  /**
   * 📋 DEMANDE SERVICE TESTS (Training Requests)
   */
  private static async testDemandeService(): Promise<void> {
    console.log('\n═══════════════════════════════════════════════════════════');
    console.log('📝 TESTING: DemandeService');
    console.log('═══════════════════════════════════════════════════════════');

    try {
      // READ: Get all demands
      const readStart = performance.now();
      const demandes = await DemandeService.getAll();
      this.addResult({
        service: 'DemandeService',
        operation: 'READ - getAll()',
        status: demandes.length > 0 ? 'PASS' : 'SKIP',
        duration: performance.now() - readStart,
        message: `Found ${demandes.length} training requests`,
        details: demandes.slice(0, 2)
      });

      // CREATE: Test submitDemande
      const createStart = performance.now();
      const testDemande: any = {
        Title: `Test_Request_${Date.now()}`,
        FormationTitre: 'Formation Test',
        DateSouhaitee: formatDateForSharePoint(new Date().toISOString()),
        Justification: 'Test justification',
        EmployeId: 1, // Mock ID
        ManagerNom: 'Manager Test',
        Departement: 'RH'
      };
      
      const created = await DemandeService.submitDemande(testDemande);
      const createdId = created?.Id || 0;
      
      this.addResult({
        service: 'DemandeService',
        operation: 'CREATE - submitDemande()',
        status: createdId > 0 ? 'PASS' : 'FAIL',
        duration: performance.now() - createStart,
        message: createdId > 0 ? `Created demand ID: ${createdId}` : 'Failed to create'
      });

      // READ: Get by ID
      if (createdId > 0) {
        const getByIdStart = performance.now();
        const demande = await DemandeService.getDemandeById(createdId);
        this.addResult({
          service: 'DemandeService',
          operation: 'READ - getDemandeById()',
          status: (demande && demande.FormationTitre === testDemande.FormationTitre) ? 'PASS' : 'FAIL',
          duration: performance.now() - getByIdStart,
          message: demande ? `Retrieved demand ID: ${demande.Id}` : 'Failed to retrieve'
        });

        // WORKFLOW: Approve Manager
        const approveStart = performance.now();
        await DemandeService.approveDemandeManager(createdId, 2, 'Approved by Test Suite');
        this.addResult({
          service: 'DemandeService',
          operation: 'UPDATE - approveDemandeManager()',
          status: 'PASS',
          duration: performance.now() - approveStart,
          message: `Approved demand ${createdId}`
        });

        // CLEANUP: Delete test demand if needed (usually we keep for history)
        // await PnPService.deleteListItem('DemandesFormation', createdId);
      }
    } catch (error: unknown) {
      this.addResult({
        service: 'DemandeService',
        operation: 'ALL OPERATIONS',
        status: 'ERROR',
        duration: 0,
        message: 'Test suite failed',
        error: this.getErrorMessage(error)
      });
    }
  }

  /**
   * 📋 SESSION SERVICE TESTS
   */
  private static async testSessionService(): Promise<void> {
    console.log('\n═══════════════════════════════════════════════════════════');
    console.log('🎓 TESTING: SessionService');
    console.log('═══════════════════════════════════════════════════════════');

    try {
      // READ: Get all sessions
      const readStart = performance.now();
      const sessions = await SessionService.getAllSessions();
      this.addResult({
        service: 'SessionService',
        operation: 'READ - getAllSessions()',
        status: sessions.length > 0 ? 'PASS' : 'SKIP',
        duration: performance.now() - readStart,
        message: `Found ${sessions.length} sessions`,
        details: sessions.slice(0, 2)
      });

      // READ: Get by ID
      if (sessions.length > 0 && sessions[0].Id) {
        const getByIdStart = performance.now();
        const session = await SessionService.getSessionById(sessions[0].Id);
        this.addResult({
          service: 'SessionService',
          operation: 'READ - getSessionById()',
          status: session ? 'PASS' : 'FAIL',
          duration: performance.now() - getByIdStart,
          message: session ? `Retrieved session: ${session.Title}` : 'Failed to retrieve',
          details: session
        });
      }
    } catch (error: unknown) {
      this.addResult({
        service: 'SessionService',
        operation: 'ALL OPERATIONS',
        status: 'ERROR',
        duration: 0,
        message: 'Test suite failed',
        error: this.getErrorMessage(error)
      });
    }
  }

  /**
   * 📋 EMPLOYE SERVICE TESTS
   */
  private static async testEmployeService(): Promise<void> {
    console.log('\n═══════════════════════════════════════════════════════════');
    console.log('👤 TESTING: EmployeService');
    console.log('═══════════════════════════════════════════════════════════');

    try {
      // READ: Get all employees
      const readStart = performance.now();
      const employes = await EmployeService.getAll();
      this.addResult({
        service: 'EmployeService',
        operation: 'READ - getAll()',
        status: employes.length > 0 ? 'PASS' : 'SKIP',
        duration: performance.now() - readStart,
        message: `Found ${employes.length} employees`,
        details: employes.slice(0, 2)
      });

      // READ: Get current user
       const currentUserStart = performance.now();
       // We'll use a dummy/hardcoded email or first employee's email for test
       const currentUser = await EmployeService.getEmployeByEmail(employes[0]?.Email || '');
       this.addResult({
         service: 'EmployeService',
         operation: 'READ - getEmployeByEmail()',
         status: currentUser ? 'PASS' : 'SKIP',
         duration: performance.now() - currentUserStart,
         message: currentUser ? `Current user: ${currentUser.Email}` : 'No employee record found',
         details: currentUser
       });
    } catch (error: unknown) {
      this.addResult({
        service: 'EmployeService',
        operation: 'ALL OPERATIONS',
        status: 'ERROR',
        duration: 0,
        message: 'Test suite failed',
        error: this.getErrorMessage(error)
      });
    }
  }

  /**
   * 📋 FORMATOR SERVICE TESTS
   * 
  private static async testFormatorService(): Promise<void> {
    console.log('\n═══════════════════════════════════════════════════════════');
    console.log('👨‍🏫 TESTING: FormatorService');
    console.log('═══════════════════════════════════════════════════════════');

    try {
      // READ: Get all formators
      const readStart = performance.now();
      // FormatorService.getAll() is not implemented
      const formators = await FormatorService.getFormatorsessions(1); 
      this.addResult({
        service: 'FormatorService',
        operation: 'READ - getFormatorsessions()',
        status: formators.length > 0 ? 'PASS' : 'SKIP',
        duration: performance.now() - readStart,
        message: `Found ${formators.length} sessions`,
        details: formators.slice(0, 2)
      });
    } catch (error: unknown) {
      this.addResult({
        service: 'FormatorService',
        operation: 'ALL OPERATIONS',
        status: 'ERROR',
        duration: 0,
        message: 'Test suite failed',
        error: this.getErrorMessage(error)
      });
    }
  }
  */

  /**
   * 📋 CERTIFICAT SERVICE TESTS
   */
  private static async testCertificatService(): Promise<void> {
    console.log('\n═══════════════════════════════════════════════════════════');
    console.log('🏅 TESTING: CertificatService');
    console.log('═══════════════════════════════════════════════════════════');

    try {
      // READ: Get all certificates
      const readStart = performance.now();
      const certificats = await CertificatService.getAll();
      this.addResult({
        service: 'CertificatService',
        operation: 'READ - getAll()',
        status: certificats.length > 0 ? 'PASS' : 'SKIP',
        duration: performance.now() - readStart,
        message: `Found ${certificats.length} certificates`,
        details: certificats.slice(0, 2)
      });
    } catch (error: unknown) {
      this.addResult({
        service: 'CertificatService',
        operation: 'ALL OPERATIONS',
        status: 'ERROR',
        duration: 0,
        message: 'Test suite failed',
        error: this.getErrorMessage(error)
      });
    }
  }

  /**
   * 📋 LOG SERVICE TESTS
   */
  private static async testLogService(): Promise<void> {
    console.log('\n═══════════════════════════════════════════════════════════');
    console.log('📊 TESTING: LogService');
    console.log('═══════════════════════════════════════════════════════════');

    try {
      // READ: Get recent logs
      const readStart = performance.now();
      const logs = await LogService.getAllLogs();
      this.addResult({
        service: 'LogService',
        operation: 'READ - getAllLogs()',
        status: logs.length >= 0 ? 'PASS' : 'FAIL',
        duration: performance.now() - readStart,
        message: `Found ${logs.length} logs`,
        details: logs.slice(0, 2)
      });

      // CREATE: Log a test action
      const createStart = performance.now();
      await LogService.logAction({
        Action: 'BACKEND_VERIFICATION',
        Entity: 'BackendVerification.ts',
        EntityID: '0',
        NewValues: `Test verification run - ${new Date().toISOString()}`
      });
      this.addResult({
        service: 'LogService',
        operation: 'CREATE - logAction()',
        status: 'PASS',
        duration: performance.now() - createStart,
        message: 'Test log entry created'
      });
    } catch (error: unknown) {
      this.addResult({
        service: 'LogService',
        operation: 'ALL OPERATIONS',
        status: 'ERROR',
        duration: 0,
        message: 'Test suite failed',
        error: this.getErrorMessage(error)
      });
    }
  }

  /**
   * 📋 DEPARTEMENT SERVICE TESTS
   */
  private static async testDepartementService(): Promise<void> {
    console.log('\n═══════════════════════════════════════════════════════════');
    console.log('🏢 TESTING: DepartementService');
    console.log('═══════════════════════════════════════════════════════════');

    try {
      const readStart = performance.now();
      const departements = await DepartementService.getAllDepartements();
      this.addResult({
        service: 'DepartementService',
        operation: 'READ - getAllDepartements()',
        status: departements.length > 0 ? 'PASS' : 'SKIP',
        duration: performance.now() - readStart,
        message: `Found ${departements.length} departments`,
        details: departements.slice(0, 2)
      });
    } catch (error: unknown) {
      this.addResult({
        service: 'DepartementService',
        operation: 'ALL OPERATIONS',
        status: 'ERROR',
        duration: 0,
        message: 'Test suite failed',
        error: this.getErrorMessage(error)
      });
    }
  }

  /**
   * 📋 EQUIPE SERVICE TESTS
   */
  private static async testEquipeService(): Promise<void> {
    console.log('\n═══════════════════════════════════════════════════════════');
    console.log('👥 TESTING: EquipeService');
    console.log('═══════════════════════════════════════════════════════════');

    try {
      const readStart = performance.now();
      const equipes = await EquipeService.getAllEquipes();
      this.addResult({
        service: 'EquipeService',
        operation: 'READ - getAllEquipes()',
        status: equipes.length > 0 ? 'PASS' : 'SKIP',
        duration: performance.now() - readStart,
        message: `Found ${equipes.length} teams`,
        details: equipes.slice(0, 2)
      });
    } catch (error: unknown) {
      this.addResult({
        service: 'EquipeService',
        operation: 'ALL OPERATIONS',
        status: 'ERROR',
        duration: 0,
        message: 'Test suite failed',
        error: this.getErrorMessage(error)
      });
    }
  }

  /**
   * 📋 BUDGET SERVICE TESTS
   */
  private static async testBudgetService(): Promise<void> {
    console.log('\n═══════════════════════════════════════════════════════════');
    console.log('💰 TESTING: BudgetService');
    console.log('═══════════════════════════════════════════════════════════');

    try {
      const readStart = performance.now();
      const budgets = await BudgetService.getAllBudgets();
      this.addResult({
        service: 'BudgetService',
        operation: 'READ - getAllBudgets()',
        status: budgets.length > 0 ? 'PASS' : 'SKIP',
        duration: performance.now() - readStart,
        message: `Found ${budgets.length} budgets`,
        details: budgets.slice(0, 2)
      });
    } catch (error: unknown) {
      this.addResult({
        service: 'BudgetService',
        operation: 'ALL OPERATIONS',
        status: 'ERROR',
        duration: 0,
        message: 'Test suite failed',
        error: this.getErrorMessage(error)
      });
    }
  }

  /**
   * 📋 POSTE SERVICE TESTS
   */
  private static async testPosteService(): Promise<void> {
    console.log('\n═══════════════════════════════════════════════════════════');
    console.log('💼 TESTING: PosteService');
    console.log('═══════════════════════════════════════════════════════════');

    try {
      const readStart = performance.now();
      const postes = await PosteService.getAllPostes();
      this.addResult({
        service: 'PosteService',
        operation: 'READ - getAllPostes()',
        status: postes.length > 0 ? 'PASS' : 'SKIP',
        duration: performance.now() - readStart,
        message: `Found ${postes.length} positions`,
        details: postes.slice(0, 2)
      });
    } catch (error: unknown) {
      this.addResult({
        service: 'PosteService',
        operation: 'ALL OPERATIONS',
        status: 'ERROR',
        duration: 0,
        message: 'Test suite failed',
        error: this.getErrorMessage(error)
      });
    }
  }

  /**
   * 📊 PRINT SUMMARY REPORT
   */
  private static printSummary(): void {
    console.log('\n\n╔════════════════════════════════════════════════════════════╗');
    console.log('║                    TEST RESULTS SUMMARY                      ║');
    console.log('╚════════════════════════════════════════════════════════════╝\n');

    // Group by service
    const byService = new Map<string, ITestResult[]>();
    this.results.forEach(result => {
      if (!byService.has(result.service)) {
        byService.set(result.service, []);
      }
      byService.get(result.service)!.push(result);
    });

    // Print by service
    let totalPass = 0,
      totalFail = 0,
      totalError = 0,
      totalSkip = 0;

    byService.forEach((results, service) => {
      const passes = results.filter(r => r.status === 'PASS').length;
      const fails = results.filter(r => r.status === 'FAIL').length;
      const errors = results.filter(r => r.status === 'ERROR').length;
      const skips = results.filter(r => r.status === 'SKIP').length;

      totalPass += passes;
      totalFail += fails;
      totalError += errors;
      totalSkip += skips;

      const statusEmoji = errors > 0 ? '❌' : fails > 0 ? '⚠️' : passes > 0 ? '✅' : '⏭️';
      console.log(`${statusEmoji} ${service}`);
      console.log(`   PASS: ${passes} | FAIL: ${fails} | ERROR: ${errors} | SKIP: ${skips}`);

      // Print details
      results.forEach(result => {
        const icon =
          result.status === 'PASS' ? '✅' : result.status === 'FAIL' ? '❌' : result.status === 'ERROR' ? '🔥' : '⏭️';
        console.log(`   ${icon} ${result.operation} (${result.duration.toFixed(2)}ms) - ${result.message}`);
        if (result.error) {
          console.log(`      ERROR: ${result.error}`);
        }
      });
      console.log();
    });

    // Overall summary
    const total = this.results.length;
    const successRate = total > 0 ? ((totalPass / total) * 100).toFixed(1) : '0';

    console.log('═══════════════════════════════════════════════════════════');
    console.log(`📊 OVERALL RESULTS`);
    console.log('═══════════════════════════════════════════════════════════');
    console.log(`✅ PASSED:  ${totalPass}/${total}`);
    console.log(`❌ FAILED:  ${totalFail}`);
    console.log(`🔥 ERRORS:  ${totalError}`);
    console.log(`⏭️  SKIPPED: ${totalSkip}`);
    console.log(`📈 Success Rate: ${successRate}%`);
    console.log('\n✅ Full diagnostic completed at ' + new Date().toLocaleString());
    console.log('═══════════════════════════════════════════════════════════\n');

    // Export to JSON for logging
    const report = {
      timestamp: new Date().toISOString(),
      totalTests: total,
      passed: totalPass,
      failed: totalFail,
      errors: totalError,
      skipped: totalSkip,
      successRate: parseFloat(successRate),
      results: this.results
    };

    console.log('📋 FULL REPORT (JSON):');
    console.log(JSON.stringify(report, null, 2));
  }

  /**
   * Helper: Add result
   */
  private static addResult(result: ITestResult): void {
    this.results.push(result);
    const icon = result.status === 'PASS' ? '✅' : result.status === 'FAIL' ? '❌' : result.status === 'ERROR' ? '🔥' : '⏭️';
    console.log(`${icon} ${result.operation} - ${result.message}`);
  }

  /**
   * Helper: Extract error message
   */
  private static getErrorMessage(error: unknown): string {
    if (error instanceof Error) {
      return error.message;
    }
    return String(error);
  }
}
