export interface IRecommendationsProps {
  recommendations: Array<{
    id: number;
    titre: string;
    score: number;
    raison: string;
  }>;
  // ✅ CORRECTION : onDemanderClick accepte un paramètre number
  onDemanderClick?: (formationId: number) => void;
}
