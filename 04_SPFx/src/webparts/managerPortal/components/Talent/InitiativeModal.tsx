import * as React from 'react';
import { Target, Users, X, Send } from 'lucide-react';
import { InitiativeService } from '../../../../shared/services/InitiativeService';
import { CompetenceService } from '../../../../shared/services/CompetenceService';
import styles from './InitiativeModal.module.scss';

interface IProps {
  onClose: () => void;
  onSuccess: () => void;
  managerId: number;
  employees: any[];
}

export default function InitiativeModal({ onClose, onSuccess, managerId, employees }: IProps): JSX.Element {
  const [loading, setLoading] = React.useState(false);
  const [skills, setSkills] = React.useState<string[]>([]);
  
  const [formData, setFormData] = React.useState({
    title: '',
    description: '',
    skill: '',
    level: 3,
    participants: [] as number[]
  });

  React.useEffect(() => {
    const loadSkills = async () => {
      const s = await CompetenceService.getAllAvailableSkills();
      setSkills(s);
    };
    void loadSkills();
  }, []);

  const handleSubmit = async () => {
    if (!formData.title || !formData.skill) return;
    
    setLoading(true);
    try {
      await InitiativeService.createInitiative({
        Title: formData.title,
        Description: formData.description,
        CompetenceCible: formData.skill,
        NiveauCible: formData.level,
        ManagerId: managerId,
        Statut: 'Active',
        ParticipantsIds: formData.participants.join(',')
      });
      onSuccess();
    } catch (err) {
      console.error('Error creating initiative:', err);
    } finally {
      setLoading(false);
    }
  };

  const toggleParticipant = (id: number) => {
    setFormData(prev => ({
      ...prev,
      participants: prev.participants.includes(id) 
        ? prev.participants.filter(p => p !== id) 
        : [...prev.participants, id]
    }));
  };

  return (
    <div className={styles.overlay}>
      <div className={styles.modal}>
        <header className={styles.header}>
          <div className={styles.iconBox}><Target size={20} /></div>
          <h3>Nouvelle Initiative Stratégique</h3>
          <button onClick={onClose} className={styles.closeBtn}><X size={20} /></button>
        </header>

        <div className={styles.body}>
          <div className={styles.field}>
            <label>Nom de l'initiative</label>
            <input 
              type="text" 
              placeholder="Ex: Upskilling React Senior" 
              value={formData.title}
              onChange={e => setFormData({...formData, title: e.target.value})}
            />
          </div>

          <div className={styles.row}>
            <div className={styles.field} style={{flex: 2}}>
              <label>Compétence Cible</label>
              <select 
                value={formData.skill}
                onChange={e => setFormData({...formData, skill: e.target.value})}
              >
                <option value="">Sélectionner une compétence...</option>
                {skills.map(s => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
            <div className={styles.field} style={{flex: 1}}>
              <label>Niveau Visé</label>
              <select 
                value={formData.level}
                onChange={e => setFormData({...formData, level: parseInt(e.target.value)})}
              >
                {[1,2,3,4,5].map(l => <option key={l} value={l}>Niv. {l}</option>)}
              </select>
            </div>
          </div>

          <div className={styles.field}>
            <label>Équipe concernée</label>
            <div className={styles.employeeGrid}>
              {employees.map(emp => (
                <div 
                  key={emp.Id} 
                  className={`${styles.empCheck} ${formData.participants.includes(emp.Id) ? styles.selected : ''}`}
                  onClick={() => toggleParticipant(emp.Id)}
                >
                  <Users size={14} />
                  <span>{emp.Title}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        <footer className={styles.footer}>
          <button onClick={onClose} className={styles.cancelBtn}>Annuler</button>
          <button 
            onClick={handleSubmit} 
            className={styles.submitBtn}
            disabled={loading || !formData.title || !formData.skill}
          >
            {loading ? 'Création...' : 'Lancer l\'Initiative'} <Send size={16} />
          </button>
        </footer>
      </div>
    </div>
  );
}
