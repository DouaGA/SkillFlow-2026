// @ts-nocheck
import * as React from 'react';
import { Star, Mail, MapPin, Briefcase, GraduationCap, Award, ChevronRight } from 'lucide-react';
import { IEmploye } from '../../../../shared/services/EmployeService';

interface IEmployeListProps {
  employes: (IEmploye & { formationsSuivies?: number, certifications?: number, noteMoyenne?: number })[];
  onSelectEmploye: (employe: any) => void;
  selectedId?: number;
}

export default function EmployeList({ employes, onSelectEmploye, selectedId }: IEmployeListProps): JSX.Element {
  return (
    <div style={{
      background: 'white',
      borderRadius: '20px',
      border: '1px solid #e5e7eb',
      boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.05)',
      overflow: 'hidden'
    }}>
      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ backgroundColor: '#f9fafb', borderBottom: '1px solid #e5e7eb' }}>
              <th style={{ ...thStyle, paddingLeft: '24px' }}>Collaborateur</th>
              <th style={thStyle}>Département / Poste</th>
              <th style={thStyle}>Performance L&D</th>
              <th style={thStyle}>Score</th>
              <th style={{ ...thStyle, paddingRight: '24px', textAlign: 'right' }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {employes.length === 0 ? (
              <tr>
                <td colSpan={5} style={{ textAlign: 'center', padding: '60px', color: '#6b7280' }}>
                  <UsersContainer />
                  <p style={{ marginTop: '16px', fontWeight: 500 }}>Aucun collaborateur trouvé pour cette recherche</p>
                </td>
              </tr>
            ) : (
              employes.map(emp => (
                <tr 
                  key={emp.Id} 
                  style={{
                    borderBottom: '1px solid #f3f4f6',
                    backgroundColor: selectedId === emp.Id ? '#f5f3ff' : 'white',
                    transition: 'background-color 0.2s',
                    cursor: 'pointer'
                  }}
                  onClick={() => onSelectEmploye(emp)}
                >
                  <td style={{ ...tdStyle, paddingLeft: '24px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                      <div style={{ 
                        width: '40px', height: '40px', borderRadius: '12px', 
                        backgroundColor: selectedId === emp.Id ? '#8661c5' : '#f3f4f6', 
                        color: selectedId === emp.Id ? 'white' : '#6b7280',
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        fontWeight: 700, fontSize: '14px'
                      }}>
                        {emp.Title?.charAt(0)}
                      </div>
                      <div>
                        <div style={{ fontWeight: 700, color: '#111827', fontSize: '14px' }}>{emp.Title}</div>
                        <div style={{ fontSize: '12px', color: '#6b7280', display: 'flex', alignItems: 'center', gap: '4px' }}>
                          <Mail size={12} /> {emp.Email}
                        </div>
                      </div>
                    </div>
                  </td>
                  <td style={tdStyle}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#374151', fontSize: '13px', fontWeight: 600 }}>
                      <MapPin size={12} color="#9ca3af" /> {emp.Departement}
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#6b7280', fontSize: '12px', marginTop: '2px' }}>
                      <Briefcase size={12} color="#9ca3af" /> {emp.Poste}
                    </div>
                  </td>
                  <td style={tdStyle}>
                    <div style={{ display: 'flex', gap: '12px' }}>
                      <div style={{ textAlign: 'center' }}>
                        <div style={{ fontSize: '11px', color: '#9ca3af', textTransform: 'uppercase', fontWeight: 700 }}>Cours</div>
                        <div style={{ fontSize: '14px', fontWeight: 700, color: '#8661c5' }}>{emp.formationsSuivies || 0}</div>
                      </div>
                      <div style={{ width: '1px', backgroundColor: '#e5e7eb' }}></div>
                      <div style={{ textAlign: 'center' }}>
                        <div style={{ fontSize: '11px', color: '#9ca3af', textTransform: 'uppercase', fontWeight: 700 }}>Certifs</div>
                        <div style={{ fontSize: '14px', fontWeight: 700, color: '#10b981' }}>{emp.certifications || 0}</div>
                      </div>
                    </div>
                  </td>
                  <td style={tdStyle}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                      <div style={{ 
                        width: '40px', height: '24px', borderRadius: '12px', 
                        backgroundColor: (emp.noteMoyenne || 0) > 7 ? '#dcfce7' : '#fef3c7',
                        color: (emp.noteMoyenne || 0) > 7 ? '#166534' : '#92400e',
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        fontWeight: 800, fontSize: '12px'
                      }}>
                        {emp.noteMoyenne ? emp.noteMoyenne.toFixed(1) : '-'}
                      </div>
                      <Star size={14} fill={(emp.noteMoyenne || 0) > 0 ? "#f59e0b" : "none"} color="#f59e0b" />
                    </div>
                  </td>
                  <td style={{ ...tdStyle, paddingRight: '24px', textAlign: 'right' }}>
                    <button
                      onClick={(e) => { e.stopPropagation(); onSelectEmploye(emp); }}
                      style={{
                        padding: '8px 16px',
                        backgroundColor: '#f9fafb',
                        color: '#4b5563',
                        border: '1px solid #e5e7eb',
                        borderRadius: '10px',
                        fontSize: '13px',
                        fontWeight: 600,
                        cursor: 'pointer',
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '6px',
                        transition: 'all 0.2s'
                      }}
                      onMouseEnter={(e) => { e.currentTarget.style.backgroundColor = '#8661c5'; e.currentTarget.style.color = 'white'; e.currentTarget.style.borderColor = '#8661c5'; }}
                      onMouseLeave={(e) => { e.currentTarget.style.backgroundColor = '#f9fafb'; e.currentTarget.style.color = '#4b5563'; e.currentTarget.style.borderColor = '#e5e7eb'; }}
                    >
                      Détails <ChevronRight size={14} />
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function UsersContainer() {
  return (
    <div style={{ display: 'flex', justifyContent: 'center', opacity: 0.2 }}>
      <div style={{ backgroundColor: '#9ca3af', width: '48px', height: '48px', borderRadius: '50%' }}></div>
    </div>
  );
}

const thStyle: React.CSSProperties = {
  padding: '16px 12px',
  textAlign: 'left' as const,
  fontSize: '11px',
  fontWeight: 700,
  color: '#6b7280',
  textTransform: 'uppercase',
  letterSpacing: '0.05em'
};

const tdStyle: React.CSSProperties = {
  padding: '16px 12px',
  fontSize: '14px',
  color: '#4b5563'
};
