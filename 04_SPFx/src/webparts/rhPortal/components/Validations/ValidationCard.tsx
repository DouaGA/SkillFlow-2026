import * as React from 'react';
import { IValidationCardProps } from './IValidationCardProps';
import { 
  XCircle, 
  CheckCircle, 
  User, 
  UserCheck, 
  Briefcase, 
  Banknote,
  FileText
} from 'lucide-react';

export default function ValidationCard({ validation, onValider, onRefuser }: IValidationCardProps): JSX.Element {
  // Use PascalCase properties from IDemande
  const { Id, EmployeNom, EmployeEmail, FormationTitre, ManagerNom, DateApprobationManager, BudgetDemande, Justification, Priorite } = validation;

  const dateFormatted = DateApprobationManager ? new Date(DateApprobationManager).toLocaleDateString('fr-FR', {
    day: 'numeric',
    month: 'long',
    year: 'numeric'
  }) : 'Non spécifiée';

  return (
    <div style={{
      border: '1px solid #e5e7eb',
      borderRadius: '20px',
      padding: '24px',
      backgroundColor: 'white',
      boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
      transition: 'all 0.3s ease',
      position: 'relative',
      overflow: 'hidden'
    }}
    onMouseEnter={(e) => { e.currentTarget.style.borderColor = '#8661c533'; e.currentTarget.style.transform = 'translateY(-2px)'; }}
    onMouseLeave={(e) => { e.currentTarget.style.borderColor = '#e5e7eb'; e.currentTarget.style.transform = 'translateY(0)'; }}
    >
      {/* Badge pour la priorité */}
      <div style={{
        position: 'absolute', top: '12px', right: '12px',
        backgroundColor: Priorite === 'Haute' ? '#fef2f2' : '#f3f4f6',
        color: Priorite === 'Haute' ? '#dc2626' : '#4b5563',
        padding: '4px 12px', borderRadius: '12px', fontSize: '11px', fontWeight: 700,
        textTransform: 'uppercase', border: `1px solid ${Priorite === 'Haute' ? '#fee2e2' : '#e5e7eb'}`
      }}>
        {Priorite || 'Normal'}
      </div>

      <div style={{ marginBottom: '20px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#8661c5', fontSize: '12px', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '6px' }}>
          <Briefcase size={14} /> Dossier de Formation # {Id}
        </div>
        <h3 style={{ margin: 0, fontSize: '20px', fontWeight: 800, color: '#111827' }}>
          {FormationTitre}
        </h3>
      </div>

      <div style={{ 
        display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '24px', 
        padding: '20px', backgroundColor: '#f9fafb', borderRadius: '16px', marginBottom: '20px' 
      }}>
        <div style={{ display: 'flex', gap: '12px' }}>
          <div style={{ width: '40px', height: '40px', borderRadius: '12px', backgroundColor: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
            <User size={20} color="#6b7280" />
          </div>
          <div>
            <div style={{ fontSize: '11px', color: '#6b7280', fontWeight: 500, textTransform: 'uppercase' }}>Collaborateur</div>
            <div style={{ fontSize: '14px', fontWeight: 700, color: '#111827' }}>{EmployeNom}</div>
            <div style={{ fontSize: '12px', color: '#9ca3af' }}>{EmployeEmail}</div>
          </div>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <div style={{ width: '40px', height: '40px', borderRadius: '12px', backgroundColor: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
            <UserCheck size={20} color="#0078d4" />
          </div>
          <div>
            <div style={{ fontSize: '11px', color: '#6b7280', fontWeight: 500, textTransform: 'uppercase' }}>Approuvé par</div>
            <div style={{ fontSize: '14px', fontWeight: 700, color: '#111827' }}>{ManagerNom || 'Manager'}</div>
            <div style={{ fontSize: '12px', color: '#9ca3af' }}>le {dateFormatted}</div>
          </div>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <div style={{ width: '40px', height: '40px', borderRadius: '12px', backgroundColor: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
            <Banknote size={20} color="#10b981" />
          </div>
          <div>
            <div style={{ fontSize: '11px', color: '#6b7280', fontWeight: 500, textTransform: 'uppercase' }}>Budget Estimé</div>
            <div style={{ fontSize: '18px', fontWeight: 800, color: '#10b981' }}>{BudgetDemande?.toLocaleString() || 0} DT</div>
          </div>
        </div>
      </div>

      <div style={{ display: 'flex', gap: '12px', alignItems: 'flex-start', marginBottom: '24px', padding: '0 8px' }}>
        <FileText size={18} color="#9ca3af" style={{ flexShrink: 0, marginTop: '2px' }} />
        <p style={{ margin: 0, fontSize: '14px', color: '#4b5563', lineHeight: 1.5, fontStyle: 'italic' }}>
          &quot;{Justification || 'Aucune justification fournie'}&quot;
        </p>
      </div>

      <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px', borderTop: '1px solid #f3f4f6', paddingTop: '20px' }}>
        <button
          onClick={() => onRefuser(Id || 0)}
          style={{
            display: 'flex', alignItems: 'center', gap: '8px',
            padding: '10px 20px',
            backgroundColor: 'white',
            color: '#dc2626',
            border: '1px solid #fee2e2',
            borderRadius: '12px',
            fontSize: '14px',
            fontWeight: 600,
            cursor: 'pointer',
            transition: 'all 0.2s'
          }}
          onMouseEnter={(e) => { e.currentTarget.style.backgroundColor = '#fef2f2'; }}
          onMouseLeave={(e) => { e.currentTarget.style.backgroundColor = 'white'; }}
        >
          <XCircle size={18} /> Refuser le dossier
        </button>
        <button
          onClick={() => onValider(Id || 0)}
          style={{
            display: 'flex', alignItems: 'center', gap: '8px',
            padding: '10px 24px',
            backgroundColor: '#8661c5',
            color: 'white',
            border: 'none',
            borderRadius: '12px',
            fontSize: '14px',
            fontWeight: 700,
            cursor: 'pointer',
            transition: 'all 0.2s',
            boxShadow: '0 4px 6px -1px rgba(134, 97, 197, 0.3)'
          }}
          onMouseEnter={(e) => { e.currentTarget.style.backgroundColor = '#7451af'; e.currentTarget.style.transform = 'translateY(-1px)'; }}
          onMouseLeave={(e) => { e.currentTarget.style.backgroundColor = '#8661c5'; e.currentTarget.style.transform = 'translateY(0)'; }}
        >
          <CheckCircle size={18} /> Confirmer la validation RH
        </button>
      </div>
    </div>
  );
}
