import * as React from 'react';
import { FormationTerminee } from '@/shared/hooks';
import { Award, Calendar, RefreshCw, Eye } from 'lucide-react';

interface IFormationHistoriqueCardProps {
  formation: FormationTerminee;
}

export default function FormationHistoriqueCard({ formation }: IFormationHistoriqueCardProps): JSX.Element {
  // Use PascalCase properties from the refactored hook
  const { Title, DateFin, Note, ComprehensionScore, SkillAcquisitionScore, ParticipationScore, Feedback, CertificatObtenu } = formation;

  const dateFinFormatted = DateFin ? new Date(DateFin).toLocaleDateString('fr-FR', {
    day: 'numeric',
    month: 'long',
    year: 'numeric'
  }) : 'Date inconnue';

  const ScoreBadge = ({ label, score, color }: { label: string, score: number, color: string }) => (
    <div style={{ flex: 1, textAlign: 'center', padding: '8px', background: `${color}11`, borderRadius: '8px', border: `1px solid ${color}33` }}>
      <div style={{ fontSize: '10px', color: '#64748b', textTransform: 'uppercase', marginBottom: '2px', fontWeight: 700 }}>{label}</div>
      <div style={{ fontSize: '16px', color: color, fontWeight: 800 }}>{score}<small style={{ fontSize: '10px', opacity: 0.7 }}>/20</small></div>
    </div>
  );

  return (
    <div style={{
      border: '1px solid #e5e7eb',
      borderRadius: '16px',
      padding: '24px',
      backgroundColor: 'white',
      boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.05)',
      display: 'flex',
      flexDirection: 'column',
      gap: '20px'
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h3 style={{ margin: '0 0 4px 0', color: '#1e293b', fontSize: '18px', fontWeight: 700 }}>{Title}</h3>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#64748b', fontSize: '13px' }}>
            <Calendar size={14} /> Session terminée le {dateFinFormatted}
          </div>
        </div>
        {CertificatObtenu && (
          <div style={{
            background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
            color: 'white',
            padding: '6px 12px',
            borderRadius: '12px',
            fontSize: '12px',
            fontWeight: 700,
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            boxShadow: '0 4px 12px rgba(16, 185, 129, 0.2)'
          }}>
            <Award size={16} /> Certifié
          </div>
        )}
      </div>

      {Note !== undefined ? (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div style={{ display: 'flex', gap: '12px' }}>
            <ScoreBadge label="QCM" score={ComprehensionScore || 0} color="#3b82f6" />
            <ScoreBadge label="Pratique" score={SkillAcquisitionScore || 0} color="#8b5cf6" />
            <ScoreBadge label="Assiduité" score={ParticipationScore || 0} color="#ec4899" />
            <div style={{ flex: 1.2, textAlign: 'center', padding: '8px', background: '#f59e0b22', borderRadius: '8px', border: '2px solid #f59e0b' }}>
              <div style={{ fontSize: '10px', color: '#92400e', textTransform: 'uppercase', marginBottom: '2px', fontWeight: 800 }}>Score Final</div>
              <div style={{ fontSize: '18px', color: '#d97706', fontWeight: 900 }}>{Note}<small style={{ fontSize: '11px' }}>/20</small></div>
            </div>
          </div>

          {Feedback && (
            <div style={{ padding: '12px', background: '#f8fafc', borderRadius: '12px', borderLeft: '4px solid #cbd5e1' }}>
              <div style={{ fontSize: '11px', color: '#64748b', fontWeight: 700, marginBottom: '4px' }}>COMMENTAIRE DU FORMATEUR</div>
              <div style={{ fontSize: '14px', color: '#334155', fontStyle: 'italic' }}>"{Feedback}"</div>
            </div>
          )}
        </div>
      ) : (
        <div style={{ padding: '16px', textAlign: 'center', color: '#94a3b8', background: '#f8fafc', borderRadius: '12px', border: '1px dashed #e2e8f0' }}>
          En attente de l'évaluation finale du formateur
        </div>
      )}

      <div style={{ display: 'flex', gap: '10px', marginTop: '4px' }}>
        {CertificatObtenu && (
          <button style={{
            display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px',
            padding: '8px 16px', backgroundColor: '#10b981', color: 'white',
            border: 'none', borderRadius: '8px', cursor: 'pointer', fontSize: '13px', fontWeight: 600,
            flex: 1, transition: 'background-color 0.2s'
          }}>
            <Eye size={14} /> Voir Certificat
          </button>
        )}
        <button style={{
          display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px',
          padding: '8px 16px', backgroundColor: '#f3f4f6', color: '#374151',
          border: 'none', borderRadius: '8px', cursor: 'pointer', fontSize: '13px', fontWeight: 600,
          flex: 1, transition: 'background-color 0.2s'
        }}>
          <RefreshCw size={14} /> Revoir le contenu
        </button>
      </div>
    </div>
  );
}
