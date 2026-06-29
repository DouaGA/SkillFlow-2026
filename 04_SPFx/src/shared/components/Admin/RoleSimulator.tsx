import * as React from 'react';
import { EmployeService } from '../../services/EmployeService';
import { Shield, User, Users, Briefcase, Settings, RefreshCw } from 'lucide-react';

export const RoleSimulator: React.FC = () => {
  const currentSim = EmployeService.getSimulatedRole();
  
  const roles = [
    { id: 'Admin', label: 'Administrateur', icon: Settings, color: '#4318FF' },
    { id: 'RH', label: 'Responsable RH', icon: Shield, color: '#01B574' },
    { id: 'Manager', label: 'Manager Équipe', icon: Briefcase, color: '#FFB547' },
    { id: 'Formateur', label: 'Formateur', icon: Users, color: '#EE5D50' },
    { id: 'Employe', label: 'Employé Standard', icon: User, color: '#A3AED0' },
  ];

  return (
    <div style={{ 
      background: '#fff', 
      padding: '24px', 
      borderRadius: '16px', 
      boxShadow: '0 4px 20px rgba(0,0,0,0.05)',
      marginBottom: '24px'
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '16px' }}>
        <div style={{ background: '#F4F7FE', padding: '8px', borderRadius: '8px' }}>
          <RefreshCw size={20} color="#4318FF" />
        </div>
        <div>
          <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 800, color: '#1B2559' }}>Simulateur de Rôle</h3>
          <p style={{ margin: 0, fontSize: '13px', color: '#A3AED0' }}>Testez l'application avec différents profils (Admin uniquement)</p>
        </div>
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px' }}>
        {roles.map(role => (
          <button
            key={role.id}
            onClick={() => EmployeService.setSimulatedRole(role.id === currentSim ? null : role.id)}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              padding: '10px 16px',
              borderRadius: '10px',
              border: '2px solid',
              borderColor: currentSim === role.id ? role.color : '#F4F7FE',
              background: currentSim === role.id ? `${role.color}10` : '#F4F7FE',
              color: currentSim === role.id ? role.color : '#1B2559',
              cursor: 'pointer',
              fontWeight: 700,
              fontSize: '14px',
              transition: 'all 0.2s ease'
            }}
          >
            <role.icon size={18} />
            {role.label}
          </button>
        ))}

        {currentSim && (
          <button
            onClick={() => EmployeService.setSimulatedRole(null)}
            style={{
              padding: '10px 16px',
              borderRadius: '10px',
              border: 'none',
              background: '#EE5D50',
              color: '#fff',
              cursor: 'pointer',
              fontWeight: 700,
              fontSize: '14px',
              marginLeft: 'auto'
            }}
          >
            Réinitialiser
          </button>
        )}
      </div>
      
      {currentSim && (
        <div style={{ 
          marginTop: '16px', 
          padding: '12px', 
          background: '#FFF5F5', 
          borderRadius: '8px', 
          borderLeft: '4px solid #EE5D50',
          fontSize: '13px',
          color: '#EE5D50',
          fontWeight: 600
        }}>
          ⚠️ Mode simulation actif : Vous voyez l'application en tant que <strong>{currentSim}</strong>. 
          Les restrictions d'accès sont appliquées selon ce rôle.
        </div>
      )}
    </div>
  );
};
