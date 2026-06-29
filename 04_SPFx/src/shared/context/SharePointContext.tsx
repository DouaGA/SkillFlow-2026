/**
 * @shared/context/SharePointContext.tsx - Context partagé pour l'initialisation SharePoint
 * 
 * Ce context est utilisé par TOUS les webparts (employeePortal, adminFormationPortal, etc.)
 * Il gère l'initialisation de PnP et le blocking des composants jusqu'à la disponibilité des services
 */

import * as React from 'react';
import { WebPartContext } from '@microsoft/sp-webpart-base';
import { BackendInitializer } from '../services/BackendInitializer';
import { EmployeService, IEmploye } from '../services/EmployeService';
import { MSGraphService, IGraphUser } from '../services/MSGraphService';

export interface ISharePointContextValue {
  context: WebPartContext | null;
  initialized: boolean;
  initializationError: string | null;
  userProfile: IEmploye | null;
  graphUser: IGraphUser | null;
}

export interface ISharePointProviderProps {
  context: WebPartContext;
  children: React.ReactNode;
}

// Créer le context
export const SharePointContext = React.createContext<ISharePointContextValue>({
  context: null,
  initialized: false,
  initializationError: null,
  userProfile: null,
  graphUser: null
});

/**
 * SharePointProvider - Initialise le backend et expose le contexte
 */
export const SharePointProvider: React.FC<ISharePointProviderProps> = ({ context, children }) => {
  const [initialized, setInitialized] = React.useState(false);
  const [initializationError, setInitializationError] = React.useState<string | null>(null);
  const [userProfile, setUserProfile] = React.useState<IEmploye | null>(null);
  const [graphUser, setGraphUser] = React.useState<IGraphUser | null>(null);
  const [isTakingLong, setIsTakingLong] = React.useState(false);

  const initializeBackend = async (): Promise<void> => {
    try {
      console.log('🚀 [SharePointProvider] Starting stabilized initialization...');
      setInitializationError(null);
      setIsTakingLong(false);

      // Step 1: Initialize PnPService, Backend & Graph
      await BackendInitializer.initialize(context);
      MSGraphService.init(context);

      // Step 2: Load profiles (Azure AD + SharePoint)
      const userEmail = context.pageContext.user.email || context.pageContext.user.loginName;
      const userName = context.pageContext.user.displayName;
      console.log(`👤 [SharePointProvider] Starting profile aggregation for ${userEmail}...`);

      try {
        // --- AUTHENTIFICATION MICROSOFT GRAPH ---
        console.log('🌐 [SharePointProvider] Calling Microsoft Graph API...');
        const graphData = await MSGraphService.getCurrentUser();
        setGraphUser(graphData);
        console.log(`✅ [SharePointProvider] Graph Identity confirmed: ${graphData.displayName}`);

        let profile = await EmployeService.getEmployeByEmail(userEmail, userName);
        if (profile) {
          // Injection de la simulation pour les tests
          const simulatedRole = EmployeService.getSimulatedRole();
          if (simulatedRole) {
            console.log(`🎭 [SharePointProvider] Overriding role with simulation: ${simulatedRole}`);
            profile = { ...profile, Role: simulatedRole as any };
          }

          console.log(`✅ [SharePointProvider] Profile loaded for ${userEmail} (Role: ${profile.Role})`);
          setUserProfile(profile);
        } else {
          console.warn(`⚠️ [SharePointProvider] No profile record found for ${userEmail} / ${userName}.`);
        }
      } catch (profileErr) {
        console.error('⚠️ [SharePointProvider] Could not load profile, continuing as guest:', profileErr);
      }

      console.log('✅ [SharePointProvider] Initialization finished, unlocking UI');
      setInitialized(true);
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      console.error('❌ [SharePointProvider] Fatal initialization error:', errorMessage);
      setInitializationError(errorMessage);
    }
  };

  React.useEffect(() => {
    // Timeout avertissement (6 secondes)
    const warningTimer = setTimeout(() => {
      if (!initialized && !initializationError) {
        console.warn('🕒 [SharePointProvider] Initialization taking longer than expected (6s)...');
        setIsTakingLong(true);
      }
    }, 6000);

    // Timeout AUTO-UNLOCK (15 secondes) - force l'affichage même si BackendInitializer ne répond pas
    const autoUnlockTimer = setTimeout(() => {
      if (!initialized) {
        console.warn('⚡ [SharePointProvider] Auto-unlock after 15s timeout. BackendInitializer may have stalled.');
        setInitialized(true);
      }
    }, 15000);

    void initializeBackend();

    return () => {
      clearTimeout(warningTimer);
      clearTimeout(autoUnlockTimer);
    };
  }, [context]);

  const handleForceContinue = () => {
    console.log('⏩ [SharePointProvider] User forced continuation');
    setInitialized(true);
  };

  const contextValue: ISharePointContextValue = {
    context,
    initialized,
    initializationError,
    userProfile,
    graphUser
  };

  // Show loading while initializing
  if (!initialized && !initializationError) {
    return (
      <div id="spfx-loader" style={{
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        alignItems: 'center',
        height: '400px',
        minHeight: '100%',
        backgroundColor: 'rgba(255, 255, 255, 0.8)',
        borderRadius: '16px',
        fontFamily: 'Segoe UI, sans-serif',
        padding: '40px',
        margin: '20px',
        textAlign: 'center'
      }}>
        <div style={{
          width: '50px',
          height: '50px',
          border: '5px solid #f3f3f3',
          borderTop: '5px solid #0078d4',
          borderRadius: '50%',
          animation: 'spin 1s linear infinite',
          marginBottom: '20px'
        }}></div>
        <style>{`@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }`}</style>

        <h3 style={{ margin: '0 0 10px 0', color: '#333', fontWeight: 700 }}>
          Initialisation SkillFlow...
        </h3>
        <p style={{ color: '#666', margin: 0, fontSize: '14px' }}>
          Connexion sécurisée aux services SharePoint
        </p>

        {isTakingLong && (
          <div style={{ marginTop: '30px', animation: 'fadeIn 0.5s ease-in' }}>
            <p style={{ color: '#d13438', fontSize: '13px', fontWeight: 600, marginBottom: '15px' }}>
              Le chargement prend plus de temps que prévu...
            </p>
            <div style={{ display: 'flex', gap: '10px', justifyContent: 'center' }}>
              <button
                onClick={() => void initializeBackend()}
                style={{
                  padding: '8px 16px', backgroundColor: '#f3f2f1', border: '1px solid #8a8886',
                  borderRadius: '4px', cursor: 'pointer', fontSize: '13px', fontWeight: 600
                }}>
                Réessayer
              </button>
              <button
                onClick={handleForceContinue}
                style={{
                  padding: '8px 16px', backgroundColor: '#0078d4', color: 'white', border: 'none',
                  borderRadius: '4px', cursor: 'pointer', fontSize: '13px', fontWeight: 600
                }}>
                Continuer quand même
              </button>
            </div>
          </div>
        )}
      </div>
    );
  }

  // Show error if initialization failed
  if (initializationError) {
    return (
      <div style={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        height: '100vh',
        backgroundColor: '#ffebee',
        fontFamily: 'Segoe UI, sans-serif'
      }}>
        <div style={{ textAlign: 'center', maxWidth: '500px' }}>
          <div style={{
            fontSize: '48px',
            marginBottom: '20px'
          }}>❌</div>
          <h2 style={{ margin: '0 0 10px 0', color: '#d32f2f' }}>
            Connection Error
          </h2>
          <p style={{ color: '#666', margin: 0 }}>
            {initializationError}
          </p>
          <p style={{ color: '#999', margin: '10px 0 0 0', fontSize: '12px' }}>
            Please refresh the page or contact your administrator
          </p>
        </div>
      </div>
    );
  }

  // Render children when initialized
  return (
    <SharePointContext.Provider value={contextValue}>
      {children}
    </SharePointContext.Provider>
  );
};

/**
 * Custom hook pour accéder au contexte SharePoint
 */
export function useSharePointContext(): ISharePointContextValue {
  const context = React.useContext(SharePointContext);
  if (!context) {
    throw new Error('useSharePointContext must be used within SharePointProvider');
  }
  return context;
}
