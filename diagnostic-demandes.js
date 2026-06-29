/**
 * Script de diagnostic direct pour DemandesFormation
 * Exécute automatiquement au chargement
 */

(async () => {
  try {
    console.log('🔍 [DIAGNOSTIC] Démarrage du diagnostic DemandesFormation...\n');
    
    // Récupérer les données réelles de la liste
    const response = await fetch(
      `https://yml6b.sharepoint.com/sites/SkillFlow/_api/web/lists/getbytitle('DemandesFormation')/items?$top=1&$select=*`,
      {
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json'
        }
      }
    );
    
    const data = await response.json();
    
    if (data.value && data.value.length > 0) {
      const item = data.value[0];
      
      console.log('════════════════════════════════════════════════════════════════');
      console.log('STRUCTURE RÉELLE DU PREMIER ITEM');
      console.log('════════════════════════════════════════════════════════════════\n');
      
      // Afficher toutes les colonnes avec leurs valeurs
      Object.keys(item).forEach(key => {
        if (!key.startsWith('__')) {  // Ignorer les métadonnées internes
          const value = item[key];
          console.log(`✓ ${key}`);
          console.log(`  Valeur: ${JSON.stringify(value).substring(0, 100)}`);
          console.log(`  Type: ${typeof value}\n`);
        }
      });
      
      // Afficher le JSON complet
      console.log('════════════════════════════════════════════════════════════════');
      console.log('JSON COMPLET');
      console.log('════════════════════════════════════════════════════════════════');
      console.log(JSON.stringify(item, null, 2));
      
      // Analyser les colonnes critiques
      console.log('\n════════════════════════════════════════════════════════════════');
      console.log('COLONNES CRITIQUES');
      console.log('════════════════════════════════════════════════════════════════');
      console.log('Statut trouvée:', item.Statut || 'MANQUANTE');
      console.log('Status trouvée:', item.Status || 'MANQUANTE');
      console.log('Formation trouvée:', item.Formation || item.FormationTitre || 'MANQUANTE');
      console.log('EmployeEmail trouvée:', item.EmployeEmail || 'MANQUANTE');
      console.log('ManagerEmail trouvée:', item.ManagerEmail || 'MANQUANTE');
      
    } else {
      console.warn('⚠️ Aucun item trouvé dans DemandesFormation');
    }
    
  } catch (error) {
    console.error('❌ Erreur diagnostic:', error);
  }
})();
