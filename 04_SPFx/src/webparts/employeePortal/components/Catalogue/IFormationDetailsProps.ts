export interface IFormationDetailsProps {
  formation: any; // Note: using any for SharePoint data compatibility
  onClose: () => void;
  onDemander: (formationId: number) => void;
}
