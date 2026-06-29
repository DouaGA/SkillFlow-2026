import * as React from 'react';
import { FormationProgrammee } from '@/shared/hooks';
import { Calendar, User, MapPin, ExternalLink } from 'lucide-react';

interface IFormationProgrammeCardProps {
  formation: FormationProgrammee;
}

export default function FormationProgrammeCard({ formation }: IFormationProgrammeCardProps): JSX.Element {
  // Use PascalCase properties as defined in the refactored hook
  const { Title, DateDebut, DateFin, HeureDebut, HeureFin, Formateur, Salle, Progression, Statut } = formation;

  const formatDate = (date: string) => {
    return new Date(date).toLocaleDateString('fr-FR', {
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    });
  };

  const dateRange = DateDebut && DateFin 
    ? `${formatDate(DateDebut)} au ${formatDate(DateFin)}`
    : DateDebut ? formatDate(DateDebut) : 'Date à définir';

  const timeRange = HeureDebut && HeureFin ? `${HeureDebut} - ${HeureFin}` : '';

  return (
    <div style={{
      border: '1px solid #e0e0e0',
      borderRadius: '12px',
      padding: '24px',
      backgroundColor: 'white',
      boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
      transition: 'transform 0.2s, boxShadow 0.2s',
      cursor: 'default'
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
        <div>
          <h3 style={{ margin: '0 0 4px 0', color: '#111', fontSize: '18px', fontWeight: 600 }}>{Title}</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', color: '#6b7280', fontSize: '13px' }}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <Calendar size={14} /> {dateRange}
            </span>
            {timeRange && (
              <span style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#0078d4', fontWeight: 500 }}>
                <Calendar size={14} style={{ visibility: 'hidden' }} /> {timeRange}
              </span>
            )}
            {Salle && (
              <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                <MapPin size={14} /> {Salle}
              </span>
            )}
          </div>
        </div>
        <span style={{
          backgroundColor: Statut === 'Confirmée' ? '#ecfdf5' : '#eff6ff',
          padding: '6px 12px',
          borderRadius: '8px',
          fontSize: '12px',
          fontWeight: 600,
          color: Statut === 'Confirmée' ? '#059669' : '#2563eb',
          border: `1px solid ${Statut === 'Confirmée' ? '#10b98133' : '#3b82f633'}`
        }}>
          {Statut || 'En cours'}
        </span>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px', padding: '12px', background: '#f8fafc', borderRadius: '8px' }}>
        <div style={{ 
          width: '36px', height: '36px', borderRadius: '50%', backgroundColor: '#e2e8f0',
          display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#475569'
        }}>
          <User size={18} />
        </div>
        <div>
          <div style={{ fontSize: '10px', color: '#64748b', textTransform: 'uppercase', fontWeight: 700 }}>Formateur Expert</div>
          <div style={{ fontSize: '14px', color: '#1e293b', fontWeight: 600 }}>{Formateur || 'Non assigné'}</div>
        </div>
      </div>

      {/* Barre de progression avec Stepper Visuel */}
      <div style={{ marginTop: '20px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px', alignItems: 'baseline' }}>
          <span style={{ fontSize: '13px', color: '#4b5563', fontWeight: 600 }}>État d'avancement</span>
          <span style={{ fontSize: '14px', fontWeight: 800, color: '#F5A623' }}>
            {Progression || 0}%
          </span>
        </div>
        
        {/* Stepper Logic for Formations */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', position: 'relative', marginTop: '16px', padding: '0 10px' }}>
          {/* Ligne de fond */}
          <div style={{ position: 'absolute', top: '50%', left: '20px', right: '20px', height: '3px', background: '#e2e8f0', zIndex: 1, transform: 'translateY(-50%)' }} />
          {/* Ligne active */}
          <div style={{ position: 'absolute', top: '50%', left: '20px', width: `${Progression || 0}%`, height: '3px', background: '#F5A623', zIndex: 2, transform: 'translateY(-50%)', transition: 'width 1s ease' }} />

          {/* Etape 1: Inscrit */}
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', zIndex: 3, gap: '4px' }}>
            <div style={{ width: '20px', height: '20px', borderRadius: '50%', background: Progression >= 0 ? '#F5A623' : '#e2e8f0', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white', border: '3px solid white', boxShadow: '0 0 0 1px #e2e8f0' }}></div>
            <span style={{ fontSize: '10px', fontWeight: Progression >= 0 ? 700 : 500, color: Progression >= 0 ? '#1e293b' : '#94a3b8' }}>Inscrit</span>
          </div>

          {/* Etape 2: En cours */}
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', zIndex: 3, gap: '4px' }}>
            <div style={{ width: '20px', height: '20px', borderRadius: '50%', background: Progression >= 30 ? '#F5A623' : '#e2e8f0', border: '3px solid white', boxShadow: '0 0 0 1px #e2e8f0' }}></div>
            <span style={{ fontSize: '10px', fontWeight: Progression >= 30 ? 700 : 500, color: Progression >= 30 ? '#1e293b' : '#94a3b8' }}>En cours</span>
          </div>

          {/* Etape 3: Évaluation */}
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', zIndex: 3, gap: '4px' }}>
            <div style={{ width: '20px', height: '20px', borderRadius: '50%', background: Progression >= 80 ? '#F5A623' : '#e2e8f0', border: '3px solid white', boxShadow: '0 0 0 1px #e2e8f0' }}></div>
            <span style={{ fontSize: '10px', fontWeight: Progression >= 80 ? 700 : 500, color: Progression >= 80 ? '#1e293b' : '#94a3b8' }}>Éval</span>
          </div>

          {/* Etape 4: Certifié */}
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', zIndex: 3, gap: '4px' }}>
            <div style={{ width: '20px', height: '20px', borderRadius: '50%', background: Progression >= 100 ? '#10b981' : '#e2e8f0', border: '3px solid white', boxShadow: '0 0 0 1px #e2e8f0' }}></div>
            <span style={{ fontSize: '10px', fontWeight: Progression >= 100 ? 700 : 500, color: Progression >= 100 ? '#10b981' : '#94a3b8' }}>Terminé</span>
          </div>
        </div>
      </div>

      {/* Bouton d'action */}
      <div style={{ marginTop: '24px' }}>
        <button style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '8px',
          padding: '10px 16px',
          backgroundColor: '#0078d4',
          color: 'white',
          border: 'none',
          borderRadius: '8px',
          fontSize: '14px',
          fontWeight: 600,
          cursor: 'pointer',
          width: '100%',
          transition: 'background-color 0.2s'
        }}>
          Accéder à l'espace de formation <ExternalLink size={14} />
        </button>
      </div>
    </div>
  );
}
