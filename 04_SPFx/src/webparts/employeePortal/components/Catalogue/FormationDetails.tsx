import * as React from 'react';
import { 
  X, 
  Clock, 
  Zap, 
  Target, 
  BookOpen, 
  CheckCircle2,
  Users,
  ShieldCheck
} from 'lucide-react';
import styles from './FormationDetails.module.scss';
import { type IFormation } from '../../../../shared/services/FormationService';

interface IFormationDetailsProps {
  formation: IFormation;
  onClose: () => void;
  onDemander: (formationId: number) => void;
}

export default function FormationDetails({ formation, onClose, onDemander }: IFormationDetailsProps): JSX.Element {
  const { 
    Id, 
    Title, 
    Description, 
    Domaine, 
    Niveau, 
    DureeJours, 
    Prix, 
    PlacesDisponibles, 
    Programme, 
    Prerequis, 
    Objectifs,
    Code
  } = formation;

  // Split lines for list display
  const programmeLines = Programme ? Programme.split('\n').filter(l => l.trim()) : [];
  const objectifLines = Objectifs ? Objectifs.split('\n').filter(l => l.trim()) : [];

  return (
    <div className={styles.overlay} onClick={onClose}>
      <div className={styles.modal} onClick={(e) => e.stopPropagation()}>
        <button className={styles.closeBtn} onClick={onClose} aria-label="Fermer">
          <X size={20} />
        </button>

        {/* Modal Hero */}
        <div className={styles.hero}>
          <div className={styles.heroContent}>
            <div className={styles.category}>{Domaine || 'Formation'}</div>
            <h2 className={styles.title}>{Title}</h2>
            <div style={{ color: '#475569', fontSize: '13px', fontWeight: 600, marginTop: '16px', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <ShieldCheck size={16} color="#F5A623" /> Référence académique: {Code || 'SF-REF-2026'}
            </div>
          </div>
        </div>

        {/* Content Area */}
        <div className={styles.scrollArea}>
          
          {/* Quick Info Bar */}
          <div className={styles.metaRow}>
            <div className={styles.metaItem}>
              <div className={styles.iconBox}><Clock size={20} /></div>
              <div>
                <div className={styles.label}>Durée totale</div>
                <div className={styles.value}>{DureeJours} Jours</div>
              </div>
            </div>
            <div className={styles.metaItem}>
              <div className={styles.iconBox}><Zap size={20} /></div>
              <div>
                <div className={styles.label}>Niveau requis</div>
                <div className={styles.value}>{Niveau}</div>
              </div>
            </div>
            <div className={styles.metaItem}>
              <div className={styles.iconBox}><Users size={20} /></div>
              <div>
                <div className={styles.label}>Disponibilité</div>
                <div className={styles.value}>{PlacesDisponibles} places restantes</div>
              </div>
            </div>
          </div>

          {/* Description Section */}
          <div className={styles.section}>
            <h3><BookOpen size={20} /> Vue d'ensemble</h3>
            <p>{Description || "Explorez les détails de cette formation d'excellence conçue pour propulser votre carrière au niveau supérieur."}</p>
          </div>

          {/* Goals Section */}
          {objectifLines.length > 0 && (
            <div className={styles.section}>
              <h3><Target size={20} /> Objectifs pédagogiques</h3>
              <ul className={styles.programmeList}>
                {objectifLines.map((line, idx: number) => (
                  <li key={idx}>{line}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Prerequisites */}
          {Prerequis && (
            <div className={styles.section}>
              <h3><ShieldCheck size={20} /> Prérequis recommandés</h3>
              <div style={{ background: '#f8fafc', padding: '16px 20px', borderRadius: '16px', borderLeft: '4px solid #F5A623', fontSize: '14px', color: '#475569' }}>
                {Prerequis}
              </div>
            </div>
          )}

          {/* Syllabus Section */}
          {programmeLines.length > 0 && (
            <div className={styles.section}>
              <h3><CheckCircle2 size={20} /> Syllabus du programme</h3>
              <ul className={styles.programmeList}>
                {programmeLines.map((line, idx: number) => (
                  <li key={idx}>{line}</li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* Footer Actions */}
        <div className={styles.footer}>
          <div className={styles.priceGroup}>
            <div className={styles.label}>Allocation Budget</div>
            <div className={styles.amount}>{Prix?.toLocaleString()} DT</div>
          </div>
          
          <button 
            className={styles.submitBtn}
            onClick={() => onDemander(Id || 0)}
          >
            S'inscrire à cette formation
          </button>
        </div>
      </div>
    </div>
  );
}
