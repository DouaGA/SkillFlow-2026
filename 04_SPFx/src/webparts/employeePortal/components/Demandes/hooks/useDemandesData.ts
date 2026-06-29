import { useState, useEffect, useContext } from 'react';
import { DemandeService, type IDemande } from '../../../../../shared/services/DemandeService';
import { SharePointContext } from '../../../../../shared/context/SharePointContext';

export function useDemandesData() {
  const [demandes, setDemandes] = useState<IDemande[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const { initialized, context } = useContext(SharePointContext);

  const loadDemandes = async () => {
    if (!initialized || !context) return;

    try {
      // Si on a déjà des données, on ne met pas loading à true (pour éviter le flicker)
      // mais on peut utiliser un autre state si on veut un indicateur discret.
      if (demandes.length === 0) setLoading(true);
      
      const userEmail = context.pageContext.user.email || context.pageContext.user.loginName;
      let data = await DemandeService.getDemandesByEmploye(0, userEmail);
      
      // Auto-réparation silencieuse pour l'utilisateur (Garantit l'intégrité après corrections)
      try {
        const { ApprobationService } = await import('../../../../../shared/services/ApprobationService');
        const repairs = await ApprobationService.repairInconsistencies();
        if (repairs > 0) {
           // Si on a réparé des trucs, on recharge les données locales fraîches
           data = await DemandeService.getDemandesByEmploye(0, userEmail);
        }
      } catch (e) { console.warn('Repair sync skipped:', e); }

      setDemandes(data || []);
      setError(null);
    } catch (err) {
      setError("Impossible de charger vos demandes.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadDemandes();
  }, [initialized, context]);

  return { demandes, loading, error, refresh: loadDemandes };
}
