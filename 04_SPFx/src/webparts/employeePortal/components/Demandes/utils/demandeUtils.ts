export type StatusColor = 'warning' | 'success' | 'danger' | 'info' | 'primary';

/**
 * Vérifie si une demande a été soumise il y a moins de 24h
 * (fenêtre d'annulation autorisée)
 */
export const isWithin24Hours = (dateString: string): boolean => {
  if (!dateString) return false;
  const soumissionDate = new Date(dateString);
  if (isNaN(soumissionDate.getTime())) return false;
  const now = new Date();
  const diffInHours = (now.getTime() - soumissionDate.getTime()) / (1000 * 60 * 60);
  return diffInHours < 24;
};

/**
 * Couleur du badge selon le statut interne
 */
export const getStatusColor = (status: string): StatusColor => {
  if (!status) return 'info';
  switch (status) {
    case 'Soumise':          return 'warning';   // En attente manager
    case 'Approuvee_Manager': return 'primary';  // En attente RH
    case 'Acceptee':
    case 'Approuvee_RH':     return 'success';   // Validée RH
    case 'Rejetee':          return 'danger';    // Refusée
    case 'Annulee':          return 'info';      // Annulée
    default:                 return 'info';
  }
};

/**
 * Libellé affiché selon le statut interne (précise l'étape courante)
 */
export const getStatusLabel = (status: string): string => {
  if (!status) return 'Inconnu';
  switch (status) {
    case 'Soumise':           return 'En attente Manager';
    case 'Approuvee_Manager': return 'En attente RH';
    case 'Approuvee_RH':
    case 'Acceptee':          return 'Validée RH ✓';
    case 'Rejetee':           return 'Refusée';
    case 'Annulee':           return 'Annulée';
    default:                  return status;
  }
};

/**
 * Statistiques du dashboard (cartes en haut de la page)
 *
 * Règles métier :
 * - "En attente"  : Soumise (> 24h) + Approuvee_Manager
 * - "Approuvées"  : Acceptee / Approuvee_RH uniquement (validation finale RH)
 * - "Rejetées"    : Rejetee (rejet manager OU rh)
 * - "Total"       : tous les items
 */
export const calculateStats = (demandes: any[]) => {
  // L'utilisateur ne veut pas inclure les "Annulées" dans le total
  const activeDemandes = demandes.filter(d => d.Status !== 'Annulee');

  const stats = {
    total: activeDemandes.length,
    pending: 0,
    approved: 0,
    rejected: 0
  };

  activeDemandes.forEach(d => {
    const status = d.Status || '';
    // Soumise (peu importe le délai) et Approuvée manager = en cours de validation
    if (status === 'Approuvee_Manager' || status === 'Soumise') {
      stats.pending++;
    } else if (status === 'Acceptee' || status === 'Approuvee_RH') {
      stats.approved++;
    } else if (status === 'Rejetee') {
      stats.rejected++;
    }
  });

  return stats;
};

/**
 * Filtrage des demandes selon l'onglet sélectionné
 *
 * - "Tous"      → toutes les demandes SAUF celles annulées
 * - "En attente" → Soumise (> 24h) + Approuvee_Manager (étapes Manager & RH)
 * - "Approuvée"  → Acceptee / Approuvee_RH uniquement (approbation finale)
 * - "Rejetée"    → Rejetee (rejet manager ou RH)
 * - "Annulée"    → Soumise (< 24h) encore annulables/modifiables
 */
export const filterDemandes = (demandes: any[], status: string) => {
  if (status === 'Tous') {
    // Affiche toutes les demandes
    return demandes;
  }

  if (status === 'En attente') {
    return demandes.filter((d: any) => {
      return d.Status === 'Approuvee_Manager' || d.Status === 'Soumise';
    });
  }

  if (status === 'Approuvée') {
    // Approbation finale uniquement = Validée RH
    return demandes.filter((d: any) =>
      d.Status === 'Acceptee' || d.Status === 'Approuvee_RH'
    );
  }

  if (status === 'Rejetée') {
    return demandes.filter((d: any) => d.Status === 'Rejetee');
  }

  if (status === 'Annulée') {
    // Affiche uniquement les demandes annulées
    return demandes.filter((d: any) => d.Status === 'Annulee');
  }

  return demandes;
};
