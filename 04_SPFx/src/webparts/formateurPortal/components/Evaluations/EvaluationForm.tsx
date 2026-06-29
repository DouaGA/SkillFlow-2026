import * as React from 'react';
import { useState } from 'react';
import { IEvaluationFormProps } from './IEvaluationFormProps';

// Styles moved to the top to satisfy @typescript-eslint/no-use-before-define
const modalOverlayStyle: React.CSSProperties = {
  position: 'fixed',
  top: 0,
  left: 0,
  right: 0,
  bottom: 0,
  backgroundColor: 'rgba(0,0,0,0.5)',
  display: 'flex',
  justifyContent: 'center',
  alignItems: 'center',
  zIndex: 1000,
  backdropFilter: 'blur(4px)'
};

const modalContentStyle: React.CSSProperties = {
  backgroundColor: 'white',
  borderRadius: '24px',
  padding: '32px',
  maxWidth: '500px',
  width: '90%',
  maxHeight: '80vh',
  overflowY: 'auto',
  position: 'relative',
  boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)'
};

const closeButtonStyle: React.CSSProperties = {
  position: 'absolute',
  top: '20px',
  right: '20px',
  background: '#F4F7FE',
  border: 'none',
  borderRadius: '50%',
  width: '36px',
  height: '36px',
  cursor: 'pointer',
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'center',
  color: '#A3AED0'
};

const titleStyle: React.CSSProperties = {
  margin: '0 0 8px 0',
  fontSize: '24px',
  fontWeight: 800,
  color: '#1B2559'
};

const infoStyle: React.CSSProperties = {
  backgroundColor: '#F4F7FE',
  padding: '16px',
  borderRadius: '16px',
  marginBottom: '24px',
  border: '1px solid #E9EDF7'
};

const formGroupStyle: React.CSSProperties = {
  marginBottom: '20px'
};

const labelStyle: React.CSSProperties = {
  display: 'block',
  marginBottom: '8px',
  fontSize: '13px',
  fontWeight: 800,
  color: '#1B2559'
};

const selectStyle: React.CSSProperties = {
  width: '100%',
  padding: '12px 16px',
  borderRadius: '12px',
  border: '2px solid #E9EDF7',
  backgroundColor: '#F4F7FE',
  fontSize: '14px',
  outline: 'none',
  fontWeight: 600,
  color: '#1B2559'
};

const noteContainerStyle: React.CSSProperties = {
  display: 'flex',
  gap: '12px',
  justifyContent: 'center'
};

const noteButtonStyle = (isActive: boolean): React.CSSProperties => ({
  width: '48px',
  height: '48px',
  borderRadius: '14px',
  backgroundColor: isActive ? '#4318FF' : '#F4F7FE',
  color: isActive ? 'white' : '#1B2559',
  border: 'none',
  cursor: 'pointer',
  fontSize: '18px',
  fontWeight: 800,
  transition: 'all 0.2s',
  boxShadow: isActive ? '0 10px 20px rgba(67, 24, 255, 0.2)' : 'none'
});

const textareaStyle: React.CSSProperties = {
  width: '100%',
  padding: '12px 16px',
  borderRadius: '12px',
  border: '2px solid #E9EDF7',
  backgroundColor: '#F4F7FE',
  fontSize: '14px',
  fontFamily: 'inherit',
  resize: 'none',
  outline: 'none',
  fontWeight: 500,
  color: '#1B2559',
  minHeight: '100px'
};

const buttonGroupStyle: React.CSSProperties = {
  display: 'grid',
  gridTemplateColumns: '1fr 1.5fr',
  gap: '12px',
  marginTop: '24px'
};

const cancelButtonStyle: React.CSSProperties = {
  padding: '14px',
  backgroundColor: '#F4F7FE',
  border: 'none',
  borderRadius: '16px',
  cursor: 'pointer',
  fontSize: '14px',
  fontWeight: 800,
  color: '#1B2559'
};

const submitButtonStyle: React.CSSProperties = {
  padding: '14px',
  background: 'linear-gradient(135deg, #4318FF 0%, #3311DB 100%)',
  color: 'white',
  border: 'none',
  borderRadius: '16px',
  cursor: 'pointer',
  fontSize: '14px',
  fontWeight: 800,
  boxShadow: '0 10px 20px rgba(67, 24, 255, 0.2)'
};

export default function EvaluationForm({ session, onClose }: IEvaluationFormProps): JSX.Element {
  const [selectedParticipant, setSelectedParticipant] = useState<number | null>(null);
  const [note, setNote] = useState<number>(5);
  const [commentaire, setCommentaire] = useState<string>('');

  const handleSubmit = (): void => {
    if (selectedParticipant === null) {
      alert('Veuillez sélectionner un participant');
      return;
    }

    const evaluation = {
      sessionId: session.id,
      participantId: selectedParticipant,
      note,
      commentaire,
      date: new Date().toISOString()
    };

    console.log('Évaluation soumise:', evaluation);
    alert('✅ Évaluation enregistrée !');
    onClose();
  };

  return (
    <div style={modalOverlayStyle} onClick={onClose}>
      <div style={modalContentStyle} onClick={(e) => e.stopPropagation()}>
        <button style={closeButtonStyle} onClick={onClose}>×</button>

        <h2 style={titleStyle}>Évaluer la session</h2>
        <p style={{ color: '#A3AED0', fontSize: '14px', fontWeight: 600, marginBottom: '20px' }}>
          Attribuez une note et un commentaire à chaque participant
        </p>
        
        <div style={infoStyle}>
          <p style={{ margin: 0, fontWeight: 800, color: '#1B2559' }}>{session.titre}</p>
          <p style={{ margin: '4px 0 0 0', fontSize: '12px', fontWeight: 600, color: '#A3AED0' }}>
            {new Date(session.date).toLocaleDateString('fr-FR')}
          </p>
        </div>

        {/* Sélection du participant */}
        <div style={formGroupStyle}>
          <label style={labelStyle}>Participant *</label>
          <select
            value={selectedParticipant || ''}
            onChange={(e) => setSelectedParticipant(Number(e.target.value))}
            style={selectStyle}
          >
            <option value="">Choisir un participant...</option>
            {session.participants?.map((p: any) => (
              <option key={p.id} value={p.id}>
                {p.nom}
              </option>
            ))}
          </select>
        </div>

        {/* Note */}
        <div style={formGroupStyle}>
          <label style={labelStyle}>Note (1-5) *</label>
          <div style={noteContainerStyle}>
            {[1, 2, 3, 4, 5].map(n => (
              <button
                key={n}
                type="button"
                onClick={() => setNote(n)}
                style={noteButtonStyle(note === n)}
              >
                {n}
              </button>
            ))}
          </div>
        </div>

        {/* Commentaire */}
        <div style={formGroupStyle}>
          <label style={labelStyle}>Commentaire</label>
          <textarea
            value={commentaire}
            onChange={(e) => setCommentaire(e.target.value)}
            style={textareaStyle}
            placeholder="Votre retour sur la session de l'apprenant..."
            rows={4}
          />
        </div>

        {/* Boutons */}
        <div style={buttonGroupStyle}>
          <button onClick={onClose} style={cancelButtonStyle}>
            Annuler
          </button>
          <button onClick={handleSubmit} style={submitButtonStyle}>
            Enregistrer l'évaluation
          </button>
        </div>
      </div>
    </div>
  );
}

