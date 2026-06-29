/**
 * Diagnostic service pour vérifier les colonnes réelles de DemandesFormation
 * À exécuter dans la console du navigateur
 */

import { PnPService } from './PnPService';

export class DemandeServiceDiagnostic {
  public static async diagnoseDemandesFormationList(): Promise<void> {
    try {
      console.log('🔍 [DIAGNOSTIC] Fetching DemandesFormation list fields...');
      
      const fields = await PnPService.getListFields('DemandesFormation');
      
      console.log('=' .repeat(80));
      console.log('📋 DemandesFormation - Colonnes disponibles');
      console.log('=' .repeat(80));
      
      fields.forEach((field: any) => {
        console.log(`✓ ${field.Title || field.StaticName}`);
        console.log(`  - Internal: ${field.StaticName || 'N/A'}`);
        console.log(`  - Type: ${field.FieldTypeKind || field.Type}`);
        console.log('');
      });

      // Essayer de récupérer un item pour voir la structure réelle
      console.log('🔍 Fetching first item to see actual data structure...');
      const items = await PnPService.queryList('DemandesFormation', { top: 1 });
      
      if (items.length > 0) {
        const item = items[0];
        console.log('=' .repeat(80));
        console.log('📊 Premier élément - Structure réelle');
        console.log('=' .repeat(80));
        console.log(JSON.stringify(item, null, 2));
        
        console.log('');
        console.log('🔑 Clés de l\'objet:');
        Object.keys(item).forEach(key => {
          console.log(`  - ${key}: ${typeof item[key]} = ${JSON.stringify(item[key]).substring(0, 50)}`);
        });
      }

    } catch (error) {
      console.error('❌ Diagnostic error:', error);
    }
  }

  /**
   * Teste la création d'un item simple
   */
  public static async testCreateDemande(): Promise<void> {
    try {
      console.log('🧪 Testing simple demande creation...');
      
      const testData = {
        Title: 'Test Création',
        Formation: 'Test Formation',
        Justification: 'Test justification'
      };
      
      console.log('📤 Sending:', JSON.stringify(testData, null, 2));
      
      const result = await PnPService.createListItem('DemandesFormation', testData);
      console.log('✅ Success! Created item:', result);
      
    } catch (error) {
      console.error('❌ Creation test failed:', error);
      if (error instanceof Error) {
        console.error('Error message:', error.message);
      }
    }
  }

  /**
   * Récupère toutes les demandes pour voir les vrais statuts
   */
  public static async getAllDemandesStructure(): Promise<void> {
    try {
      console.log('🔍 Fetching all demandes...');
      const items = await PnPService.queryList('DemandesFormation', {});
      
      console.log(`📊 Total items: ${items.length}`);
      
      if (items.length > 0) {
        console.log('\n🔍 Parsing Status values:');
        const statuses = new Set();
        items.forEach((item: any) => {
          if (item.Statut) statuses.add(item.Statut);
          if (item.Status) statuses.add(item.Status);
        });
        
        console.log('Statuts trouvés dans SharePoint:');
        statuses.forEach(status => console.log(`  - "${status}"`));
      }
      
    } catch (error) {
      console.error('❌ Error:', error);
    }
  }
}

// Export for console use:
// import { DemandeServiceDiagnostic } from '@/shared/services/DemandeServiceDiagnostic';
// await DemandeServiceDiagnostic.diagnoseDemandesFormationList();
// await DemandeServiceDiagnostic.getAllDemandesStructure();
// await DemandeServiceDiagnostic.testCreateDemande();
