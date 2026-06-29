// Interface pour le composant Layout principal
export interface ILayoutProps {
  children: React.ReactNode;    // Le contenu de la page (Accueil, Catalogue, etc.)
  user: {
    name: string;
    email: string;
  };
  activeTab: string;            // Onglet actuellement sélectionné
  onTabChange: (tab: string) => void; // Fonction pour changer d'onglet
}
