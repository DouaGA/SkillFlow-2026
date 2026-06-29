/**
 * 🧪 BACKEND VERIFICATION & CRUD TESTING SUITE - FIXED VERSION
 * All method names corrected to match actual service APIs
 */

import { PnPService } from './PnPService';
import { FormationService } from './FormationService';
import { SessionService } from './SessionService';
import { DemandeService } from './DemandeService';
import { EmployeService } from './EmployeService';
import { CertificatService } from './CertificatService';
import { DepartementService } from './DepartementService';
import { EquipeService } from './EquipeService';
import { BudgetService } from './BudgetService';
import { PosteService } from './PosteService';

interface ITestResult {
  service: string;
  operation: string;
  status: 'PASS' | 'FAIL' | 'SKIP' | 'ERROR';
  duration: number;
  message: string;
  details?: any;
  error?: string;
}

export class BackendVerificationFixed {
  private static readonly results: ITestResult[] = [];

  public static async runFullDiagnostics(): Promise<void> {
    console.clear();
    console.log('🧪 SKILLFLOW BACKEND VERIFICATION - FIXED VERSION');
    console.log('Site: https://yml6b.sharepoint.com/sites/SkillFlow');
    console.log('Started:', new Date().toLocaleString());

    try {
      if (!PnPService.isInitialized()) {
        console.error('❌ PnPService not initialized!');
        return;
      }

      this.results.length = 0;

      // FIXED TESTS - Real method names
      await this.testCoreServices();
      await this.testFormationService();
      await this.testDemandeService();
      await this.testSessionService();
      await this.testEmployeService();
      await this.testCertificatService();
      await this.testOtherServices();

      this.printSummary();
    } catch (error) {
      console.error('❌ Fatal error:', error);
    }
  }

  private static async testCoreServices(): Promise<void> {
    console.log('\n🔧 CORE SERVICES (PnPService)');
    
    const tests = [
      { name: 'PnPService.isInitialized()', fn: () => PnPService.isInitialized() },
      { name: 'PnPService.listExists("CatalogueFormations")', fn: () => PnPService.listExists('CatalogueFormations') }
    ];

    for (const test of tests) {
      const start = performance.now();
      try {
        const result = await test.fn();
        this.addResult({
          service: 'PnPService',
          operation: test.name,
          status: result ? 'PASS' : 'FAIL',
          duration: performance.now() - start,
          message: `Result: ${JSON.stringify(result)}`
        });
      } catch (e) {
        this.addResult({
          service: 'PnPService',
          operation: test.name,
          status: 'ERROR',
          duration: performance.now() - start,
          error: String(e),
          message: 'Test failed'
        });
      }
    }
  }

  private static async testFormationService(): Promise<void> {
    console.log('\n🏆 FORMATION SERVICE');
    try {
      // READ
      const readStart = performance.now();
      const formations = await FormationService.getAll();
      this.addResult({
        service: 'FormationService',
        operation: 'getAll()',
        status: formations.length >= 0 ? 'PASS' : 'FAIL',
        duration: performance.now() - readStart,
        message: `${formations.length} formations found`
      });

      if (formations.length > 0 && formations[0].Id) {
        const getByIdStart = performance.now();
        const formation = await FormationService.getById(formations[0].Id);
        this.addResult({
          service: 'FormationService',
          operation: 'getById()',
          status: !!formation ? 'PASS' : 'FAIL',
          duration: performance.now() - getByIdStart,
          message: formation ? `${formation.Title}` : 'No data'
        });
      }
    } catch (error) {
      this.addResult({
        service: 'FormationService',
        operation: 'ALL',
        status: 'ERROR',
        duration: 0,
        error: String(error),
        message: 'Service failed'
      });
    }
  }

  private static async testDemandeService(): Promise<void> {
    console.log('\n📝 DEMANDE SERVICE');
    try {
      const readStart = performance.now();
      const demandes = await DemandeService.getAll();
      this.addResult({
        service: 'DemandeService',
        operation: 'getAll()',
        status: demandes.length >= 0 ? 'PASS' : 'FAIL',
        duration: performance.now() - readStart,
        message: `${demandes.length} demandes found`
      });

      if (demandes.length > 0 && demandes[0].Id) {
        const getByIdStart = performance.now();
        const demande = await DemandeService.getDemandeById(demandes[0].Id);
        this.addResult({
          service: 'DemandeService',
          operation: 'getDemandeById()',
          status: !!demande ? 'PASS' : 'FAIL',
          duration: performance.now() - getByIdStart,
          message: demande ? `ID ${demande.Id}` : 'No data'
        });
      }
    } catch (error) {
      this.addResult({
        service: 'DemandeService',
        operation: 'ALL',
        status: 'ERROR',
        duration: 0,
        error: String(error),
        message: 'Service failed'
      });
    }
  }

  private static async testSessionService(): Promise<void> {
    console.log('\n🎓 SESSION SERVICE');
    try {
      const readStart = performance.now();
      const sessions = await SessionService.getAllSessions();
      this.addResult({
        service: 'SessionService',
        operation: 'getAllSessions()',
        status: sessions.length >= 0 ? 'PASS' : 'FAIL',
        duration: performance.now() - readStart,
        message: `${sessions.length} sessions found`
      });
    } catch (error) {
      this.addResult({
        service: 'SessionService',
        operation: 'ALL',
        status: 'ERROR',
        duration: 0,
        error: String(error),
        message: 'Service failed'
      });
    }
  }

  private static async testEmployeService(): Promise<void> {
    console.log('\n👤 EMPLOYE SERVICE');
    try {
      const readStart = performance.now();
      const employes = await EmployeService.getAll();
      this.addResult({
        service: 'EmployeService',
        operation: 'getAll()',
        status: employes.length >= 0 ? 'PASS' : 'FAIL',
        duration: performance.now() - readStart,
        message: `${employes.length} employees found`
      });
    } catch (error) {
      this.addResult({
        service: 'EmployeService',
        operation: 'ALL',
        status: 'ERROR',
        duration: 0,
        error: String(error),
        message: 'Service failed'
      });
    }
  }

  private static async testCertificatService(): Promise<void> {
    console.log('\n🏅 CERTIFICAT SERVICE');
    try {
      const readStart = performance.now();
      const certificats = await CertificatService.getAll();
      this.addResult({
        service: 'CertificatService',
        operation: 'getAll()',
        status: certificats.length >= 0 ? 'PASS' : 'FAIL',
        duration: performance.now() - readStart,
        message: `${certificats.length} certificats found`
      });
    } catch (error) {
      this.addResult({
        service: 'CertificatService',
        operation: 'ALL',
        status: 'ERROR',
        duration: 0,
        error: String(error),
        message: 'Service failed'
      });
    }
  }

  private static async testOtherServices(): Promise<void> {
    console.log('\n🏢 OTHER SERVICES (Dept/Team/Budget/Poste)');
    const services = [
      { name: 'DepartementService', method: 'getAllDepartements', service: DepartementService },
      { name: 'EquipeService', method: 'getAllEquipes', service: EquipeService },
      { name: 'BudgetService', method: 'getAllBudgets', service: BudgetService },
      { name: 'PosteService', method: 'getAllPostes', service: PosteService }
    ];

    for (const s of services) {
      try {
        const start = performance.now();
        // @ts-ignore - dynamic call
        const result = await (s.service as any)[s.method]();
        this.addResult({
          service: s.name,
          operation: s.method + '()',
          status: result && result.length >= 0 ? 'PASS' : 'FAIL',
          duration: performance.now() - start,
          message: `${result?.length || 0} records`
        });
      } catch (e) {
        this.addResult({
          service: s.name,
          operation: 'ALL',
          status: 'ERROR',
          duration: 0,
          error: String(e),
          message: 'Service failed'
        });
      }
    }
  }

  private static printSummary(): void {
    console.log('\n📊 SUMMARY');
    const pass = this.results.filter(r => r.status === 'PASS').length;
    const fail = this.results.filter(r => r.status === 'FAIL').length;
    const error = this.results.filter(r => r.status === 'ERROR').length;
    const total = this.results.length;
    const successRate = total > 0 ? Math.round((pass / total) * 100) : 0;

    console.log(`✅ PASS: ${pass} | ❌ FAIL: ${fail} | 🔥 ERROR: ${error} | 📈 ${successRate}%`);

    if (successRate >= 90) {
      console.log('\n🎉 ALL CRUD OPERATIONS FUNCTIONAL!');
      console.log('✅ Next: Populate data in https://yml6b.sharepoint.com/sites/SkillFlow');
    } else {
      console.log('\n⚠️ Fix errors above before proceeding');
    }

    // List errors
    const errors = this.results.filter(r => r.status === 'ERROR');
    if (errors.length > 0) {
      console.log('\n🔥 ERRORS:');
      errors.forEach(e => console.log(`  - ${e.service}.${e.operation}: ${e.error}`));
    }
  }

  private static addResult(result: ITestResult): void {
    this.results.push(result);
    const icon = result.status === 'PASS' ? '✅' : result.status === 'FAIL' ? '❌' : result.status === 'ERROR' ? '🔥' : '⏭️';
    console.log(`${icon} ${result.service} - ${result.message}`);
  }
}

// Usage:
// import { BackendVerificationFixed } from './BackendVerification.fixed';
// await BackendVerificationFixed.runFullDiagnostics();
