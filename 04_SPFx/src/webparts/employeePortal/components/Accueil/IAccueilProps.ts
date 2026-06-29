export interface IAccueilProps {
  user: {
    name: string;
    email: string;
    budgetRestant: number;
    budgetTotal: number;
  };
  recommandations?: Array<{id: number; titre: string; description: string}>; // Optionnel car peut venir des props ou du state
  transcriptionDuJour?: { 
    texte: string; 
    progression: number 
  };
  onDemanderClick?: (formationId: number) => void;
}
