/**
 * SessionRequestCard.tsx
 * Component pour afficher les demandes de session en attente (OPTION 1)
 * Permet au formateur d'accepter ou refuser une session proposée
 */

import * as React from 'react';
import { useState } from 'react';
import { ISession } from '../../../../shared/services/SessionService';
import { FormatorService } from '../../../../shared/services/FormatorService';
import { 
  Calendar, 
  Clock, 
  Users, 
  MapPin, 
  CheckCircle, 
  XCircle,
  AlertCircle
} from 'lucide-react';

export interface ISessionRequestCardProps {
  session: ISession;
  formateurId: number;
  onAccepted?: (session: ISession) => void;
  onRejected?: (session: ISession) => void;
}

export default function SessionRequestCard({
  session,
  formateurId,
  onAccepted,
  onRejected
}: ISessionRequestCardProps): JSX.Element {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showRejectForm, setShowRejectForm] = useState(false);
  const [rejectReason, setRejectReason] = useState('');

  const handleAccept = async () => {
    try {
      setIsLoading(true);
      setError(null);
      console.log(`✅ Accepting session proposal ${session.Id}...`);
      
      // We need to pass the formateur name too if possible, but let's try with ID first
      // Assuming FormatorService.acceptProposal handles the logic
      await FormatorService.acceptProposal(session.Id!, formateurId, "Formateur");
      
      console.log(`✅ Proposal accepted successfully`);
      onAccepted?.(session);
    } catch (err: any) {
      const errorMsg = err instanceof Error ? err.message : String(err);
      console.error('❌ Error accepting proposal:', errorMsg);
      setError(errorMsg);
    } finally {
      setIsLoading(false);
    }
  };

  const handleReject = async () => {
    if (!rejectReason.trim()) {
      setError('❌ Veuillez fournir une raison');
      return;
    }

    try {
      setIsLoading(true);
      setError(null);
      console.log(`❌ Rejecting session proposal ${session.Id}...`);
      
      await FormatorService.rejectProposal(session.Id!, rejectReason);
      
      console.log(`✅ Proposal rejected successfully`);
      onRejected?.(session);
    } catch (err: any) {
      const errorMsg = err instanceof Error ? err.message : String(err);
      console.error('❌ Error rejecting proposal:', errorMsg);
      setError(errorMsg);
    } finally {
      setIsLoading(false);
      setShowRejectForm(false);
    }
  };

  return (
    <div style={cardStyle}>
      {/* HEADER */}
      <div style={headerStyle}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <AlertCircle size={24} color="#ff9800" />
          <div>
            <h3 style={titleStyle}>{session.FormationTitre}</h3>
            <p style={subtitleStyle}>Demande en attente de votre confirmation</p>
          </div>
        </div>
      </div>

      {/* CONTENT */}
      <div style={contentStyle}>
        <div style={infoGridStyle}>
          {/* Date */}
          <div style={infoItemStyle}>
            <Calendar size={18} color="#2D3869" />
            <div>
              <p style={infoLabelStyle}>Dates</p>
              <p style={infoValueStyle}>
                {session.DateDebut} → {session.DateFin}
              </p>
            </div>
          </div>

          {/* Times */}
          <div style={infoItemStyle}>
            <Clock size={18} color="#2D3869" />
            <div>
              <p style={infoLabelStyle}>Horaires</p>
              <p style={infoValueStyle}>
                {session.HeureDebut} - {session.HeureFin}
              </p>
            </div>
          </div>

          {/* Location */}
          <div style={infoItemStyle}>
            <MapPin size={18} color="#2D3869" />
            <div>
              <p style={infoLabelStyle}>Lieu</p>
              <p style={infoValueStyle}>{session.Salle}</p>
            </div>
          </div>

          {/* Capacity */}
          <div style={infoItemStyle}>
            <Users size={18} color="#2D3869" />
            <div>
              <p style={infoLabelStyle}>Capacité</p>
              <p style={infoValueStyle}>{session.PlacesMax} participants max</p>
            </div>
          </div>
        </div>

        {/* INFO BOX: Benefits */}
        <div style={benefitsBoxStyle}>
          <h4 style={{ margin: '0 0 12px 0', color: '#2D3869', fontSize: '13px', fontWeight: 700 }}>
            💰 Votre gain potentiel:
          </h4>
          <ul style={{ margin: 0, paddingLeft: '20px', fontSize: '13px', color: '#555' }}>
            <li>10€ par participant inscrit</li>
            <li>Bonus qualité basé sur scores des étudiants</li>
            <li>Badges et reconnaissance (Formateur Bronze, Argent, Or, etc.)</li>
            <li>Budget virtuel à utiliser pour formations ou équipement</li>
          </ul>
        </div>

        {/* ERROR ALERT */}
        {error && (
          <div style={errorAlertStyle}>
            <p style={{ margin: 0, color: '#d13438', fontSize: '13px' }}>{error}</p>
          </div>
        )}
      </div>

      {/* ACTIONS */}
      <div style={actionsStyle}>
        {!showRejectForm ? (
          <>
            <button
              onClick={handleAccept}
              disabled={isLoading}
              style={{...acceptButtonStyle, opacity: isLoading ? 0.6 : 1}}
            >
              <CheckCircle size={18} />
              {isLoading ? 'Traitement...' : 'Accepter'}
            </button>
            <button
              onClick={() => setShowRejectForm(true)}
              disabled={isLoading}
              style={{...rejectButtonStyle, opacity: isLoading ? 0.6 : 1}}
            >
              <XCircle size={18} />
              Refuser
            </button>
          </>
        ) : (
          <div style={rejectFormStyle}>
            <label style={{ display: 'block', marginBottom: '8px', fontSize: '13px', fontWeight: 700, color: '#2D3869' }}>
              Raison du refus *
            </label>
            <textarea
              value={rejectReason}
              onChange={(e) => setRejectReason(e.target.value)}
              placeholder="Expliquez brièvement pourquoi vous refusez cette session..."
              style={textareaStyle}
              disabled={isLoading}
            />
            <div style={{ display: 'flex', gap: '12px', marginTop: '12px' }}>
              <button
                onClick={handleReject}
                disabled={isLoading || !rejectReason.trim()}
                style={{...confirmRejectButtonStyle, opacity: isLoading ? 0.6 : 1}}
              >
                {isLoading ? 'Traitement...' : 'Confirmer refus'}
              </button>
              <button
                onClick={() => {
                  setShowRejectForm(false);
                  setRejectReason('');
                }}
                disabled={isLoading}
                style={cancelButtonStyle}
              >
                Annuler
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════
// STYLES
// ═══════════════════════════════════════════════════════════════

const cardStyle: React.CSSProperties = {
  backgroundColor: 'white',
  borderRadius: '12px',
  border: '1px solid #e8eef7',
  boxShadow: '0 2px 8px rgba(0, 0, 0, 0.08)',
  overflow: 'hidden',
  marginBottom: '16px',
  animation: 'slideIn 0.3s ease-out'
};

const headerStyle: React.CSSProperties = {
  padding: '16px 20px',
  backgroundColor: '#fff9e6',
  borderBottom: '1px solid #ffe8a8',
  display: 'flex',
  justifyContent: 'space-between',
  alignItems: 'center'
};

const titleStyle: React.CSSProperties = {
  margin: 0,
  fontSize: '16px',
  fontWeight: 700,
  color: '#2D3869'
};

const subtitleStyle: React.CSSProperties = {
  margin: '4px 0 0 0',
  fontSize: '12px',
  color: '#ff9800',
  fontWeight: 600
};

const contentStyle: React.CSSProperties = {
  padding: '20px'
};

const infoGridStyle: React.CSSProperties = {
  display: 'grid',
  gridTemplateColumns: '1fr 1fr',
  gap: '16px',
  marginBottom: '16px'
};

const infoItemStyle: React.CSSProperties = {
  display: 'flex',
  gap: '12px',
  alignItems: 'flex-start'
};

const infoLabelStyle: React.CSSProperties = {
  margin: 0,
  fontSize: '11px',
  fontWeight: 700,
  color: '#707EAE',
  textTransform: 'uppercase'
};

const infoValueStyle: React.CSSProperties = {
  margin: '4px 0 0 0',
  fontSize: '13px',
  color: '#2D3869',
  fontWeight: 600
};

const benefitsBoxStyle: React.CSSProperties = {
  backgroundColor: '#e8f5e9',
  border: '1px solid #c8e6c9',
  borderRadius: '8px',
  padding: '12px',
  marginBottom: '12px'
};

const errorAlertStyle: React.CSSProperties = {
  backgroundColor: '#ffebee',
  border: '1px solid #ffcdd2',
  borderRadius: '8px',
  padding: '12px',
  marginTop: '12px'
};

const actionsStyle: React.CSSProperties = {
  padding: '16px 20px',
  borderTop: '1px solid #e8eef7',
  display: 'flex',
  gap: '12px',
  justifyContent: 'flex-end'
};

const acceptButtonStyle: React.CSSProperties = {
  display: 'flex',
  alignItems: 'center',
  gap: '8px',
  padding: '10px 20px',
  borderRadius: '8px',
  border: 'none',
  backgroundColor: '#2e7d32',
  color: 'white',
  fontWeight: 600,
  fontSize: '13px',
  cursor: 'pointer',
  transition: 'background-color 0.2s'
};

const rejectButtonStyle: React.CSSProperties = {
  display: 'flex',
  alignItems: 'center',
  gap: '8px',
  padding: '10px 20px',
  borderRadius: '8px',
  border: '1px solid #d13438',
  backgroundColor: 'white',
  color: '#d13438',
  fontWeight: 600,
  fontSize: '13px',
  cursor: 'pointer',
  transition: 'background-color 0.2s'
};

const rejectFormStyle: React.CSSProperties = {
  backgroundColor: '#fafafa',
  padding: '12px',
  borderRadius: '8px',
  marginTop: '12px'
};

const textareaStyle: React.CSSProperties = {
  width: '100%',
  padding: '10px',
  borderRadius: '6px',
  border: '1px solid #e0e5f2',
  fontSize: '12px',
  fontFamily: 'inherit',
  resize: 'vertical',
  minHeight: '80px',
  boxSizing: 'border-box'
};

const confirmRejectButtonStyle: React.CSSProperties = {
  flex: 1,
  padding: '10px',
  borderRadius: '6px',
  border: 'none',
  backgroundColor: '#d13438',
  color: 'white',
  fontWeight: 600,
  fontSize: '12px',
  cursor: 'pointer'
};

const cancelButtonStyle: React.CSSProperties = {
  flex: 1,
  padding: '10px',
  borderRadius: '6px',
  border: '1px solid #e0e5f2',
  backgroundColor: 'white',
  color: '#707EAE',
  fontWeight: 600,
  fontSize: '12px',
  cursor: 'pointer'
};
