import { PnPService } from './PnPService';
import { IFormation, FormationService } from './FormationService';
import { EmployeService } from './EmployeService';
import { DemandeService } from './DemandeService';
import { CertificatService } from './CertificatService';
import { getConfig } from './RecommandationConfig';

export interface IRecommandation {
  formation: IFormation;
  scoreTotal: number;
  raison: string;
  priorite: 'Haute' | 'Moyenne' | 'Basse';
}

/**
 * RecommandationService.ts
 * Système de recommandation SkillFlow IA — Version Réelle (Hybrid Engine)
 */
export class RecommandationService {
  private static readonly SESSIONS_LIST = 'SessionParticipants';

  /**
   * Génère des recommandations personnalisées pour un employé
   */
  public static async recommander(employeId: number, topN: number = 3): Promise<IRecommandation[]> {
    try {
      const config = getConfig('production');
      if (config.logging.debug) console.log(`[AI-Engine] 🧠 Démarrage du moteur (Profil: ${config.weights.contentBased}/${config.weights.popularity}/${config.weights.collaborative})`);

      // 1. Récupérer les données de base en parallèle
      const [user, allFormations, userDemandes, userCertifs, userSessions] = await Promise.all([
        EmployeService.getEmployeById(employeId),
        FormationService.getAcceptedFormations(),
        DemandeService.getDemandesByEmploye(employeId),
        CertificatService.getCertificatsByEmploye(employeId),
        PnPService.queryList(this.SESSIONS_LIST, { filter: `EmployeIdId eq ${employeId} or EmployeId eq ${employeId}` })
      ]);

      if (!user) return [];

      // 2. Identifier les IDs de formations à EXCLURE
      const excludeIds = new Set<number>();
      userDemandes.forEach(d => { if (d.FormationId) excludeIds.add(d.FormationId); });
      userCertifs.forEach(c => {
        const found = allFormations.find(f => f.Title === c.FormationTitle || f.Title === c.Title);
        if (found && found.Id) excludeIds.add(found.Id);
      });
      userSessions.forEach((s: any) => {
        const fId = s.FormationId || s.FormationIdId || s.FormationLookupId;
        if (fId) excludeIds.add(fId);
      });

      // 3. Calculer les scores
      const candidates: IRecommandation[] = [];
      const budgetRestant = (user.BudgetAnnuel || 0) - (user.BudgetConsomme || 0);
      const deptDemandes = await DemandeService.getDemandesByDepartement(user.Departement || '');

      for (const f of allFormations) {
        if (!f.Id || (config.filtering.excludeAlreadyTaken && excludeIds.has(f.Id))) continue;

        let scoreContent = 0;
        let scoreSocial = 0;
        let scoreBudget = 0;
        const raisons: string[] = [];

        // --- A. Match Métier (Content-Based) ---
        const userDept = (user.Departement || '').toLowerCase();
        const userPoste = (user.Poste || '').toLowerCase();
        const fDomaine = (f.Domaine || '').toLowerCase();

        if (fDomaine && userDept.includes(fDomaine)) {
          scoreContent = 0.9;
          raisons.push(`Cœur de métier : ${user.Departement}`);
        } else if (fDomaine && userPoste.includes(fDomaine)) {
          scoreContent = 0.8;
          raisons.push(`Pertinent pour votre poste`);
        } else if (user.Specialites && fDomaine && user.Specialites.toLowerCase().includes(fDomaine)) {
          scoreContent = 0.7;
          raisons.push(`Correspond à vos spécialités`);
        }

        // --- B. Match Budget & Niveau (Popularity/Quality) ---
        if (f.Prix <= budgetRestant) {
          scoreBudget = 1.0;
        } else {
          scoreBudget = 0.5; // Pénalité mais pas exclusion
        }

        // --- C. Filtrage Collaboratif (Social) ---
        const peerInterest = deptDemandes.filter(d => d.FormationId === f.Id || d.FormationTitre === f.Title).length;
        scoreSocial = Math.min(1.0, peerInterest * 0.2);
        if (peerInterest > 0) {
          raisons.push(`Très suivi dans votre équipe`);
        }

        // Calcul du score final pondéré
        const finalScore = 
          (scoreContent * config.weights.contentBased) +
          (scoreBudget * config.weights.popularity) +
          (scoreSocial * config.weights.collaborative);

        if (finalScore >= config.filtering.minNiveauSimilarite) {
          candidates.push({
            formation: f,
            scoreTotal: Math.min(0.99, finalScore),
            raison: raisons[0] || "Recommandé pour votre profil",
            priorite: finalScore >= config.thresholds.haute ? 'Haute' : (finalScore >= config.thresholds.moyenne ? 'Moyenne' : 'Basse')
          });
        }
      }

      return candidates
        .sort((a, b) => b.scoreTotal - a.scoreTotal)
        .slice(0, topN || config.display.topN);

    } catch (error) {
      console.error('[AI-Engine] ❌ Erreur:', error);
      return [];
    }
  }
}

