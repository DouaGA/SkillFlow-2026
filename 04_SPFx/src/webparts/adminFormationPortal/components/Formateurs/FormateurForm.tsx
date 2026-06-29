// @ts-nocheck
/**
 * FormateurForm - Formulaire de profil formateur
 * Utilise IEmploye (PascalCase) depuis @/shared/types
 */
import * as React from 'react';
import { useState } from 'react';
import { IFormateurFormProps } from './IFormateurFormProps';
import { IEmploye } from '@/shared/types';

const modalOverlayStyle: React.CSSProperties = {
  position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
  backgroundColor: 'rgba(0,0,0,0.5)', display: 'flex',
  justifyContent: 'center', alignItems: 'center', zIndex: 1000
};
const modalContentStyle: React.CSSProperties = {
  backgroundColor: 'white', padding: '30px', borderRadius: '8px',
  maxWidth: '600px', width: '90%', maxHeight: '85vh', overflowY: 'auto', position: 'relative'
};
const closeButtonStyle: React.CSSProperties = {
  position: 'absolute', top: '15px', right: '15px',
  background: 'none', border: 'none', fontSize: '24px', cursor: 'pointer', color: '#666'
};
const formGroupStyle: React.CSSProperties = { marginBottom: '15px' };
const labelStyle: React.CSSProperties = { display: 'block', fontSize: '13px', fontWeight: 600, marginBottom: '5px', color: '#495057' };
const inputStyle: React.CSSProperties = {
  width: '100%', padding: '8px 12px', border: '1px solid #ddd',
  borderRadius: '4px', marginTop: '2px', boxSizing: 'border-box', fontSize: '14px'
};
const buttonGroupStyle: React.CSSProperties = {
  display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '20px', paddingTop: '15px',
  borderTop: '1px solid #eee'
};
const cancelButtonStyle: React.CSSProperties = {
  padding: '10px 20px', backgroundColor: '#f0f0f0',
  border: 'none', borderRadius: '4px', cursor: 'pointer'
};
const submitButtonStyle: React.CSSProperties = {
  padding: '10px 20px', backgroundColor: '#d13438',
  color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer'
};

export default function FormateurForm({ formateur, onSave, onCancel }: IFormateurFormProps): JSX.Element {
  const [formData, setFormData] = useState<IEmploye>(formateur || {
    FullName: '',
    Email: '',
    Specialites: '',
    ExpertiseLevel: 'Intermédiaire',
    Bio: '',
    JobTitle: '',
    IsFormateur: true
  });

  const handleSubmit = (e: React.FormEvent): void => {
    e.preventDefault();
    onSave(formData);
  };

  return (
    <div style={modalOverlayStyle} onClick={onCancel}>
      <div style={modalContentStyle} onClick={(e) => e.stopPropagation()}>
        <button style={closeButtonStyle} onClick={onCancel}>×</button>
        <h2 style={{ marginTop: 0, color: '#333' }}>
          {formateur ? '✏️ Profil' : '➕ Nouveau'} Formateur
        </h2>
        <form onSubmit={handleSubmit}>
          <div style={formGroupStyle}>
            <label style={labelStyle}>Nom Complet *</label>
            <input
              type="text"
              value={formData.FullName}
              onChange={(e) => setFormData({...formData, FullName: e.target.value})}
              style={inputStyle}
              required
            />
          </div>

          <div style={formGroupStyle}>
            <label style={labelStyle}>Email SharePoint *</label>
            <input
              type="email"
              value={formData.Email}
              onChange={(e) => setFormData({...formData, Email: e.target.value})}
              style={inputStyle}
              placeholder="user@tenant.onmicrosoft.com"
              required
            />
          </div>

          <div style={formGroupStyle}>
            <label style={labelStyle}>Titre du poste</label>
            <input
              type="text"
              value={formData.JobTitle}
              onChange={(e) => setFormData({...formData, JobTitle: e.target.value})}
              style={inputStyle}
              placeholder="ex: Senior Developer, Architect"
            />
          </div>

          <div style={formGroupStyle}>
            <label style={labelStyle}>Spécialités (séparées par des virgules)</label>
            <input
              type="text"
              value={formData.Specialites}
              onChange={(e) => setFormData({...formData, Specialites: e.target.value})}
              style={inputStyle}
              placeholder="ex: Python, React, SharePoint, Azure"
            />
          </div>

          <div style={formGroupStyle}>
            <label style={labelStyle}>Niveau d&apos;expertise</label>
            <select
              value={formData.ExpertiseLevel}
              onChange={(e) => setFormData({...formData, ExpertiseLevel: e.target.value})}
              style={inputStyle}
            >
              <option value="Débutant">Débutant</option>
              <option value="Intermédiaire">Intermédiaire</option>
              <option value="Avancé">Avancé</option>
              <option value="Expert">Expert</option>
            </select>
          </div>

          <div style={formGroupStyle}>
            <label style={labelStyle}>Biographie / Expérience</label>
            <textarea
              value={formData.Bio}
              onChange={(e) => setFormData({...formData, Bio: e.target.value})}
              style={{...inputStyle, minHeight: '80px'}}
              placeholder="Décrivez brièvement le parcours du formateur..."
            />
          </div>

          <div style={buttonGroupStyle}>
            <button type="button" onClick={onCancel} style={cancelButtonStyle}>Annuler</button>
            <button type="submit" style={submitButtonStyle}>
              {formateur ? '💾 Enregistrer' : '✅ Créer'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
