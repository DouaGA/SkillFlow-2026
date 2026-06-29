export interface IEvaluationFormProps {
  session: {
    id: number;
    titre: string;
    date: string;
    participants?: Array<{ id: number; nom: string }>;
  };
  onClose: () => void;
}
