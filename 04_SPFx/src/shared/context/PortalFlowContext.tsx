import * as React from 'react';
import { createContext, useContext, useState, useCallback } from 'react';

/**
 * PortalFlowContext
 * Gère une pile de navigation (stack) pour permettre une navigation intelligente 
 * sans barre de navigation fixe (Back & Go).
 */

interface IPortalFlowContext {
  viewStack: string[];
  currentView: string;
  viewData: any;
  pushView: (viewId: string, data?: any) => void;
  popView: () => void;
  goHome: () => void;
}

const PortalFlowContext = createContext<IPortalFlowContext | undefined>(undefined);

export const PortalFlowProvider: React.FC<{ initialView: string; children: React.ReactNode }> = ({ initialView, children }) => {
  const [viewStack, setViewStack] = useState<string[]>([initialView]);
  const [viewDataMap, setViewDataMap] = useState<Record<string, any>>({});

  const pushView = useCallback((viewId: string, data?: any) => {
    // Always update the data map: set data if provided, clear it if not
    // This prevents stale viewData (e.g. editMode) from a previous navigation
    setViewDataMap(prev => ({ ...prev, [viewId]: data || null }));
    setViewStack(prev => [...prev, viewId]);
  }, []);

  const popView = useCallback(() => {
    setViewStack(prev => (prev.length > 1 ? prev.slice(0, -1) : prev));
  }, []);

  const goHome = useCallback(() => {
    setViewStack([initialView]);
  }, [initialView]);

  const currentView = viewStack[viewStack.length - 1];

  return (
    <PortalFlowContext.Provider value={{ 
      viewStack, 
      currentView, 
      viewData: viewDataMap[currentView] || null,
      pushView, 
      popView, 
      goHome 
    }}>
      {children}
    </PortalFlowContext.Provider>
  );
};

export const usePortalFlow = (): IPortalFlowContext => {
  const context = useContext(PortalFlowContext);
  if (!context) {
    throw new Error('usePortalFlow must be used within a PortalFlowProvider');
  }
  return context;
};
