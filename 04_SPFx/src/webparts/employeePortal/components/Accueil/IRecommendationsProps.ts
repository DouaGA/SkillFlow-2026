export interface IRecommendationsProps {
  recommendations: Array<{
    id: number;
    titre: string;
    score: number;      // Score de pertinence (0-100)
    raison: string;     // Pourquoi cette recommandation
  }>;
  onDemanderClick?: (formationId: number) => void;
}
