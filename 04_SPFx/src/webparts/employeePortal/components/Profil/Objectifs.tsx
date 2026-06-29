import * as React from 'react';
import { useState } from 'react';
import { IObjectifsProps } from './IObjectifsProps';
import { Target, CheckCircle2, Circle, Star, Rocket, BookOpen } from 'lucide-react';
import styles from './Profil.module.scss';

export default function Objectifs({ objectifs }: IObjectifsProps): JSX.Element {
  // Mock data if empty for demonstration of "Plan de Développement" enrichment
  const defaultObjectifs = objectifs && objectifs.length > 0 ? objectifs : [
    { id: 1, description: 'Maîtriser React & SPFx (Niveau Avancé)', atteint: false, type: 'Technique' },
    { id: 2, description: 'Certification Azure Fundamentals (AZ-900)', atteint: true, type: 'Certification' },
    { id: 3, description: 'Améliorer la gestion du temps et priorisation', atteint: false, type: 'Soft Skill' },
    { id: 4, description: 'Anglais Professionnel : Niveau B2', atteint: false, type: 'Langue' }
  ];

  const [items, setItems] = useState(defaultObjectifs);

  const toggleObjectif = (id: number): void => {
    setItems(items.map(item =>
      item.id === id ? { ...item, atteint: !item.atteint } : item
    ));
  };

  const getIcon = (type?: string) => {
    switch(type) {
      case 'Technique': return <Rocket size={18} color="#4F46E5" />;
      case 'Certification': return <Star size={18} color="#DB2777" />;
      case 'Soft Skill': return <BookOpen size={18} color="#7C3AED" />;
      default: return <Target size={18} color="#10B981" />;
    }
  };

  return (
    <div className={styles.objectifsRoadmap}>
      {items.map((obj: any) => (
        <div 
          key={obj.id} 
          className={`${styles.objectifItem} ${obj.atteint ? styles.completed : ''}`}
          onClick={() => toggleObjectif(obj.id)}
        >
          <div className={styles.objectifIcon}>
            {getIcon(obj.type)}
          </div>
          
          <div className={styles.objectifContent}>
            <div className={styles.objectifHeader}>
              <span className={styles.objectifType}>{obj.type || 'Objectif'}</span>
              {obj.atteint && <span className={styles.completedBadge}>Terminé</span>}
            </div>
            <div className={styles.objectifDescription}>{obj.description}</div>
          </div>

          <div className={styles.objectifStatus}>
            {obj.atteint ? 
              <CheckCircle2 size={24} className={styles.checkIcon} /> : 
              <Circle size={24} className={styles.circleIcon} />
            }
          </div>
        </div>
      ))}
    </div>
  );
}

