import * as React from 'react';
import { FileText, Award, ExternalLink, Calendar, ShieldCheck } from 'lucide-react';
import { Certificat } from '@/shared/hooks';
import CertificatePreview from '../Shared/CertificatePreview';

interface ICertificatCardProps {
  certificat: Certificat;
  employeNom?: string; // Optional passing of the name
}

export default function CertificatCard({ certificat, employeNom }: ICertificatCardProps): JSX.Element {
  // Use PascalCase properties from the refactored hook
  const { Title, DateObtention, Organisme, Statut } = certificat;
  const [isPreviewOpen, setIsPreviewOpen] = React.useState(false);
  
  const dateStr = DateObtention ? new Date(DateObtention).toLocaleDateString('fr-FR', {
    day: 'numeric',
    month: 'long',
    year: 'numeric'
  }) : 'Date inconnue';

  return (
    <>
      <div style={{
        border: '1px solid #e5e7eb',
        borderRadius: '16px',
        padding: '24px',
        backgroundColor: 'white',
        boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.05)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        transition: 'all 0.3s ease',
        position: 'relative',
        overflow: 'hidden'
      }}
      onMouseEnter={(e) => {
        e.currentTarget.style.transform = 'translateY(-4px)';
        e.currentTarget.style.boxShadow = '0 10px 15px -3px rgba(0, 0, 0, 0.1)';
        e.currentTarget.style.borderColor = '#0078d433';
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.transform = 'translateY(0)';
        e.currentTarget.style.boxShadow = '0 4px 6px -1px rgba(0, 0, 0, 0.05)';
        e.currentTarget.style.borderColor = '#e5e7eb';
      }}
      >
        {/* Decorative background element */}
        <div style={{
          position: 'absolute', top: '-20px', right: '-20px',
          color: '#f3f4f6', opacity: 0.5, transform: 'rotate(15deg)'
        }}>
          <Award size={100} />
        </div>

        <div style={{ 
          width: '56px', height: '56px', borderRadius: '14px', 
          backgroundColor: '#eff6ff', color: '#3b82f6',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          marginBottom: '20px', position: 'relative'
        }}>
          <Award size={28} />
          <div style={{
            position: 'absolute', bottom: '-4px', right: '-4px',
            backgroundColor: '#10b981', color: 'white', borderRadius: '50%',
            width: '20px', height: '20px', display: 'flex', alignItems: 'center', justifyContent: 'center',
            border: '2px solid white'
          }}>
            <ShieldCheck size={12} />
          </div>
        </div>

        <h3 style={{ 
          margin: '0 0 8px 0', fontSize: '18px', textAlign: 'center', 
          color: '#111827', fontWeight: 700, lineHeight: 1.3 
        }}>
          {Title}
        </h3>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', alignItems: 'center', marginBottom: '20px' }}>
          <p style={{ margin: 0, fontSize: '14px', color: '#4b5563', fontWeight: 500 }}>
            {Organisme}
          </p>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px', color: '#9ca3af' }}>
            <Calendar size={12} /> Obtenu le {dateStr}
          </div>
        </div>

        <div style={{ width: '100%', marginTop: 'auto' }}>
          <button 
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '8px',
              width: '100%',
              padding: '10px 16px',
              backgroundColor: '#0078d4',
              color: 'white',
              border: 'none',
              borderRadius: '10px',
              fontSize: '14px',
              fontWeight: 600,
              cursor: 'pointer',
              transition: 'background-color 0.2s',
              boxShadow: '0 4px 6px -1px rgba(0, 118, 212, 0.3)'
            }}
            onClick={() => setIsPreviewOpen(true)}
          >
            <FileText size={16} /> Voir le diplôme <ExternalLink size={14} />
          </button>
        </div>

        {Statut === 'En_Attente_Validation' && (
          <div style={{
            position: 'absolute', top: '12px', left: '12px',
            backgroundColor: '#fff7ed', color: '#c2410c', padding: '4px 8px',
            borderRadius: '6px', fontSize: '10px', fontWeight: 700, border: '1px solid #ffedd5'
          }}>
            PENDING
          </div>
        )}
      </div>

      <CertificatePreview 
        isOpen={isPreviewOpen} 
        onClose={() => setIsPreviewOpen(false)} 
        certificat={certificat}
        employeNom={employeNom}
      />
    </>
  );
}
