/**
 * FormationForm - Formulaire de création/modification de formation
 * Utilise IFormation (PascalCase) depuis @/shared/types
 */
import * as React from 'react';
import { useState } from 'react';
import { IFormationFormProps } from './IFormationFormProps';
import { type IFormation } from '@/shared/types';

const modalOverlayStyle: React.CSSProperties = {
  position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
  backgroundColor: 'rgba(0,0,0,0.5)', display: 'flex',
  justifyContent: 'center', alignItems: 'center', zIndex: 1000
};
const modalContentStyle: React.CSSProperties = {
  backgroundColor: 'white', padding: '30px', borderRadius: '8px',
  maxWidth: '680px', width: '90%', maxHeight: '85vh', overflowY: 'auto', position: 'relative'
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

export default function FormationForm({ formation, onSave, onCancel }: IFormationFormProps): JSX.Element {
  const [formData, setFormData] = useState<IFormation>(formation || {
    Title: '',
    Code: '',
    Description: '',
    Domaine: 'Technique',
    Niveau: 'Débutant',
    DureeJours: 3,
    Prix: 1000,
    PlacesDisponibles: 10,
    Actif: true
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
          {formation ? '✏️ Modifier' : '➕ Nouvelle'} formation
        </h2>
        <form onSubmit={handleSubmit}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '15px' }}>
            <div style={formGroupStyle}>
              <label style={labelStyle}>Code *</label>
              <input
                type="text"
                value={formData.Code}
                onChange={(e) => setFormData({...formData, Code: e.target.value})}
                style={inputStyle}
                placeholder="ex: PYT-101"
                required
              />
            </div>
            <div style={formGroupStyle}>
              <label style={labelStyle}>Titre *</label>
              <input
                type="text"
                value={formData.Title}
                onChange={(e) => setFormData({...formData, Title: e.target.value})}
                style={inputStyle}
                placeholder="Nom de la formation"
                required
              />
            </div>
          </div>

          <div style={formGroupStyle}>
            <label style={labelStyle}>Description</label>
            <textarea
              value={formData.Description}
              onChange={(e) => setFormData({...formData, Description: e.target.value})}
              style={{...inputStyle, minHeight: '80px', resize: 'vertical'}}
              placeholder="Description détaillée de la formation"
            />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '15px' }}>
            <div style={formGroupStyle}>
              <label style={labelStyle}>Durée (jours)</label>
              <input
                type="number"
                value={formData.DureeJours}
                onChange={(e) => setFormData({...formData, DureeJours: parseInt(e.target.value) || 1})}
                style={inputStyle}
                min="1"
                max="365"
              />
            </div>
            <div style={formGroupStyle}>
              <label style={labelStyle}>Prix (DT)</label>
              <input
                type="number"
                value={formData.Prix}
                onChange={(e) => setFormData({...formData, Prix: parseInt(e.target.value) || 0})}
                style={inputStyle}
                min="0"
              />
            </div>
            <div style={formGroupStyle}>
              <label style={labelStyle}>Places disponibles</label>
              <input
                type="number"
                value={formData.PlacesDisponibles}
                onChange={(e) => setFormData({...formData, PlacesDisponibles: parseInt(e.target.value) || 1})}
                style={inputStyle}
                min="1"
              />
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px' }}>
            <div style={formGroupStyle}>
              <label style={labelStyle}>Domaine</label>
              <select
                value={formData.Domaine}
                onChange={(e) => setFormData({...formData, Domaine: e.target.value})}
                style={inputStyle}
              >
                <option value="IT">IT</option>
                <option value="Technique">Technique</option>
                <option value="Management">Management</option>
                <option value="Finance">Finance</option>
                <option value="Soft Skills">Soft Skills</option>
                <option value="Bureautique">Bureautique</option>
                <option value="Sales">Sales</option>
              </select>
            </div>
            <div style={formGroupStyle}>
              <label style={labelStyle}>Niveau</label>
              <select
                value={formData.Niveau}
                onChange={(e) => setFormData({...formData, Niveau: e.target.value})}
                style={inputStyle}
              >
                <option value="Débutant">Débutant</option>
                <option value="Intermédiaire">Intermédiaire</option>
                <option value="Avancé">Avancé</option>
                <option value="Expert">Expert</option>
              </select>
            </div>
          </div>

          <div style={formGroupStyle}>
            <label style={{ ...labelStyle, display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={formData.Actif}
                onChange={(e) => setFormData({...formData, Actif: e.target.checked})}
              />
              Formation active (visible dans le catalogue)
            </label>
          </div>

          <div style={formGroupStyle}>
            <label style={labelStyle}>Prérequis</label>
            <textarea
              value={formData.Prerequis || ''}
              onChange={(e) => setFormData({...formData, Prerequis: e.target.value})}
              style={{...inputStyle, minHeight: '60px'}}
              placeholder="Prérequis pour suivre cette formation"
            />
          </div>

          <div style={buttonGroupStyle}>
            <button type="button" onClick={onCancel} style={cancelButtonStyle}>Annuler</button>
            <button type="submit" style={submitButtonStyle}>
              {formation ? '💾 Modifier' : '✅ Créer'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
