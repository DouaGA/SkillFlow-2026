/**
 * useInitialization.ts - Hook pour vérifier l'état d'initialisation SharePoint
 * Utile pour les composants qui veulent savoir si les services sont prêts
 */

import { useContext } from 'react';
import { SharePointContext } from '../context/SharePointContext';

export interface UseInitializationResult {
  initialized: boolean;
  initializationError: string | null;
  isLoading: boolean;
  isReady: boolean; // true si initialized ET pas d'erreur
}

/**
 * Hook pour accéder à l'état d'initialisation du context
 * @returns {UseInitializationResult} État d'initialisation
 */
export function useInitialization(): UseInitializationResult {
  const sharePointContext = useContext(SharePointContext);

  if (!sharePointContext) {
    throw new Error(
      'useInitialization must be used within <SharePointProvider>. ' +
      'Wrap your component tree with SharePointProvider at the webpart level.'
    );
  }

  const { initialized, initializationError } = sharePointContext;
  const isLoading = !initialized && !initializationError;
  const isReady = initialized && !initializationError;

  return {
    initialized,
    initializationError,
    isLoading,
    isReady
  };
}
