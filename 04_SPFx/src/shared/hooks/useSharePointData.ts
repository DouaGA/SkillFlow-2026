/**
 * useSharePointData.ts - React Hook pour intégration SharePoint
 * Fournit l'accès facile aux données SharePoint avec gestion d'erreurs
 * 
 * FIX: Ce hook ATTEND maintenant que PnPService soit initialisé avant de faire des appels
 */

import { useState, useEffect, useCallback, useContext } from 'react';
import { IFormation } from '../services/FormationService';
import { ISession } from '../services/SessionService';
import { IDemande } from '../services/DemandeService';
import { IEmploye } from '../services/EmployeService';
import { SharePointContext } from '../context/SharePointContext';
import {
  fetchFormations,
  fetchSessions,
  fetchMyDemandes,
  fetchUserProfile,
  createDemande,
  updateUserProfile,
  enrollSession,
  deleteDemande,
  createFormation,
  updateFormation as updateF,
  deleteFormation as deleteF
} from '../services/SharePointDataService';

export interface UseSharePointDataResult {
  // Data
  formations: IFormation[];
  sessions: ISession[];
  demandes: IDemande[];
  userProfile: IEmploye | null;
  
  // Loading states
  loadingFormations: boolean;
  loadingSessions: boolean;
  loadingDemandes: boolean;
  loadingProfile: boolean;
  
  // Errors
  errorFormations: Error | null;
  errorSessions: Error | null;
  errorDemandes: Error | null;
  errorProfile: Error | null;
  
  // Consolidés
  loading: boolean;
  error: string | null;
  
  // Actions
  refetchFormations: () => Promise<void>;
  refetchSessions: () => Promise<void>;
  refetchDemandes: () => Promise<void>;
  refetchProfile: () => Promise<void>;
  
  // Mutations
  submitDemande: (demand: Partial<IDemande>) => Promise<boolean>;
  enrollToSession: (sessionId: number) => Promise<boolean>;
  updateProfile: (updates: Partial<IEmploye>) => Promise<boolean>;
  removeDemande: (demandeId: number) => Promise<boolean>;
  addFormation: (formation: IFormation) => Promise<boolean>;
  updateFormation: (id: number, updates: Partial<IFormation>) => Promise<boolean>;
  deleteFormation: (id: number) => Promise<boolean>;
  refreshData: () => Promise<void>;
}

/**
 * Hook pour accéder aux données SharePoint
 * IMPORTANT: Ce hook doit être utilisé DANS UN CONTEXTE SharePointProvider
 */
export function useSharePointData(userId: number | null): UseSharePointDataResult {
  // Accéder au contexte d'initialisation
  const sharePointContext = useContext(SharePointContext);
  
  // Vérifier que le hook est utilisé correctement
  if (!sharePointContext) {
    throw new Error(
      'useSharePointData must be used within <SharePointProvider>. ' +
      'Wrap your component tree with SharePointProvider at the webpart level.'
    );
  }

  const { initialized, initializationError } = sharePointContext;

  // Data states
  const [formations, setFormations] = useState<IFormation[]>([]);
  const [sessions, setSessions] = useState<ISession[]>([]);
  const [demandes, setDemandes] = useState<IDemande[]>([]);
  const [userProfile, setUserProfile] = useState<IEmploye | null>(null);

  // Loading states - Start as true while waiting for initialization
  const [loadingFormations, setLoadingFormations] = useState(true);
  const [loadingSessions, setLoadingSessions] = useState(true);
  const [loadingDemandes, setLoadingDemandes] = useState(true);
  const [loadingProfile, setLoadingProfile] = useState(true);

  // Error states
  const [errorFormations, setErrorFormations] = useState<Error | null>(null);
  const [errorSessions, setErrorSessions] = useState<Error | null>(null);
  const [errorDemandes, setErrorDemandes] = useState<Error | null>(null);
  const [errorProfile, setErrorProfile] = useState<Error | null>(null);

  // Fetch formations
  const refetchFormations = useCallback(async () => {
    setLoadingFormations(true);
    try {
      const data = await fetchFormations();
      setFormations(data);
      setErrorFormations(null);
    } catch (err) {
      setErrorFormations(err instanceof Error ? err : new Error('Unknown error'));
    } finally {
      setLoadingFormations(false);
    }
  }, []);

  // Fetch sessions
  const refetchSessions = useCallback(async () => {
    setLoadingSessions(true);
    try {
      const data = await fetchSessions();
      setSessions(data);
      setErrorSessions(null);
    } catch (err) {
      setErrorSessions(err instanceof Error ? err : new Error('Unknown error'));
    } finally {
      setLoadingSessions(false);
    }
  }, []);

  // Fetch demandes
  const refetchDemandes = useCallback(async () => {
    if (!userId) return;
    setLoadingDemandes(true);
    try {
      const data = await fetchMyDemandes(userId);
      setDemandes(data);
      setErrorDemandes(null);
    } catch (err) {
      setErrorDemandes(err instanceof Error ? err : new Error('Unknown error'));
    } finally {
      setLoadingDemandes(false);
    }
  }, [userId]);

  // Fetch user profile
  const refetchProfile = useCallback(async () => {
    if (!userId) return;
    setLoadingProfile(true);
    try {
      const data = await fetchUserProfile(userId);
      setUserProfile(data);
      setErrorProfile(null);
    } catch (err) {
      setErrorProfile(err instanceof Error ? err : new Error('Unknown error'));
    } finally {
      setLoadingProfile(false);
    }
  }, [userId]);

  // Initial fetch - SEULEMENT quand l'initialisation est complète
  useEffect(() => {
    // Si pas initialisé, on attend
    if (!initialized) {
      console.log('⏳ Waiting for SharePoint initialization before fetching data...');
      // Garder les loading states à true pendant l'attente
      setLoadingFormations(true);
      setLoadingSessions(true);
      setLoadingDemandes(true);
      setLoadingProfile(true);
      return; // Ne pas appeler les services tant que pas initialisé
    }

    // Si erreur d'initialisation, afficher l'erreur
    if (initializationError) {
      console.error('❌ Cannot fetch data - initialization error:', initializationError);
      const err = new Error(`Initialization failed: ${initializationError}`);
      setErrorFormations(err);
      setErrorSessions(err);
      setErrorDemandes(err);
      setErrorProfile(err);
      setLoadingFormations(false);
      setLoadingSessions(false);
      setLoadingDemandes(false);
      setLoadingProfile(false);
      return;
    }

    // OK, initialisation réussie - appeler les services
    console.log('✅ PnPService initialized - fetching data...');
    refetchFormations();
    refetchSessions();
    if (userId) {
      refetchDemandes();
      refetchProfile();
    }
  }, [initialized, initializationError, userId, refetchFormations, refetchSessions, refetchDemandes, refetchProfile]);

  const refreshData = useCallback(async () => {
    await Promise.all([
      refetchFormations(),
      refetchSessions(),
      userId ? refetchDemandes() : Promise.resolve(),
      userId ? refetchProfile() : Promise.resolve()
    ]);
  }, [refetchFormations, refetchSessions, refetchDemandes, refetchProfile, userId]);

  // Mutations
  const submitDemande = useCallback(async (demand: Partial<IDemande>): Promise<boolean> => {
    try {
      await createDemande(demand);
      await refetchDemandes();
      return true;
    } catch (err) {
      console.error('Erreur création demande:', err);
      return false;
    }
  }, [refetchDemandes]);

  const enrollToSession = useCallback(async (sessionId: number): Promise<boolean> => {
    if (!userId) return false;
    try {
      await enrollSession(sessionId, userId);
      await refetchSessions();
      return true;
    } catch (err) {
      console.error('Erreur inscription:', err);
      return false;
    }
  }, [userId, refetchSessions]);

  const updateProfile = useCallback(async (updates: Partial<IEmploye>): Promise<boolean> => {
    if (!userId) return false;
    try {
      await updateUserProfile(userId, updates);
      await refetchProfile();
      return true;
    } catch (err) {
      console.error('Erreur mise à jour profil:', err);
      return false;
    }
  }, [userId, refetchProfile]);

  const removeDemande = useCallback(async (demandeId: number): Promise<boolean> => {
    try {
      await deleteDemande(demandeId);
      await refetchDemandes();
      return true;
    } catch (err) {
      console.error('Erreur suppression demande:', err);
      return false;
    }
  }, [refetchDemandes]);

  const addFormation = useCallback(async (formation: IFormation): Promise<boolean> => {
    try {
      await createFormation(formation);
      await refetchFormations();
      return true;
    } catch (err) {
      console.error('Erreur ajout formation:', err);
      return false;
    }
  }, [refetchFormations]);

  const updateFormation = useCallback(async (id: number, updates: Partial<IFormation>): Promise<boolean> => {
    try {
      await updateF(id, updates);
      await refetchFormations();
      return true;
    } catch (err) {
      console.error('Erreur mise à jour formation:', err);
      return false;
    }
  }, [refetchFormations]);

  const deleteFormation = useCallback(async (id: number): Promise<boolean> => {
    try {
      await deleteF(id);
      await refetchFormations();
      return true;
    } catch (err) {
      console.error('Erreur suppression formation:', err);
      return false;
    }
  }, [refetchFormations]);

  return {
    // Data
    formations,
    sessions,
    demandes,
    userProfile,
    
    // Loading
    loadingFormations,
    loadingSessions,
    loadingDemandes,
    loadingProfile,
    
    // Errors
    errorFormations,
    errorSessions,
    errorDemandes,
    errorProfile,
    
    // Refetch
    refetchFormations,
    refetchSessions,
    refetchDemandes,
    refetchProfile,
    
    // Consolidés
    loading: loadingFormations || loadingSessions || (userId ? (loadingDemandes || loadingProfile) : false),
    error: errorFormations?.message || errorSessions?.message || errorDemandes?.message || errorProfile?.message || null,

    // Mutations
    submitDemande,
    enrollToSession,
    updateProfile,
    removeDemande,
    addFormation,
    updateFormation,
    deleteFormation,
    refreshData
  };
}
