import * as React from 'react';
import { WebPartContext } from '@microsoft/sp-webpart-base';
import { BackendInitializer } from '../../../shared/services/index';

interface SharePointContextType {
  initialized: boolean;
  error: string | null;
  context: WebPartContext | null;
}

export const SharePointContext = React.createContext<SharePointContextType>({
  initialized: false,
  error: null,
  context: null
});

interface SharePointProviderProps {
  context: WebPartContext;
  children: React.ReactNode;
}

export function SharePointProvider({ context, children }: SharePointProviderProps): JSX.Element {
  const [state, setState] = React.useState<SharePointContextType>({
    initialized: false,
    error: null,
    context
  });

  React.useEffect(() => {
    const initializeBackend = async (): Promise<void> => {
      try {
        console.log('🔄 Initializing SharePoint backend...');
        const result = await BackendInitializer.initialize(context);
        
        if (result.success) {
          console.log('✅ SharePoint backend initialized successfully');
          setState((prev) => ({
            ...prev,
            initialized: true,
            error: null
          }));
        } else {
          console.error('❌ Backend initialization failed:', result.message);
          setState((prev) => ({
            ...prev,
            initialized: false,
            error: result.message
          }));
        }
      } catch (error) {
        const errorMsg = error instanceof Error ? error.message : 'Unknown error';
        console.error('❌ Error initializing backend:', error);
        setState((prev) => ({
          ...prev,
            initialized: false,
          error: `Initialization error: ${errorMsg}`
        }));
      }
    };

    void initializeBackend();
  }, [context]);

  return (
    <SharePointContext.Provider value={state}>
      {state.error && (
        <div style={{
          padding: '15px',
          marginBottom: '15px',
          color: '#d32f2f',
          backgroundColor: '#ffebee',
          borderRadius: '4px',
          border: '1px solid #ef5350'
        }}>
          <strong>⚠️ Initialization Error:</strong> {state.error}
        </div>
      )}
      {!state.initialized ? (
        <div style={{
          padding: '40px',
          textAlign: 'center',
          color: '#666'
        }}>
          <div style={{ fontSize: '18px', marginBottom: '10px' }}>
            🔄 Initializing SharePoint connection...
          </div>
          <div style={{ fontSize: '14px', color: '#999' }}>
            Please wait while we connect to your data.
          </div>
        </div>
      ) : (
        children
      )}
    </SharePointContext.Provider>
  );
}

export function useSharePointContext(): SharePointContextType {
  const context = React.useContext(SharePointContext);
  if (!context) {
    throw new Error('useSharePointContext must be used within SharePointProvider');
  }
  return context;
}
