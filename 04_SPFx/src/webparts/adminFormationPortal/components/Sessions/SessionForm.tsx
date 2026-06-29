// @ts-nocheck
import * as React from 'react';
import { useState } from 'react';
import { ISessionFormProps } from './ISessionFormProps';
import { type ISession } from '@/shared/types';
import { 
  X, 
  Save, 
  Calendar, 
  Clock, 
  MapPin, 
  Users, 
  BookOpen, 
  User,
  Info
} from 'lucide-react';

// ═══════════════════════════════════════════════════════════════
// VALIDATION UTILITIES
// ═══════════════════════════════════════════════════════════════

function validateSessionForm(data: ISession): string[] {
  const errors: string[] = [];
  
  // Required fields
  if (!data.FormationId || data.FormationId === 0) {
    errors.push('❌ Formation est obligatoire');
  }
  if (!data.FormateurId || data.FormateurId === 0) {
    errors.push('❌ Formateur est obligatoire');
  }
  if (!data.DateDebut) {
    errors.push('❌ Date début est obligatoire');
  }
  if (!data.DateFin) {
    errors.push('❌ Date fin est obligatoire');
  }
  if (!data.PlacesMax || data.PlacesMax < 1) {
    errors.push('❌ Capacité maximale doit être au minimum 1');
  }
  
  // Date validation
  if (data.DateDebut && data.DateFin) {
    const start = new Date(data.DateDebut);
    const end = new Date(data.DateFin);
    
    if (isNaN(start.getTime())) {
      errors.push('❌ Date début invalide');
    } else if (isNaN(end.getTime())) {
      errors.push('❌ Date fin invalide');
    } else if (start >= end) {
      errors.push('❌ Date fin doit être après date début');
    }
  }
  
  return errors;
}

export default function SessionForm({ session, formations, formateurs, onSave, onCancel }: ISessionFormProps): JSX.Element {
  const [formData, setFormData] = useState<ISession>(session || {
    FormationId: 0,
    FormationTitre: '',
    FormateurId: 0,
    FormateurNom: '',
    DateDebut: '',
    DateFin: '',
    HeureDebut: '09:00',
    HeureFin: '17:00',
    Salle: '',
    PlacesMax: 12,
    PlacesOccupees: 0,
    Statut: 'Proposée'
  });
  
  // NEW STATE: Validation errors & loading
  const [validationErrors, setValidationErrors] = useState<string[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitError(null);
    
    // STEP 1: CLIENT-SIDE VALIDATION
    const errors = validateSessionForm(formData);
    if (errors.length > 0) {
      console.warn('❌ Validation failed:', errors);
      setValidationErrors(errors);
      return;
    }
    setValidationErrors([]);
    
    // STEP 2: PREPARE DATA
    const formation = formations.find(f => f.Id === formData.FormationId);
    const formateur = formateurs.find(f => f.Id === formData.FormateurId);
    
    const enrichedData = {
      ...formData,
      FormationTitre: formation?.Title || '',
      FormateurNom: formateur?.Title || '' 
    };

    // STEP 3: SUBMIT WITH ERROR HANDLING
    try {
      setIsSubmitting(true);
      console.log('📝 Submitting form data...');
      await onSave(enrichedData);
      console.log('✅ Form submitted successfully');
    } catch (error: any) {
      const errorMsg = error instanceof Error ? error.message : String(error);
      console.error('❌ Submit error:', errorMsg);
      setSubmitError(errorMsg);
      setValidationErrors([errorMsg]);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div style={overlayStyle} onClick={onCancel}>
      <div style={modalStyle} onClick={(e) => e.stopPropagation()}>
        <div style={headerStyle}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div style={iconBoxStyle}>
              <Calendar size={20} color="#d13438" />
            </div>
            <h2 style={{ margin: 0, fontSize: '20px', fontWeight: 800, color: '#2D3869' }}>
              {session ? 'Modifier la Session' : 'Planifier une Session'}
            </h2>
          </div>
          <button onClick={onCancel} style={closeBtnStyle}>
            <X size={20} />
          </button>
        </div>

        {/* ERROR ALERT - NEW */}
        {validationErrors.length > 0 && (
          <div style={errorAlertStyle}>
            <div style={{ display: 'flex', gap: '12px', alignItems: 'flex-start' }}>
              <Info size={20} color="#d13438" style={{ marginTop: '2px', flexShrink: 0 }} />
              <div style={{ flex: 1 }}>
                <h3 style={{ margin: '0 0 8px 0', color: '#d13438', fontSize: '14px', fontWeight: 700 }}>
                  Erreurs de validation
                </h3>
                <ul style={{ margin: 0, paddingLeft: '20px', color: '#d13438', fontSize: '13px' }}>
                  {validationErrors.map((error, idx) => (
                    <li key={idx}>{error}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        )}

        <form onSubmit={handleSubmit} style={formStyle}>
          <div style={gridStyle}>
            {/* Colonne Gauche: Principales infos */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div style={formGroupStyle}>
                <label style={labelStyle}><BookOpen size={14} /> Formation *</label>
                <select 
                  value={formData.FormationId} 
                  onChange={(e) => setFormData({...formData, FormationId: parseInt(e.target.value)})} 
                  style={inputStyle} 
                  disabled={isSubmitting}
                  required
                >
                  <option value={0}>Sélectionner un module...</option>
                  {formations.map(f => (
                    <option key={f.Id} value={f.Id}>{f.Title}</option>
                  ))}
                </select>
              </div>

              <div style={formGroupStyle}>
                <label style={labelStyle}><User size={14} /> Formateur *</label>
                <select 
                  value={formData.FormateurId || 0} 
                  onChange={(e) => setFormData({...formData, FormateurId: parseInt(e.target.value)})} 
                  style={inputStyle} 
                  disabled={isSubmitting}
                  required
                >
                  <option value={0}>Sélectionner un formateur...</option>
                  {formateurs.map(f => (
                    <option key={f.Id} value={f.Id}>{f.Title}</option>
                  ))}
                </select>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                <div style={formGroupStyle}>
                  <label style={labelStyle}><Calendar size={14} /> Date Début *</label>
                  <input 
                    type="date" 
                    value={formData.DateDebut ? formData.DateDebut.split('T')[0] : ''} 
                    onChange={(e) => setFormData({...formData, DateDebut: e.target.value})} 
                    style={inputStyle} 
                    disabled={isSubmitting}
                    required 
                  />
                </div>
                <div style={formGroupStyle}>
                  <label style={labelStyle}><Calendar size={14} /> Date Fin *</label>
                  <input 
                    type="date" 
                    value={formData.DateFin ? formData.DateFin.split('T')[0] : ''} 
                    onChange={(e) => setFormData({...formData, DateFin: e.target.value})} 
                    style={inputStyle} 
                    disabled={isSubmitting}
                    required 
                  />
                </div>
              </div>
            </div>

            {/* Colonne Droite: Logistique */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                <div style={formGroupStyle}>
                  <label style={labelStyle}><Clock size={14} /> Heure Début</label>
                  <input 
                    type="time" 
                    value={formData.HeureDebut} 
                    onChange={(e) => setFormData({...formData, HeureDebut: e.target.value})} 
                    style={inputStyle} 
                    disabled={isSubmitting}
                  />
                </div>
                <div style={formGroupStyle}>
                  <label style={labelStyle}><Clock size={14} /> Heure Fin</label>
                  <input 
                    type="time" 
                    value={formData.HeureFin} 
                    onChange={(e) => setFormData({...formData, HeureFin: e.target.value})} 
                    style={inputStyle} 
                    disabled={isSubmitting}
                  />
                </div>
              </div>

              <div style={formGroupStyle}>
                <label style={labelStyle}><MapPin size={14} /> Lieu / Salle</label>
                <input 
                  type="text" 
                  value={formData.Salle} 
                  onChange={(e) => setFormData({...formData, Salle: e.target.value})} 
                  style={inputStyle} 
                  disabled={isSubmitting}
                  placeholder="ex: Salle Rubis, Microsoft Teams..."
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                <div style={formGroupStyle}>
                  <label style={labelStyle}><Users size={14} /> Capacité Max</label>
                  <input 
                    type="number" 
                    value={formData.PlacesMax} 
                    onChange={(e) => setFormData({...formData, PlacesMax: parseInt(e.target.value)})} 
                    style={inputStyle} 
                    disabled={isSubmitting}
                    min="1" 
                  />
                </div>
                <div style={formGroupStyle}>
                  <label style={labelStyle}><Info size={14} /> Statut</label>
                  <select 
                    value={formData.Statut} 
                    onChange={(e) => setFormData({...formData, Statut: e.target.value})} 
                    style={inputStyle}
                    disabled={isSubmitting}
                  >
                    <option value="Proposée">Proposée (En attente formateur)</option>
                    <option value="Programmée">Programmée</option>
                    <option value="Confirmée">Confirmée</option>
                    <option value="Annulée">Annulée</option>
                    <option value="Terminée">Terminée</option>
                  </select>
                </div>
              </div>

              {/* SECTION WORKFLOW: RÉPONSE FORMATEUR */}
              {(formData.FormatorNotes || formData.Statut === 'Refusée') && (
                <div style={{ 
                  marginTop: '20px', padding: '16px', borderRadius: '12px', 
                  backgroundColor: formData.Statut === 'Refusée' ? '#FFF5F5' : '#F0FFF4',
                  border: `1px solid ${formData.Statut === 'Refusée' ? '#FEB2B2' : '#9AE6B4'}`
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                    <Info size={16} color={formData.Statut === 'Refusée' ? '#C53030' : '#2F855A'} />
                    <span style={{ fontWeight: 800, fontSize: '13px', color: formData.Statut === 'Refusée' ? '#C53030' : '#2F855A' }}>
                      RÉPONSE DU FORMATEUR
                    </span>
                  </div>
                  <p style={{ margin: 0, fontSize: '14px', color: '#4A5568', fontStyle: 'italic' }}>
                    "{formData.FormatorNotes || 'Aucun motif renseigné'}"
                  </p>
                </div>
              )}
            </div>
          </div>

          <div style={footerStyle}>
            <button type="button" onClick={onCancel} style={cancelBtnStyle} disabled={isSubmitting}>
              Annuler
            </button>
            <button 
              type="submit" 
              style={{...saveBtnStyle, opacity: isSubmitting ? 0.6 : 1, cursor: isSubmitting ? 'not-allowed' : 'pointer'}}
              disabled={isSubmitting}
            >
              <Save size={18} /> 
              {isSubmitting 
                ? 'Traitement en cours...' 
                : (session ? 'Mettre à jour' : 'Planifier la session')}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

// Styles Premium Alight MEA
const overlayStyle: React.CSSProperties = {
  position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
  backgroundColor: 'rgba(15, 23, 42, 0.6)', backdropFilter: 'blur(8px)',
  display: 'flex', justifyContent: 'center', alignItems: 'center', zIndex: 2000,
  padding: '20px'
};

const modalStyle: React.CSSProperties = {
  backgroundColor: 'white', borderRaudius: '24px', width: '100%', maxWidth: '800px',
  boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)', overflow: 'hidden',
  animation: 'slideUp 0.3s ease-out'
};

const headerStyle: React.CSSProperties = {
  padding: '24px 32px', borderBottom: '1px solid #EEF2FB',
  display: 'flex', justifyContent: 'space-between', alignItems: 'center'
};

const iconBoxStyle: React.CSSProperties = {
  backgroundColor: '#fef2f2', padding: '10px', borderRadius: '12px'
};

const closeBtnStyle: React.CSSProperties = {
  border: 'none', background: 'none', color: '#A3AED0', cursor: 'pointer',
  padding: '8px', borderRadius: '10px', transition: 'all 0.2s'
};

const formStyle: React.CSSProperties = { padding: '32px' };

// NEW STYLE: Error Alert
const errorAlertStyle: React.CSSProperties = {
  backgroundColor: '#fef2f2',
  border: '1px solid #fecaca',
  borderRadius: '12px',
  padding: '16px 20px',
  marginTop: '0',
  marginBottom: '16px'
};

const gridStyle: React.CSSProperties = {
  display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '32px', marginBottom: '32px'
};

const formGroupStyle: React.CSSProperties = { display: 'flex', flexDirection: 'column', gap: '8px' };

const labelStyle: React.CSSProperties = {
  fontSize: '13px', fontWeight: 700, color: '#707EAE', display: 'flex', alignItems: 'center', gap: '6px'
};

const inputStyle: React.CSSProperties = {
  padding: '12px 16px', borderRadius: '12px', border: '1px solid #E0E5F2',
  fontSize: '14px', outline: 'none', transition: 'border-color 0.2s', width: '100%',
  boxSizing: 'border-box'
};

const footerStyle: React.CSSProperties = {
  display: 'flex', justifyContent: 'flex-end', gap: '12px',
  paddingTop: '24px', borderTop: '1px solid #EEF2FB'
};

const cancelBtnStyle: React.CSSProperties = {
  padding: '12px 24px', borderRadius: '12px', border: '1px solid #E0E5F2',
  backgroundColor: 'white', color: '#707EAE', fontWeight: 600, fontSize: '14px', cursor: 'pointer'
};

const saveBtnStyle: React.CSSProperties = {
  padding: '12px 28px', borderRadius: '12px', border: 'none',
  backgroundColor: '#d13438', color: 'white', fontWeight: 700, fontSize: '14px',
  cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px',
  boxShadow: '0 4px 6px -1px rgba(209, 52, 56, 0.3)'
};
