import * as React from 'react';
import { CheckCircle, XCircle } from 'lucide-react';

interface IEmployeAcces {
  peutVoirProfil: boolean;
  peutVoirCompetences: boolean;
  peutVoirAvancement: boolean;
  peutModifier: boolean;
}

interface IEmployeRow {
  id: number;
  nom: string;
  email: string;
  departement: string;
  poste: string;
  accesRH?: IEmployeAcces;
}

interface IEmployeAccesListProps {
  employes: IEmployeRow[];
  onSelectEmploye: (employe: IEmployeRow) => void;
  selectedId?: number;
}

const thStyle = {
  padding: '12px',
  textAlign: 'left' as const,
  borderBottom: '2px solid #dee2e6'
};

const rowStyle = {
  borderBottom: '1px solid #e0e0e0',
  cursor: 'pointer'
};

const tdStyle = {
  padding: '12px'
};

export default function EmployeAccesList({ employes, onSelectEmploye, selectedId }: IEmployeAccesListProps): JSX.Element {
  return (
    <div style={{
      background: 'white',
      borderRadius: '8px',
      boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
      overflow: 'hidden'
    }}>
      <table style={{ width: '100%', borderCollapse: 'collapse' }}>
        <thead>
          <tr style={{ backgroundColor: '#f8f9fa' }}>
            <th style={thStyle}>Employé</th>
            <th style={thStyle}>Département</th>
            <th style={thStyle}>Accès Profil</th>
            <th style={thStyle}>Accès Compétences</th>
            <th style={thStyle}>Accès Avancement</th>
            <th style={thStyle}>Actions</th>
          </tr>
        </thead>
        <tbody>
          {employes.length === 0 ? (
            <tr>
              <td colSpan={6} style={{ textAlign: 'center', padding: '40px', color: '#666' }}>
                Aucun employé trouvé
              </td>
            </tr>
          ) : (
            employes.map(emp => (
              <tr 
                key={emp.id} 
                style={{
                  ...rowStyle,
                  backgroundColor: selectedId === emp.id ? '#f0e6ff' : 'white'
                }}
              >
                <td style={tdStyle}>
                  <div>
                    <strong>{emp.nom}</strong>
                    <div style={{ fontSize: '12px', color: '#666' }}>{emp.email}</div>
                  </div>
                </td>
                <td style={tdStyle}>{emp.departement}</td>
                <td style={tdStyle}>
                  {emp.accesRH?.peutVoirProfil ? (
                    <span style={{ color: '#28a745', display: 'flex', alignItems: 'center', gap: '6px' }}><CheckCircle size={16} /> Oui</span>
                  ) : (
                    <span style={{ color: '#dc3545', display: 'flex', alignItems: 'center', gap: '6px' }}><XCircle size={16} /> Non</span>
                  )}
                </td>
                <td style={tdStyle}>
                  {emp.accesRH?.peutVoirCompetences ? (
                    <span style={{ color: '#28a745', display: 'flex', alignItems: 'center', gap: '6px' }}><CheckCircle size={16} /> Oui</span>
                  ) : (
                    <span style={{ color: '#dc3545', display: 'flex', alignItems: 'center', gap: '6px' }}><XCircle size={16} /> Non</span>
                  )}
                </td>
                <td style={tdStyle}>
                  {emp.accesRH?.peutVoirAvancement ? (
                    <span style={{ color: '#28a745', display: 'flex', alignItems: 'center', gap: '6px' }}><CheckCircle size={16} /> Oui</span>
                  ) : (
                    <span style={{ color: '#dc3545', display: 'flex', alignItems: 'center', gap: '6px' }}><XCircle size={16} /> Non</span>
                  )}
                </td>
                <td style={tdStyle}>
                  <button
                    onClick={() => onSelectEmploye(emp)}
                    style={{
                      padding: '5px 10px',
                      backgroundColor: '#8661c5',
                      color: 'white',
                      border: 'none',
                      borderRadius: '4px',
                      cursor: 'pointer'
                    }}
                  >
                    Gérer accès
                  </button>
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
