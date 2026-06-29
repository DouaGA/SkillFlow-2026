import * as React from 'react';
import { ICertificatValidationProps } from './ICertificatValidationProps';
import { XCircle, CheckCircle } from 'lucide-react';

export default function CertificatValidation({ certificat, onClose, onValidate, onReject }: ICertificatValidationProps): JSX.Element {
  return (
    <div style={modalOverlayStyle} onClick={onClose}>
      <div style={modalContentStyle} onClick={(e) => e.stopPropagation()}>
        <button style={closeButtonStyle} onClick={onClose}>×</button>
        <h2 style={{ marginTop: 0, color: '#d13438' }}>Validation certificat</h2>
        <div style={{ marginBottom: '20px' }}>
          <p><strong>Employé :</strong> {certificat.EmployeNom} ({certificat.EmployeEmail})</p>
          <p><strong>Certificat :</strong> {certificat.Title}</p>
          <p><strong>Organisme :</strong> {certificat.OrganismeEmetteur}</p>
          <p><strong>Date d'obtention :</strong> {new Date(certificat.DateObtention).toLocaleDateString('fr-FR')}</p>
          <p><strong>Date d'expiration :</strong> {certificat.DateExpiration ? new Date(certificat.DateExpiration).toLocaleDateString('fr-FR') : 'Non spécifiée'}</p>
          <p><strong>Confiance IA :</strong> <span style={{ fontWeight: 'bold', color: '#d13438' }}>{certificat.ConfianceIA}%</span></p>
        </div>
        <div style={{ textAlign: 'center', marginBottom: '20px' }}>
          <a href={certificat.LienCertificat} target="_blank" rel="noopener noreferrer" style={{ color: '#d13438' }}>Voir le certificat original</a>
        </div>
        <div style={{ display: 'flex', justifyContent: 'center', gap: '15px' }}>
          <button onClick={() => onReject(certificat.Id ?? 0)} style={rejectButtonStyle}><XCircle size={18} style={{display: 'inline-block', marginRight: '6px'}} /> Rejeter</button>
          <button onClick={() => onValidate(certificat.Id ?? 0)} style={validateButtonStyle}><CheckCircle size={18} style={{display: 'inline-block', marginRight: '6px'}} /> Valider</button>
        </div>
      </div>
    </div>
  );
}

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
  zIndex: 1000
};

const modalContentStyle: React.CSSProperties = {
  backgroundColor: 'white',
  padding: '30px',
  borderRadius: '8px',
  maxWidth: '500px',
  width: '90%',
  position: 'relative'
};

const closeButtonStyle: React.CSSProperties = {
  position: 'absolute',
  top: '15px',
  right: '15px',
  background: 'none',
  border: 'none',
  fontSize: '20px',
  cursor: 'pointer'
};

const rejectButtonStyle = {
  padding: '10px 20px',
  backgroundColor: '#f44336',
  color: 'white',
  border: 'none',
  borderRadius: '5px',
  cursor: 'pointer'
};

const validateButtonStyle = {
  padding: '10px 20px',
  backgroundColor: '#4caf50',
  color: 'white',
  border: 'none',
  borderRadius: '5px',
  cursor: 'pointer'
};
