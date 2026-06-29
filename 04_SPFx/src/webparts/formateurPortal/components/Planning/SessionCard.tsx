import * as React from 'react';
import { ISessionCardProps } from './ISessionCardProps';
import { 
  Users, 
  MapPin, 
  Clock, 
  Calendar, 
  ChevronRight,
  ClipboardList
} from 'lucide-react';

export default function SessionCard({ session }: ISessionCardProps): JSX.Element {
  // Use PascalCase properties from the ISession interface
  const { Title, FormationTitre, DateDebut, HeureDebut, HeureFin, Salle, PlacesOccupees, PlacesMax, Statut } = session;

  const dateFormatted = DateDebut ? new Date(DateDebut).toLocaleDateString('fr-FR', {
    weekday: 'long',
    day: 'numeric',
    month: 'long'
  }) : 'Date non définie';

  return (
    <div style={{
      border: '1px solid #e5e7eb',
      borderRadius: '16px',
      padding: '24px',
      backgroundColor: 'white',
      boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.05)',
      display: 'flex',
      flexDirection: 'column',
      gap: '20px',
      transition: 'all 0.3s ease',
      cursor: 'pointer'
    }}
    onMouseEnter={(e) => {
      e.currentTarget.style.borderColor = '#107c1033';
      e.currentTarget.style.transform = 'translateY(-2px)';
      e.currentTarget.style.boxShadow = '0 10px 15px -3px rgba(0, 0, 0, 0.1)';
    }}
    onMouseLeave={(e) => {
      e.currentTarget.style.borderColor = '#e5e7eb';
      e.currentTarget.style.transform = 'translateY(0)';
      e.currentTarget.style.boxShadow = '0 4px 6px -1px rgba(0, 0, 0, 0.05)';
    }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#107c10', fontSize: '13px', fontWeight: 700, marginBottom: '4px' }}>
            <ClipboardList size={14} /> Session # {session.Id}
          </div>
          <h3 style={{ margin: 0, fontSize: '20px', fontWeight: 800, color: '#111827' }}>
            {FormationTitre || Title}
          </h3>
        </div>
        <span style={{ 
          backgroundColor: Statut === 'Confirmée' ? '#ecfdf5' : '#fefce8', 
          color: Statut === 'Confirmée' ? '#065f46' : '#854d0e',
          padding: '6px 14px', 
          borderRadius: '10px', 
          fontSize: '12px', 
          fontWeight: 700,
          border: `1px solid ${Statut === 'Confirmée' ? '#10b98133' : '#eab30833'}`
        }}>
          {Statut || 'Programmée'}
        </span>
      </div>
      
      <div style={{ 
        display: 'grid', 
        gridTemplateColumns: 'repeat(4, 1fr)', 
        gap: '20px',
        padding: '16px',
        backgroundColor: '#f9fafb',
        borderRadius: '12px'
      }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '11px', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            <Calendar size={12} /> Date
          </div>
          <div style={{ fontSize: '14px', fontWeight: 600, color: '#374151', textTransform: 'capitalize' }}>{dateFormatted}</div>
        </div>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '11px', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            <Clock size={12} /> Horaire
          </div>
          <div style={{ fontSize: '14px', fontWeight: 600, color: '#374151' }}>{HeureDebut} - {HeureFin}</div>
        </div>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '11px', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            <MapPin size={12} /> Lieu / Salle
          </div>
          <div style={{ fontSize: '14px', fontWeight: 600, color: '#374151' }}>{Salle || 'En ligne'}</div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '11px', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            <Users size={12} /> Inscrits
          </div>
          <div style={{ fontSize: '14px', fontWeight: 700, color: '#107c10' }}>
            {PlacesOccupees || 0} / {PlacesMax || '∞'}
          </div>
        </div>
      </div>

      <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '4px' }}>
        <button style={{
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          padding: '10px 16px',
          backgroundColor: '#107c10',
          color: 'white',
          border: 'none',
          borderRadius: '10px',
          fontSize: '14px',
          fontWeight: 600,
          cursor: 'pointer',
          transition: 'background-color 0.2s',
          boxShadow: '0 4px 6px -1px rgba(16, 124, 16, 0.2)'
        }}>
          Gérer la présence et les ressources <ChevronRight size={16} />
        </button>
      </div>
    </div>
  );
}
