/**
 * FormatorBadgeService - Gère les badges et récompenses des formateurs
 * Calcule les badges basés sur les sessions complétées et la performance
 * 
 * Workflow:
 * 1. Après chaque session complétée: calculateBadges()
 * 2. Débloquer novo badges si seuils atteints
 * 3. Afficher sur dashboard du formateur
 */

import { PnPService } from './PnPService';

export enum BadgeType {
  BRONZE = 'Formateur Bronze',       // 5 sessions
  SILVER = 'Formateur Argent',       // 15 sessions
  GOLD = 'Formateur Or',             // 30 sessions
  PLATINUM = 'Formateur Platine',    // 50 sessions
  BEE_EXPERT = 'BeeExpert SkillFlow', // 100 sessions (Élite)
  EXCELLENCE = 'Excellence Pédagogique', // Moyenne score > 85%
  ENGAGEMENT = 'Engagement Formateur'    // 100% acceptance rate
}

export interface IFormatorBadge {
  Id?: number;
  Title: string;                  // Nom du badge
  FormateurId: number;
  FormateurEmail: string;
  BadgeType: BadgeType;
  DateObtenu: string;            // ISO 8601
  Description: string;
  IconUrl?: string;              // URL de l'icône
  DisplayOrder: number;          // Pour tri visuel
  IsActive: boolean;             // Si formateur garde badge
}

export interface IFormatorReward {
  Id?: number;
  FormateurId: number;
  SessionId?: number;
  RewardType: 'session_completion' | 'excellent_score' | 'participation_bonus';
  BudgetAmount: number;          // Montant en currency virtuelle
  DateEarned: string;            // ISO 8601
  Description: string;
  IsRedeemed: boolean;
  DateRedeemed?: string;
  RedemptionType?: 'training' | 'equipment' | 'timeoff';
}

export interface IFormatorStats {
  FormateurId: number;
  TotalSessionsCompleted: number;
  AverageParticipants: number;
  AverageScore: number;           // 0-100
  TotalRewardsBudget: number;     // Cumul gagné
  TotalBadges: number;
  AcceptanceRate: number;         // % sessions acceptées
  RejectRate: number;
  TotalParticipants: number;
  TotalHoursDelivered: number;
}

export class FormatorBadgeService {
  private static readonly BADGES_LIST = 'FormatorBadges';
  private static readonly REWARDS_LIST = 'FormatorRewards';

  /**
   * Initialise les listes pour les badges et récompenses
   */
  public static async initializeLists(): Promise<void> {
    try {
      // Liste Badges
      await PnPService.createListIfNotExists(
        this.BADGES_LIST,
        'Badges et certifications des formateurs'
      );

      const badgeFields = [
        { name: 'FormateurId', type: 'number' },
        { name: 'FormateurEmail', type: 'text' },
        { name: 'BadgeType', type: 'choice' },
        { name: 'DateObtenu', type: 'datetime' },
        { name: 'Description', type: 'text' },
        { name: 'IconUrl', type: 'text' },
        { name: 'DisplayOrder', type: 'number' },
        { name: 'IsActive', type: 'boolean' }
      ];

      for (const field of badgeFields) {
        await PnPService.addFieldToList(this.BADGES_LIST, field.name, field.type as any, false);
      }

      // Liste Rewards
      await PnPService.createListIfNotExists(
        this.REWARDS_LIST,
        'Récompenses et budgets gagnés par les formateurs'
      );

      const rewardFields = [
        { name: 'FormateurId', type: 'number' },
        { name: 'SessionId', type: 'number' },
        { name: 'RewardType', type: 'choice' },
        { name: 'BudgetAmount', type: 'number' },
        { name: 'DateEarned', type: 'datetime' },
        { name: 'Description', type: 'text' },
        { name: 'IsRedeemed', type: 'boolean' },
        { name: 'DateRedeemed', type: 'datetime' },
        { name: 'RedemptionType', type: 'choice' }
      ];

      for (const field of rewardFields) {
        await PnPService.addFieldToList(this.REWARDS_LIST, field.name, field.type as any, false);
      }

      console.log('✅ FormatorBadgeService lists initialized');
    } catch (error) {
      console.error('❌ Error initializing badge lists:', error);
      throw error;
    }
  }

  // ═══════════════════════════════════════════════════════════════
  // BADGES LOGIC
  // ═══════════════════════════════════════════════════════════════

  /**
   * Vérifie et débloque les badges pour un formateur après session complétée
   */
  public static async calculateBadgesForFormator(formateurId: number): Promise<IFormatorBadge[]> {
    try {
      console.log(`🏅 [FormatorBadgeService] Calculating badges for formator ${formateurId}...`);

      // 1. Récupérer les stats du formateur
      const stats = await this.getFormatorStats(formateurId);
      console.log(`📊 Stats:`, stats);

      // 2. Vérifier les badges à débloquer
      const newBadges: IFormatorBadge[] = [];

      // Badge Bronze: 5 sessions
      if (stats.TotalSessionsCompleted >= 5) {
        const hasBadge = await this.hasBadge(formateurId, BadgeType.BRONZE);
        if (!hasBadge) {
          const badge = await this.createBadge(formateurId, BadgeType.BRONZE, 1);
          newBadges.push(badge);
          console.log(`✅ [BADGE DÉBLOQUÉ] Formateur Bronze pour ${formateurId}`);
        }
      }

      // Badge Argent: 15 sessions
      if (stats.TotalSessionsCompleted >= 15) {
        const hasBadge = await this.hasBadge(formateurId, BadgeType.SILVER);
        if (!hasBadge) {
          const badge = await this.createBadge(formateurId, BadgeType.SILVER, 2);
          newBadges.push(badge);
          console.log(`✅ [BADGE DÉBLOQUÉ] Formateur Argent pour ${formateurId}`);
        }
      }

      // Badge Or: 30 sessions
      if (stats.TotalSessionsCompleted >= 30) {
        const hasBadge = await this.hasBadge(formateurId, BadgeType.GOLD);
        if (!hasBadge) {
          const badge = await this.createBadge(formateurId, BadgeType.GOLD, 3);
          newBadges.push(badge);
          console.log(`✅ [BADGE DÉBLOQUÉ] Formateur Or pour ${formateurId}`);
        }
      }

      // Badge Platine: 50 sessions
      if (stats.TotalSessionsCompleted >= 50) {
        const hasBadge = await this.hasBadge(formateurId, BadgeType.PLATINUM);
        if (!hasBadge) {
          const badge = await this.createBadge(formateurId, BadgeType.PLATINUM, 4);
          newBadges.push(badge);
          console.log(`✅ [BADGE DÉBLOQUÉ] Formateur Platine pour ${formateurId}`);
        }
      }

      // Badge BeeExpert: 100 sessions (Le Graal)
      if (stats.TotalSessionsCompleted >= 100) {
        const hasBadge = await this.hasBadge(formateurId, BadgeType.BEE_EXPERT);
        if (!hasBadge) {
          const badge = await this.createBadge(formateurId, BadgeType.BEE_EXPERT, 5);
          newBadges.push(badge);
          console.log(`🐝 [BADGE DÉBLOQUÉ] BEE-EXPERT pour ${formateurId}`);
        }
      }

      // Badge Excellence: Score moyen > 85%
      if (stats.AverageScore >= 85) {
        const hasBadge = await this.hasBadge(formateurId, BadgeType.EXCELLENCE);
        if (!hasBadge) {
          const badge = await this.createBadge(formateurId, BadgeType.EXCELLENCE, 5);
          newBadges.push(badge);
          console.log(`✅ [BADGE DÉBLOQUÉ] Excellence Pédagogique pour ${formateurId}`);
        }
      }

      // Badge Engagement: 100% acceptance rate
      if (stats.AcceptanceRate === 100 && stats.TotalSessionsCompleted >= 5) {
        const hasBadge = await this.hasBadge(formateurId, BadgeType.ENGAGEMENT);
        if (!hasBadge) {
          const badge = await this.createBadge(formateurId, BadgeType.ENGAGEMENT, 6);
          newBadges.push(badge);
          console.log(`✅ [BADGE DÉBLOQUÉ] Engagement Formateur pour ${formateurId}`);
        }
      }

      return newBadges;
    } catch (error) {
      console.error('❌ Error calculating badges:', error);
      return [];
    }
  }

  /**
   * Crée un nouveau badge
   */
  private static async createBadge(
    formateurId: number,
    badgeType: BadgeType,
    displayOrder: number
  ): Promise<IFormatorBadge> {
    const descriptions: Record<BadgeType, string> = {
      [BadgeType.BRONZE]: 'Vous avez dispensé 5 sessions de formation!',
      [BadgeType.SILVER]: 'Vous avez dispensé 15 sessions de formation!',
      [BadgeType.GOLD]: 'Vous avez dispensé 30 sessions de formation!',
      [BadgeType.PLATINUM]: 'Vous avez dispensé 50 sessions de formation - ÉLITE!',
      [BadgeType.BEE_EXPERT]: 'LÉGENDE : Vous avez dispensé 100 sessions SkillFlow. Vous êtes un BeeExpert!',
      [BadgeType.EXCELLENCE]: 'Vos étudiants ont un score moyen de 85%+',
      [BadgeType.ENGAGEMENT]: 'Taux d\'acceptation de 100% - Formateur engagé!'
    };

    const badge: Partial<IFormatorBadge> = {
      Title: badgeType,
      FormateurId: formateurId,
      BadgeType: badgeType,
      DateObtenu: formatDateForSharePoint(new Date().toISOString()),
      Description: descriptions[badgeType] || 'Badge formateur',
      DisplayOrder: displayOrder,
      IsActive: true
    };

    const result = await PnPService.createListItem<any>(this.BADGES_LIST, badge);
    return result as IFormatorBadge;
  }

  /**
   * Vérifie si un formateur a déjà un badge
   */
  private static async hasBadge(formateurId: number, badgeType: BadgeType): Promise<boolean> {
    try {
      const items = await PnPService.queryList<any>(this.BADGES_LIST, {
        filter: `FormateurId eq ${formateurId} and BadgeType eq '${badgeType}'`
      });
      return items.length > 0;
    } catch (error) {
      console.error('❌ Error checking badge:', error);
      return false;
    }
  }

  /**
   * Récupère tous les badges d'un formateur
   */
  public static async getFormatorBadges(formateurId: number): Promise<IFormatorBadge[]> {
    try {
      const items = await PnPService.queryList<any>(this.BADGES_LIST, {
        filter: `FormateurId eq ${formateurId} and IsActive eq true`,
        orderBy: 'DisplayOrder'
      });
      return items as IFormatorBadge[];
    } catch (error) {
      console.error('❌ Error getting badges:', error);
      return [];
    }
  }

  // ═══════════════════════════════════════════════════════════════
  // REWARDS LOGIC
  // ═══════════════════════════════════════════════════════════════

  /**
   * Ajoute une récompense au formateur après session complétée
   */
  public static async addSessionReward(
    formateurId: number,
    sessionId: number,
    participantCount: number,
    averageScore: number,
    duration: number,
    formateurEmail: string
  ): Promise<IFormatorReward | null> {
    try {
      console.log(`💰 [FormatorBadgeService] Calculating reward for formator ${formateurId}, session ${sessionId}...`);

      // Calcul du budget:
      // - Base: 10€ par participant
      // - Bonus qualité: (score/100) * 200€ si score >= 70
      // - Bonus temps: 25€ par heure

      const baseReward = participantCount * 10;
      const qualityBonus = averageScore >= 70 ? (averageScore / 100) * 200 : 0;
      const timeBonus = duration * 25;
      const totalBudget = baseReward + qualityBonus + timeBonus;

      console.log(`📊 Reward breakdown:`, {
        baseReward,
        qualityBonus,
        timeBonus,
        totalBudget
      });

      const reward: Partial<IFormatorReward> = {
        FormateurId: formateurId,
        SessionId: sessionId,
        RewardType: 'session_completion',
        BudgetAmount: Math.round(totalBudget * 100) / 100, // 2 decimals
        DateEarned: formatDateForSharePoint(new Date().toISOString()),
        Description: `Récompense pour session complétée: ${participantCount} participants, score moyen ${averageScore.toFixed(1)}%`,
        IsRedeemed: false
      };

      const result = await PnPService.createListItem<any>(this.REWARDS_LIST, reward);
      console.log(`✅ Reward created: ${totalBudget}€ for formator ${formateurId}`);
      return result as IFormatorReward;
    } catch (error) {
      console.error('❌ Error adding reward:', error);
      return null;
    }
  }

  /**
   * Récupère le budget total gagné par un formateur
   */
  public static async getFormatorTotalBudget(formateurId: number): Promise<number> {
    try {
      const items = await PnPService.queryList<any>(this.REWARDS_LIST, {
        filter: `FormateurId eq ${formateurId}`
      });

      return items.reduce((total, item) => total + (item.BudgetAmount || 0), 0);
    } catch (error) {
      console.error('❌ Error getting budget:', error);
      return 0;
    }
  }

  /**
   * Utilise/Réclame une partie du budget
   */
  public static async redeemBudget(
    formateurId: number,
    budgetAmount: number,
    redemptionType: 'training' | 'equipment' | 'timeoff'
  ): Promise<boolean> {
    try {
      console.log(`🎁 [FormatorBadgeService] Redeeming ${budgetAmount}€ for formator ${formateurId}...`);

      // Récupérer les récompenses non utilisées
      const unredeemed = await PnPService.queryList<any>(this.REWARDS_LIST, {
        filter: `FormateurId eq ${formateurId} and IsRedeemed eq false`
      });

      let totalBudget = unredeemed.reduce((sum, item) => sum + (item.BudgetAmount || 0), 0);

      if (totalBudget < budgetAmount) {
        throw new Error(
          `❌ Budget insuffisant: vous avez ${totalBudget}€, demande ${budgetAmount}€`
        );
      }

      // Marquer les récompenses comme utilisées jusqu'au montant
      let remaining = budgetAmount;
      for (const reward of unredeemed) {
        if (remaining <= 0) break;

        const amountToRedeem = Math.min(reward.BudgetAmount, remaining);
        const redeemDate = formatDateForSharePoint(new Date().toISOString());

        await PnPService.updateListItem(this.REWARDS_LIST, reward.Id, {
          IsRedeemed: true,
          DateRedeemed: redeemDate,
          RedemptionType: redemptionType
        });

        remaining -= amountToRedeem;
      }

      console.log(`✅ Redemption successful: ${budgetAmount}€ for ${redemptionType}`);
      return true;
    } catch (error) {
      console.error('❌ Error redeeming budget:', error);
      throw error;
    }
  }

  // ═══════════════════════════════════════════════════════════════
  // STATS LOGIC
  // ═══════════════════════════════════════════════════════════════

  /**
   * Calcule les stats agrégées du formateur
   */
  public static async getFormatorStats(formateurId: number): Promise<IFormatorStats> {
    try {
      const { SessionService } = await import('./SessionService');

      // Récupérer toutes les sessions du formateur
      const sessions = await SessionService.getSessionsByFormateur(formateurId);
      const completedSessions = sessions.filter(s => s.Statut === 'Terminée');

      // Récupérer les participations
      const { PnPService: PnP } = await import('./PnPService');
      const participants = completedSessions.length > 0
        ? await PnP.queryList<any>('SessionParticipants', {
            filter: `SessionId in (${completedSessions.map(s => s.Id).join(',')})`
          })
        : [];

      // Récupérer les évaluations
      const evaluations = await PnP.queryList<any>('Evaluations', {
        filter: `FormateurId eq ${formateurId}`
      });

      // Calcul des stats
      const totalSessions = completedSessions.length;
      const totalParticipants = new Set(participants.map(p => p.EmployeId)).size;
      const avgScore =
        evaluations.length > 0
          ? evaluations.reduce((sum, e) => sum + (e.OverallScore || 0), 0) / evaluations.length
          : 0;

      // Acceptance rate
      const allSessions = sessions;
      const acceptedSessions = allSessions.filter(s => s.Statut !== 'Proposée');
      const acceptanceRate = allSessions.length > 0 
        ? (acceptedSessions.length / allSessions.length) * 100 
        : 0;

      const stats: IFormatorStats = {
        FormateurId: formateurId,
        TotalSessionsCompleted: totalSessions,
        AverageParticipants: totalSessions > 0 ? totalParticipants / totalSessions : 0,
        AverageScore: Math.round(avgScore * 100) / 100,
        TotalRewardsBudget: await this.getFormatorTotalBudget(formateurId),
        TotalBadges: (await this.getFormatorBadges(formateurId)).length,
        AcceptanceRate: Math.round(acceptanceRate * 100) / 100,
        RejectRate: Math.round((100 - acceptanceRate) * 100) / 100,
        TotalParticipants: totalParticipants,
        TotalHoursDelivered: completedSessions.length * 8 // Assume 8h par session
      };

      return stats;
    } catch (error) {
      console.error('❌ Error calculating stats:', error);
      return {
        FormateurId: formateurId,
        TotalSessionsCompleted: 0,
        AverageParticipants: 0,
        AverageScore: 0,
        TotalRewardsBudget: 0,
        TotalBadges: 0,
        AcceptanceRate: 0,
        RejectRate: 0,
        TotalParticipants: 0,
        TotalHoursDelivered: 0
      };
    }
  }
}

// Utility function
function formatDateForSharePoint(dateStr: string): string {
  try {
    const date = new Date(dateStr);
    if (isNaN(date.getTime())) return new Date().toISOString();
    return date.toISOString().split('.')[0] + 'Z';
  } catch {
    return new Date().toISOString();
  }
}
