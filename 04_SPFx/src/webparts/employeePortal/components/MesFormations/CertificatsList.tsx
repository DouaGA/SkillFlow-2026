import * as React from 'react';
import CertificatCard from './CertificatCard';
import { Certificat } from '@/shared/hooks';

interface ICertificatsListProps {
  certificats: Certificat[];
  emptyMessage: string;
}

export default function CertificatsList({ certificats, emptyMessage }: ICertificatsListProps): JSX.Element {
  if (certificats.length === 0) {
    return (
      <div style={{ 
        textAlign: 'center', 
        padding: '60px 20px', 
        color: '#6b7280',
        backgroundColor: '#f9fafb',
        borderRadius: '12px',
        border: '1px dashed #e5e7eb'
      }}>
        <p style={{ margin: '0 0 8px 0', fontSize: '16px', fontWeight: 500 }}>{emptyMessage}</p>
        <p style={{ fontSize: '14px', margin: 0 }}>
          Les certificats officiels apparaîtront ici dès qu'ils auront été validés par l'administration.
        </p>
      </div>
    );
  }

  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '20px' }}>
      {certificats.map(certificat => (
        <CertificatCard key={certificat.Id} certificat={certificat} />
      ))}
    </div>
  );
}
