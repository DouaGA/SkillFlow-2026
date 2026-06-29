import * as React from 'react';
import { 
  Target, 
  Zap, 
  CheckCircle2,
  MoreVertical,
  Clock,
  Trash2
} from 'lucide-react';
import styles from './Profil.module.scss';
import { type ICompetence, type IEmployeeCompetency } from '../../../../shared/services/EmployeService';

interface ICompetencesProps {
  competencesMaster: ICompetence[];
  employeeSkills: IEmployeeCompetency[];
  onDelete?: (id: number) => void;
}

export default function Competences({ competencesMaster, employeeSkills, onDelete }: ICompetencesProps): JSX.Element {
  // Mapper les compétences de l'employé avec les infos du master
  const enrichedSkills = employeeSkills.map(es => {
    const master = competencesMaster.find(m => m.Id === es.CompetencyId);
    return {
      ...es,
      Title: master?.Title || 'Compétence inconnue',
      Category: master?.Category || 'Général',
      Description: master?.Description || ''
    };
  });

  if (enrichedSkills.length === 0) {
    return (
      <div className={styles.emptyStateSimple}>
        <Target size={32} color="#94a3b8" />
        <p>Aucune compétence répertoriée pour le moment.</p>
      </div>
    );
  }

  return (
    <div className={styles.competencesSection}>
      <div className={styles.sectionHeader}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Zap size={20} color="#0078d4" />
          <h3 className={styles.panelTitle}>Matrice de Compétences</h3>
        </div>
        <button className={styles.iconBtn}><MoreVertical size={16} /></button>
      </div>

      <div className={styles.skillsGrid}>
        {enrichedSkills.map(skill => (
          <div key={skill.Id} className={styles.skillCard}>
            <div className={styles.skillInfo}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <div 
                  className={styles.skillCategoryBadge} 
                  style={{ backgroundColor: getCategoryColor(skill.Category) }}
                >
                  {skill.Category[0]}
                </div>
                <div>
                  <div className={styles.skillName}>{skill.Title}</div>
                  <div className={styles.skillCategoryName}>{skill.Category}</div>
                </div>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                {onDelete && (
                  <button 
                    className={styles['deleteBtnSmall']} 
                    onClick={() => skill.Id && onDelete(skill.Id)}
                    title="Supprimer cette compétence"
                  >
                    <Trash2 size={16} />
                  </button>
                )}
                <div className={styles.skillLevels}>
                  <span className={styles.currentLevelLabel}>Niveau {skill.CurrentLevel}</span>
                  <span className={styles.targetLevelLabel}>Cible: {skill.TargetLevel}</span>
                </div>
              </div>
            </div>

            <div className={styles.progressContainer}>
              <div className={styles.progressBarBg}>
                <div 
                  className={styles.progressBarFill} 
                  style={{ width: `${(skill.CurrentLevel / 10) * 100}%` }}
                ></div>
                {/* Target Marker */}
                <div 
                  className={styles.targetMarker} 
                  style={{ left: `${(skill.TargetLevel / 10) * 100}%` }}
                  title={`Cible: ${skill.TargetLevel}`}
                ></div>
              </div>
            </div>

            <div className={styles.skillFooter}>
              <div className={styles.lastReview}>
                <Clock size={12} /> {skill.LastAssessmentDate ? `Ech: ${new Date(skill.LastAssessmentDate).toLocaleDateString()}` : 'Non évalué'}
              </div>
              {skill.CurrentLevel >= skill.TargetLevel && (
                <div className={styles.badgeSuccess}>
                  <CheckCircle2 size={12} /> Objectif Atteint
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function getCategoryColor(category: string): string {
  const colors: Record<string, string> = {
    'Technique': '#0078d4',
    'Soft Skills': '#8e44ad',
    'Management': '#d35400',
    'Langues': '#27ae60',
    'IT': '#2980b9'
  };
  return colors[category] || '#7f8c8d';
}



