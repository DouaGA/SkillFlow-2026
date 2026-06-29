import * as React from 'react';
import { useState } from 'react';
import { Lock, User, Wrench, TrendingUp } from 'lucide-react';

interface IPermissions {
  peutVoirProfil: boolean;
  peutVoirCompetences: boolean;
  peutVoirAvancement: boolean;
  peutModifier: boolean;
}

interface ICompetence {
  nom: string;
  niveau: number;
  [key: string]: unknown;
}

interface IAvancement {
  date: string;
  type: string;
  description: string;
}

interface IEmployeAcces {
  id: number;
  nom: string;
  email: string;
  departement: string;
  poste: string;
  dateEntree: string;
  formationsSuivies: number;
  certifications: number;
  accesRH?: IPermissions;
}

interface IEmployeAccesDetailsProps {
  employe: IEmployeAcces;
  competences: ICompetence[];
  avancements: IAvancement[];
  onUpdateAcces: (employeId: number, nouvellesPermissions: IPermissions) => void;
  onClose: () => void;
}

const modalOverlayStyle = {
  position: 'fixed' as const,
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

const modalContentStyle = {
  backgroundColor: 'white',
  borderRadius: '12px',
  padding: '30px',
  maxWidth: '800px',
  width: '90%',
  maxHeight: '80vh',
  overflowY: 'auto' as const,
  position: 'relative' as const
};

const closeButtonStyle = {
  position: 'absolute' as const,
  top: '15px',
  right: '15px',
  background: 'none',
  border: 'none',
  fontSize: '24px',
  cursor: 'pointer',
  color: '#666'
};

export default function EmployeAccesDetails({ 
  employe, 
  competences, 
  avancements, 
  onUpdateAcces, 
  onClose 
}: IEmployeAccesDetailsProps): JSX.Element {
  const [permissions, setPermissions] = useState(employe.accesRH || {
    peutVoirProfil: true,
    peutVoirCompetences: true,
    peutVoirAvancement: true,
    peutModifier: false
  });

  const [activeTab, setActiveTab] = useState('permissions');

  const handleSave = (): void => {
    onUpdateAcces(employe.id, permissions);
    alert(`Accès mis à jour pour ${employe.nom}`);
  };

  return (
    <div style={modalOverlayStyle} onClick={onClose}>
      <div style={modalContentStyle} onClick={(e) => e.stopPropagation()}>
        <button style={closeButtonStyle} onClick={onClose}>×</button>

        <h2 style={{ marginTop: 0, color: '#333' }}>Gestion des accès - {employe.nom}</h2>
        
        {/* Navigation interne */}
        <div style={{ 
          display: 'flex', 
          gap: '10px',
          borderBottom: '2px solid #8661c5',
          marginBottom: '20px'
        }}>
          <button
            onClick={() => setActiveTab('permissions')}
            style={{
              padding: '10px 20px',
              border: 'none',
              background: activeTab === 'permissions' ? '#8661c5' : 'transparent',
              color: activeTab === 'permissions' ? 'white' : '#333',
              cursor: 'pointer'
            }}
          >
            <Lock size={16} style={{display: 'inline-block', marginRight: '6px'}} /> Permissions
          </button>
          <button
            onClick={() => setActiveTab('profil')}
            style={{
              padding: '10px 20px',
              border: 'none',
              background: activeTab === 'profil' ? '#8661c5' : 'transparent',
              color: activeTab === 'profil' ? 'white' : '#333',
              cursor: 'pointer'
            }}
          >
            <User size={16} style={{display: 'inline-block', marginRight: '6px'}} /> Profil
          </button>
          <button
            onClick={() => setActiveTab('competences')}
            style={{
              padding: '10px 20px',
              border: 'none',
              background: activeTab === 'competences' ? '#8661c5' : 'transparent',
              color: activeTab === 'competences' ? 'white' : '#333',
              cursor: 'pointer'
            }}
          >
            <Wrench size={16} style={{display: 'inline-block', marginRight: '6px'}} /> Compétences
          </button>
          <button
            onClick={() => setActiveTab('avancement')}
            style={{
              padding: '10px 20px',
              border: 'none',
              background: activeTab === 'avancement' ? '#8661c5' : 'transparent',
              color: activeTab === 'avancement' ? 'white' : '#333',
              cursor: 'pointer'
            }}
          >
            <TrendingUp size={16} style={{display: 'inline-block', marginRight: '6px'}} /> Avancement
          </button>
        </div>

        {/* Contenu des onglets */}
        {activeTab === 'permissions' && (
          <div>
            <h3><Lock size={20} style={{display: 'inline-block', marginRight: '8px'}} />Permissions d'accès</h3>
            <div style={{ marginBottom: '15px' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
                <input
                  type="checkbox"
                  checked={permissions.peutVoirProfil}
                  onChange={(e) => setPermissions({...permissions, peutVoirProfil: e.target.checked})}
                />
                Accès au profil complet
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
                <input
                  type="checkbox"
                  checked={permissions.peutVoirCompetences}
                  onChange={(e) => setPermissions({...permissions, peutVoirCompetences: e.target.checked})}
                />
                Accès aux compétences
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
                <input
                  type="checkbox"
                  checked={permissions.peutVoirAvancement}
                  onChange={(e) => setPermissions({...permissions, peutVoirAvancement: e.target.checked})}
                />
                Accès à l'avancement / parcours
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
                <input
                  type="checkbox"
                  checked={permissions.peutModifier}
                  onChange={(e) => setPermissions({...permissions, peutModifier: e.target.checked})}
                />
                Peut modifier les informations
              </label>
            </div>
          </div>
        )}

        {activeTab === 'profil' && (
          <div>
            <h3><User size={20} style={{display: 'inline-block', marginRight: '8px'}} />Profil employé</h3>
            {permissions.peutVoirProfil ? (
              <div>
                <p><strong>Email :</strong> {employe.email}</p>
                <p><strong>Département :</strong> {employe.departement}</p>
                <p><strong>Poste :</strong> {employe.poste}</p>
                <p><strong>Date d'entrée :</strong> {new Date(employe.dateEntree).toLocaleDateString('fr-FR')}</p>
                <p><strong>Formations suivies :</strong> {employe.formationsSuivies}</p>
                <p><strong>Certifications :</strong> {employe.certifications}</p>
              </div>
            ) : (
              <p style={{ color: '#dc3545' }}>⛔ Accès non autorisé à ce profil</p>
            )}
          </div>
        )}

        {activeTab === 'competences' && (
          <div>
            <h3><Wrench size={20} style={{display: 'inline-block', marginRight: '8px'}} />Compétences</h3>
            {permissions.peutVoirCompetences ? (
              <div>
                {competences.map((comp, index) => (
                  <div key={index} style={{ marginBottom: '15px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <span>{comp.nom}</span>
                      <span>{comp.niveau}/10</span>
                    </div>
                    <div style={{
                      width: '100%',
                      height: '8px',
                      backgroundColor: '#f0f0f0',
                      borderRadius: '4px'
                    }}>
                      <div style={{
                        width: `${comp.niveau * 10}%`,
                        height: '8px',
                        backgroundColor: '#8661c5',
                        borderRadius: '4px'
                      }} />
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p style={{ color: '#dc3545' }}>⛔ Accès non autorisé aux compétences</p>
            )}
          </div>
        )}

        {activeTab === 'avancement' && (
          <div>
            <h3><TrendingUp size={20} style={{display: 'inline-block', marginRight: '8px'}} />Avancement</h3>
            {permissions.peutVoirAvancement ? (
              <div>
                {avancements.map((item, index) => (
                  <div key={index} style={{
                    padding: '10px',
                    borderLeft: '3px solid #8661c5',
                    backgroundColor: '#f8f9fa',
                    marginBottom: '10px'
                  }}>
                    <div style={{ fontSize: '12px', color: '#666' }}>
                      {new Date(item.date).toLocaleDateString('fr-FR')} • {item.type}
                    </div>
                    <div>{item.description}</div>
                  </div>
                ))}
              </div>
            ) : (
              <p style={{ color: '#dc3545' }}>⛔ Accès non autorisé à l'avancement</p>
            )}
          </div>
        )}

        {/* Bouton de sauvegarde */}
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '20px' }}>
          <button
            onClick={onClose}
            style={{
              padding: '10px 20px',
              backgroundColor: '#f0f0f0',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            Annuler
          </button>
          <button
            onClick={handleSave}
            style={{
              padding: '10px 20px',
              backgroundColor: '#28a745',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            💾 Enregistrer les accès
          </button>
        </div>
      </div>
    </div>
  );
}
