import React, { useState } from 'react';
import {
  Dialog,
  DialogType,
  DialogFooter,
  PrimaryButton,
  DefaultButton,
  Icon,
  Spinner,
  SpinnerSize,
  Stack,
  StackItem,
} from '@fluentui/react';
import styles from './GuidePdfViewer.module.scss';
import { useSharePointContext } from '../../shared/context/SharePointContext';

interface IGuidePdfViewerProps {
  isOpen: boolean;
  onDismiss: () => void;
  guideTitle: string;
  guidePath: string;
  roleType: 'employee' | 'admin' | 'trainer' | 'hr' | 'manager';
}

const GuidePdfViewer: React.FC<IGuidePdfViewerProps> = ({
  isOpen,
  onDismiss,
  guideTitle,
  guidePath,
  roleType,
}) => {
  const [isLoading, setIsLoading] = useState(false);
  const { context } = useSharePointContext();

  /**
   * Construit l'URL du fichier dans la bibliothèque SharePoint.
   * La bibliothèque 'guides_pdf' a été créée comme bibliothèque de documents séparée
   * (et non comme sous-dossier de 'Documents partagés').
   * 
   * guidePath="./guides_pdf/file.pdf" → /sites/SkillFlow/guides_pdf/file.pdf
   */
  const getServerRelativeFilePath = (): string => {
    if (guidePath.startsWith('./')) {
      const siteServerRelativeUrl = context?.pageContext?.web?.serverRelativeUrl || '/sites/SkillFlow';
      const filePath = guidePath.substring(2); // Enlever './'
      // Encoder chaque segment du chemin séparément (ne pas encoder les '/')
      const encodedPath = filePath.split('/').map(segment => encodeURIComponent(segment)).join('/');
      return `${siteServerRelativeUrl}/${encodedPath}`;
    }
    return guidePath;
  };

  /**
   * Construit l'URL absolue pour ouvrir le fichier dans le navigateur
   */
  const getAbsoluteGuidePath = (): string => {
    const siteUrl = context?.pageContext?.web?.absoluteUrl || 'https://yml6b.sharepoint.com/sites/SkillFlow';
    const serverRelPath = getServerRelativeFilePath();
    // Pour l'ouverture dans un nouvel onglet, utiliser l'URL absolue
    const origin = new URL(siteUrl).origin;
    return `${origin}${serverRelPath}`;
  };

  /**
   * Construit l'URL de téléchargement via le endpoint SharePoint _layouts/15/download.aspx
   */
  const getDownloadUrl = (): string => {
    const siteUrl = context?.pageContext?.web?.absoluteUrl || 'https://yml6b.sharepoint.com/sites/SkillFlow';
    const serverRelPath = getServerRelativeFilePath();
    return `${siteUrl}/_layouts/15/download.aspx?SourceUrl=${encodeURIComponent(serverRelPath)}`;
  };

  const handleDownloadPdf = () => {
    setIsLoading(true);
    setTimeout(() => {
      const link = document.createElement('a');
      link.href = getDownloadUrl();
      link.target = '_blank';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      setIsLoading(false);
    }, 500);
  };

  const handleOpenInNewTab = () => {
    window.open(getAbsoluteGuidePath(), '_blank');
  };

  const getRoleColor = (): string => {
    const colors: Record<string, string> = {
      employee: '#0066CC',
      admin: '#CC0000',
      trainer: '#CC8800',
      hr: '#0066AA',
      manager: '#009900',
    };
    return colors[roleType] || '#0066CC';
  };

  // Correction 1: Utiliser DialogType.close au lieu de DialogType.large
  // DialogType.large n'existe pas dans Fluent UI
  const dialogContentProps = {
    type: DialogType.close, // Valeur valide: normal, close, or largeHeader
    title: guideTitle,
    subText: 'Guide Complet SkillFlow - Cliquez sur les boutons ci-dessous pour accéder au document',
  };

  return (
    <Dialog
      hidden={!isOpen}
      onDismiss={onDismiss}
      dialogContentProps={dialogContentProps}
      modalProps={{
        styles: {
          main: {
            borderTop: `4px solid ${getRoleColor()}`,
          },
        },
      }}
      maxWidth="600px"
    >
      <Stack tokens={{ childrenGap: 15 }} className={styles.guidePdfContent}>
        <StackItem>
          <div className={styles.guideInfo}>
            <Icon iconName="Info" styles={{ root: { color: getRoleColor(), fontSize: 24 } }} />
            <div>
              <p className={styles.infoText}>
                Ce guide contient des instructions détaillées, des diagrammes, et des étapes pratiques pour maîtriser
                chaque fonctionnalité de SkillFlow.
              </p>
              <p className={styles.pageCount}>📄 Guide complet: Minimum 5+ pages avec schémas et détails</p>
            </div>
          </div>
        </StackItem>

        <StackItem>
          <div className={styles.featureList}>
            <h4>Ce que vous trouverez dans ce guide:</h4>
            <ul>
              <li>✓ Guide étape par étape de chaque fonctionnalité</li>
              <li>✓ Diagrammes et schémas explicatifs</li>
              <li>✓ Cas d'usage pratiques et exemples</li>
              <li>✓ Conseils et bonnes pratiques</li>
              <li>✓ Section FAQ avec réponses détaillées</li>
              <li>✓ Dépannage et support</li>
            </ul>
          </div>
        </StackItem>

        {isLoading && (
          <StackItem>
            <div className={styles.loadingContainer}>
              <Spinner size={SpinnerSize.medium} label="Préparation du document..." />
            </div>
          </StackItem>
        )}
      </Stack>

      <DialogFooter>
        <PrimaryButton
          onClick={handleOpenInNewTab}
          text="📖 Lire le Guide (Nouvel Onglet)"
          disabled={isLoading}
          styles={{
            root: {
              backgroundColor: getRoleColor(),
              borderColor: getRoleColor(),
            },
            rootHovered: {
              backgroundColor: getRoleColor(),
            },
          }}
        />
        <DefaultButton
          onClick={handleDownloadPdf}
          text="⬇️ Télécharger PDF"
          disabled={isLoading}
        />
        <DefaultButton onClick={onDismiss} text="Fermer" />
      </DialogFooter>
    </Dialog>
  );
};

export default GuidePdfViewer;