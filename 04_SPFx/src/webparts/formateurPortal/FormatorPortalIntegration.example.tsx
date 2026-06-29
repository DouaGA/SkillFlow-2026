/**
 * EXEMPLE D'INTÉGRATION DANS LE PORTAIL FORMATEUR
 * 
 * Ce fichier montre comment ajouter SessionRequestCard et BadgesDisplay
 * au portail formateur existant.
 */

import * as React from 'react';
import { useState, useEffect } from 'react';
import { SessionService } from '@/shared/services/SessionService';
import SessionRequestCard from './components/SessionRequest/SessionRequestCard';
import BadgesDisplay from './components/Badges/BadgesDisplay';
import { ISession } from '@/shared/types';

// ═══════════════════════════════════════════════════════════════════════════
// OPTION 1: Intégration dans un composant existant
// ═══════════════════════════════════════════════════════════════════════════

export interface IFormatorPortalProps {
  formateurId: number;
  formateurEmail: string;
  formateurName: string;
}

/**
 * Composant principal du portail formateur
 * À adapter selon votre structure actuelle
 */
export default function FormatorPortal({
  formateurId,
  formateurEmail,
  formateurName
}: IFormatorPortalProps): JSX.Element {
  const [activeTab, setActiveTab] = useState<'pending' | 'badges' | 'schedule'>('pending');
  const [pendingSessions, setPendingSessions] = useState<ISession[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Charger les sessions en attente au montage
  useEffect(() => {
    loadPendingSessions();
  }, [formateurId]);

  const loadPendingSessions = async () => {
    try {
      setLoading(true);
      setError(null);
      console.log(`📋 Loading pending sessions for formator ${formateurId}...`);
      
      const sessions = await SessionService.getPendingSessionsForFormator(formateurId);
      setPendingSessions(sessions);
      console.log(`✅ Loaded ${sessions.length} pending sessions`);
    } catch (err: any) {
      const errorMsg = err instanceof Error ? err.message : String(err);
      console.error('❌ Error loading sessions:', errorMsg);
      setError(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const handleSessionAccepted = (session: ISession) => {
    console.log(`✅ Session accepted:`, session.FormationTitre);
    // Retirer de la liste des sessions en attente
    setPendingSessions(prev => prev.filter(s => s.Id !== session.Id));
    // Optionnel: Afficher un toast de succès
  };

  const handleSessionRejected = (session: ISession) => {
    console.log(`❌ Session rejected:`, session.FormationTitre);
    // Retirer de la liste des sessions en attente
    setPendingSessions(prev => prev.filter(s => s.Id !== session.Id));
    // Optionnel: Afficher un toast de succès
  };

  return (
    <div style={containerStyle}>
      {/* HEADER */}
      <div style={headerStyle}>
        <h1 style={titleStyle}>🎓 Portail Formateur</h1>
        <p style={subtitleStyle}>Bienvenue, {formateurName}</p>
      </div>

      {/* TABS */}
      <div style={tabsContainerStyle}>
        <button
          onClick={() => setActiveTab('pending')}
          style={{
            ...tabButtonStyle,
            ...(activeTab === 'pending' ? tabButtonActiveStyle : {})
          }}
        >
          📋 Demandes en attente
          {pendingSessions.length > 0 && (
            <span style={badgeStyle}>{pendingSessions.length}</span>
          )}
        </button>
        <button
          onClick={() => setActiveTab('badges')}
          style={{
            ...tabButtonStyle,
            ...(activeTab === 'badges' ? tabButtonActiveStyle : {})
          }}
        >
          🏅 Badges & Récompenses
        </button>
        <button
          onClick={() => setActiveTab('schedule')}
          style={{
            ...tabButtonStyle,
            ...(activeTab === 'schedule' ? tabButtonActiveStyle : {})
          }}
        >
          📅 Calendrier
        </button>
      </div>

      {/* CONTENT */}
      <div style={contentStyle}>
        {/* TAB 1: PENDING SESSIONS (OPTION 1) */}
        {activeTab === 'pending' && (
          <div>
            <h2 style={sectionTitleStyle}>📋 Demandes de Session en Attente</h2>
            
            {error && (
              <div style={errorBoxStyle}>
                ❌ Erreur: {error}
              </div>
            )}

            {loading ? (
              <div style={{ padding: '20px', textAlign: 'center', color: '#707EAE' }}>
                ⏳ Chargement...
              </div>
            ) : pendingSessions.length === 0 ? (
              <div style={emptyStateStyle}>
                <p style={{ fontSize: '48px', margin: '0 0 12px 0' }}>✅</p>
                <p style={{ margin: 0, fontSize: '16px', color: '#2D3869', fontWeight: 600 }}>
                  Pas de demande en attente
                </p>
                <p style={{ margin: '4px 0 0 0', fontSize: '13px', color: '#707EAE' }}>
                  Vous êtes à jour! Les prochaines demandes apparaîtront ici.
                </p>
              </div>
            ) : (
              <div>
                {pendingSessions.map(session => (
                  <SessionRequestCard
                    key={session.Id}
                    session={session}
                    formateurId={formateurId}
                    onAccepted={handleSessionAccepted}
                    onRejected={handleSessionRejected}
                  />
                ))}
              </div>
            )}
          </div>
        )}

        {/* TAB 2: BADGES & REWARDS (OPTION 3) */}
        {activeTab === 'badges' && (
          <div>
            <BadgesDisplay
              formateurId={formateurId}
              formateurEmail={formateurEmail}
            />
          </div>
        )}

        {/* TAB 3: SCHEDULE (existing) */}
        {activeTab === 'schedule' && (
          <div>
            <h2 style={sectionTitleStyle}>📅 Mon Calendrier de Sessions</h2>
            {/* Intégrer votre composant de calendrier existant */}
            <p style={{ color: '#707EAE' }}>À intégrer avec votre calendrier existant...</p>
          </div>
        )}
      </div>
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════════════════
// OPTION 2: Composant standalone pour sessions en attente
// ═══════════════════════════════════════════════════════════════════════════

export function SessionRequestsSection({
  formateurId
}: {
  formateurId: number;
}): JSX.Element {
  const [pendingSessions, setPendingSessions] = useState<ISession[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadSessions();
  }, [formateurId]);

  const loadSessions = async () => {
    try {
      const sessions = await SessionService.getPendingSessionsForFormator(formateurId);
      setPendingSessions(sessions);
    } catch (err) {
      console.error('Error loading sessions:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Chargement...</div>;

  return (
    <div>
      {pendingSessions.length > 0 ? (
        pendingSessions.map(session => (
          <SessionRequestCard
            key={session.Id}
            session={session}
            formateurId={formateurId}
            onAccepted={() => loadSessions()}
            onRejected={() => loadSessions()}
          />
        ))
      ) : (
        <p>Aucune demande en attente</p>
      )}
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════════════════
// OPTION 3: Widget standalone pour badges
// ═══════════════════════════════════════════════════════════════════════════

export function BadgesWidget({
  formateurId,
  formateurEmail
}: {
  formateurId: number;
  formateurEmail: string;
}): JSX.Element {
  return (
    <div style={{ marginBottom: '20px' }}>
      <BadgesDisplay
        formateurId={formateurId}
        formateurEmail={formateurEmail}
      />
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════════════════
// STYLES
// ═══════════════════════════════════════════════════════════════════════════

const containerStyle: React.CSSProperties = {
  maxWidth: '1200px',
  margin: '0 auto',
  backgroundColor: '#fafbfc',
  minHeight: '100vh',
  paddingBottom: '40px'
};

const headerStyle: React.CSSProperties = {
  backgroundColor: 'linear-gradient(135deg, #2D3869 0%, #4a5fa8 100%)',
  color: 'white',
  padding: '32px 20px',
  marginBottom: '24px',
  textAlign: 'center'
};

const titleStyle: React.CSSProperties = {
  margin: '0 0 8px 0',
  fontSize: '28px',
  fontWeight: 800
};

const subtitleStyle: React.CSSProperties = {
  margin: 0,
  fontSize: '14px',
  opacity: 0.9
};

const tabsContainerStyle: React.CSSProperties = {
  display: 'flex',
  gap: '12px',
  padding: '0 20px',
  marginBottom: '24px',
  borderBottom: '2px solid #e8eef7',
  overflowX: 'auto'
};

const tabButtonStyle: React.CSSProperties = {
  padding: '12px 20px',
  border: 'none',
  background: 'transparent',
  color: '#707EAE',
  fontWeight: 600,
  fontSize: '13px',
  cursor: 'pointer',
  borderBottom: '3px solid transparent',
  transition: 'all 0.2s',
  position: 'relative',
  whiteSpace: 'nowrap'
};

const tabButtonActiveStyle: React.CSSProperties = {
  color: '#2D3869',
  borderBottomColor: '#ff9800'
};

const badgeStyle: React.CSSProperties = {
  display: 'inline-flex',
  alignItems: 'center',
  justifyContent: 'center',
  minWidth: '20px',
  height: '20px',
  marginLeft: '8px',
  borderRadius: '10px',
  backgroundColor: '#ff9800',
  color: 'white',
  fontSize: '11px',
  fontWeight: 700
};

const contentStyle: React.CSSProperties = {
  padding: '20px',
  backgroundColor: 'white',
  borderRadius: '12px',
  margin: '0 20px'
};

const sectionTitleStyle: React.CSSProperties = {
  margin: '0 0 20px 0',
  fontSize: '18px',
  fontWeight: 700,
  color: '#2D3869',
  borderBottom: '2px solid #e8eef7',
  paddingBottom: '12px'
};

const errorBoxStyle: React.CSSProperties = {
  backgroundColor: '#ffebee',
  border: '1px solid #ffcdd2',
  borderRadius: '8px',
  padding: '12px',
  marginBottom: '16px',
  color: '#d13438'
};

const emptyStateStyle: React.CSSProperties = {
  textAlign: 'center',
  padding: '40px 20px',
  backgroundColor: '#f8fafc',
  borderRadius: '8px'
};

// ═══════════════════════════════════════════════════════════════════════════
// USAGE EXAMPLE
// ═══════════════════════════════════════════════════════════════════════════

/**
 * COMMENT UTILISER:
 * 
 * 1. COMPOSANT COMPLET (Recommandé):
 * 
 *    import FormatorPortal from './FormatorPortal';
 *    
 *    <FormatorPortal
 *      formateurId={12}
 *      formateurEmail="jean.dupont@company.com"
 *      formateurName="Jean Dupont"
 *    />
 * 
 * ─────────────────────────────────────────────────────────────
 * 
 * 2. SECTION STANDALONE (Sessions en attente):
 * 
 *    import { SessionRequestsSection } from './FormatorPortal';
 *    
 *    // Dans un composant existant:
 *    <SessionRequestsSection formateurId={12} />
 * 
 * ─────────────────────────────────────────────────────────────
 * 
 * 3. WIDGET STANDALONE (Badges):
 * 
 *    import { BadgesWidget } from './FormatorPortal';
 *    
 *    // Dans un composant existant:
 *    <BadgesWidget
 *      formateurId={12}
 *      formateurEmail="jean.dupont@company.com"
 *    />
 * 
 * ─────────────────────────────────────────────────────────────
 */
