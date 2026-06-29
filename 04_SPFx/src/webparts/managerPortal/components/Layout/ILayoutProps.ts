// Interface pour le composant Layout principal
export interface ILayoutProps {
  children: React.ReactNode;
  user: {
    name: string;
    email: string;
  };
  activeTab: string;
  onTabChange: (tab: string) => void;
  openExternalTool?: (tool: string) => void;
}
