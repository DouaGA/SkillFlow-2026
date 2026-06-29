import * as React from 'react';
import { Talent9BoxService, ITalent9Box } from '../../services/Talent9BoxService';
import { TrendingUp, RefreshCw } from 'lucide-react';
import styles from './Talent9BoxGrid.module.scss';

interface ITalent9BoxGridProps {
  managerId: number; // 0 pour vue Globale RH
  department?: string;
}

const BOX_METADATA: Record<string, { title: string; class: string; description: string }> = {
  '3-3': { title: 'Star', class: styles.cellStar, description: 'Haute performance & Haut potentiel' },
  '3-2': { title: 'High Performer', class: styles.cellHigh, description: 'Haute performance & Potentiel moyen' },
  '3-1': { title: 'Solid Performer', class: styles.cellCore, description: 'Haute performance & Bas potentiel' },
  '2-3': { title: 'High Potential', class: styles.cellHigh, description: 'Performance moyenne & Haut potentiel' },
  '2-2': { title: 'Core Employee', class: styles.cellCore, description: 'Performance & Potentiel moyens' },
  '2-1': { title: 'Average Performer', class: styles.cellCore, description: 'Performance moyenne & Bas potentiel' },
  '1-3': { title: 'Dilemma', class: styles.cellWarning, description: 'Basse performance & Haut potentiel' },
  '1-2': { title: 'Inconsistent', class: styles.cellWarning, description: 'Basse performance & Potentiel moyen' },
  '1-1': { title: 'Under Performer', class: styles.cellRisk, description: 'Basse performance & Bas potentiel' },
};

export default function Talent9BoxGrid({ managerId, department }: ITalent9BoxGridProps): JSX.Element {
  const [data, setData] = React.useState<ITalent9Box[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [selectedTalent, setSelectedTalent] = React.useState<ITalent9Box | null>(null);
  const [updating, setUpdating] = React.useState(false);

  const loadData = async () => {
    try {
      setLoading(true);
      const matrixData = await Talent9BoxService.getMatrixData(managerId);
      setData(matrixData);
    } catch (error) {
      console.error('Error loading 9-box data:', error);
    } finally {
      setLoading(false);
    }
  };

  React.useEffect(() => {
    void loadData();
  }, [managerId]);

  const handleUpdateScore = async (performance: number, potential: number) => {
    if (!selectedTalent?.Id) return;
    
    try {
      setUpdating(true);
      const success = await Talent9BoxService.updateTalentScore(selectedTalent.Id, performance, potential);
      if (success) {
        // Refresh local data
        setData(prev => prev.map(t => t.Id === selectedTalent.Id ? { ...t, Performance: performance, Potential: potential } : t));
        setSelectedTalent(prev => prev ? { ...prev, Performance: performance, Potential: potential } : null);
      }
    } catch (error) {
      console.error('Error updating score:', error);
    } finally {
      setUpdating(false);
    }
  };

  const getTalentsInBox = (perf: number, pot: number) => {
    return data.filter(t => t.Performance === perf && t.Potential === pot);
  };

  const renderCell = (perf: number, pot: number) => {
    const key = `${perf}-${pot}`;
    const meta = BOX_METADATA[key];
    const talents = getTalentsInBox(perf, pot);

    return (
      <div key={key} className={`${styles.cell} ${meta.class}`}>
        <div className={styles.cellHeader}>
          <span className={styles.cellTitle}>{meta.title}</span>
          {talents.length > 0 && <span className={styles.countBadge}>{talents.length}</span>}
        </div>
        <div className={styles.talentList}>
          {talents.map(t => (
            <div 
              key={t.Id} 
              className={styles.talentAvatar}
              title={`${t.EmployeNom} - ${t.Notes}`}
              onClick={() => setSelectedTalent(t)}
            >
              {t.EmployeNom?.charAt(0) || 'E'}
            </div>
          ))}
        </div>
      </div>
    );
  };

  if (loading) return <div>Chargement de la matrice...</div>;

  return (
    <div className={styles.matrixCard}>
      <div className={styles.matrixHeader}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <TrendingUp size={24} color="#4318FF" />
          <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 800, color: '#1B2559' }}>
            {managerId === 0 ? "Cartographie Globale des Talents" : "Matrice de Potentiel vs Performance"}
          </h3>
        </div>
        <p style={{ color: '#A3AED0', fontSize: '13px', marginTop: '4px' }}>
          {managerId === 0 
            ? "Vue consolidée des talents sur l'ensemble de l'organisation." 
            : "Visualisez et gérez les talents de votre équipe selon le modèle 9-Box."}
        </p>
      </div>

      <div className={styles.matrixGrid}>
        <div className={styles.yAxisLabel}>Performance</div>
        
        {/* Row 3: High Performance */}
        {renderCell(3, 1)}
        {renderCell(3, 2)}
        {renderCell(3, 3)}

        {/* Axis placeholder */}
        <div />

        {/* Row 2: Moderate Performance */}
        {renderCell(2, 1)}
        {renderCell(2, 2)}
        {renderCell(2, 3)}

        {/* Axis placeholder */}
        <div />

        {/* Row 1: Low Performance */}
        {renderCell(1, 1)}
        {renderCell(1, 2)}
        {renderCell(1, 3)}

        <div />
        <div className={styles.xAxisLabel}>Potentiel</div>
      </div>

      <div className={styles.legend}>
        <div className={styles.legendItem}><div className={styles.dot} style={{ background: '#05CD99' }} /> Stars & Core</div>
        <div className={styles.legendItem}><div className={styles.dot} style={{ background: '#4318FF' }} /> High Potentials</div>
        <div className={styles.legendItem}><div className={styles.dot} style={{ background: '#FFB547' }} /> Dilemmas</div>
        <div className={styles.legendItem}><div className={styles.dot} style={{ background: '#EE5D50' }} /> Under Performers</div>
      </div>

      {selectedTalent && (
        <div style={{ marginTop: '20px', padding: '16px', background: '#F4F7FE', borderRadius: '16px', display: 'flex', gap: '16px', alignItems: 'flex-start' }}>
          <div style={{ background: '#4318FF', color: 'white', width: '48px', height: '48px', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '20px', fontWeight: 800 }}>
             {selectedTalent.EmployeNom?.charAt(0)}
          </div>
          
          <div className={styles.updateContainer}>
            <div>
              <div className={styles.updateTitle}>Détails pour {selectedTalent.EmployeNom}</div>
              <div className={styles.updateNotes}>{selectedTalent.Notes || 'Aucune note stratégique saisie.'}</div>
            </div>

            {/* Modification autorisée pour les managers, ou lecture seule pour RH (pour l'instant on laisse modifiable si on veut) */}
            <div className={styles.selectors}>
              <div className={styles.selectorGroup}>
                <label>Performance</label>
                <select 
                  value={selectedTalent.Performance} 
                  disabled={updating}
                  onChange={(e) => void handleUpdateScore(parseInt(e.target.value), selectedTalent.Potential)}
                >
                  <option value={1}>1 - Basse</option>
                  <option value={2}>2 - Moyenne</option>
                  <option value={3}>3 - Haute</option>
                </select>
              </div>

              <div className={styles.selectorGroup}>
                <label>Potentiel</label>
                <select 
                  value={selectedTalent.Potential} 
                  disabled={updating}
                  onChange={(e) => void handleUpdateScore(selectedTalent.Performance, parseInt(e.target.value))}
                >
                  <option value={1}>1 - Bas</option>
                  <option value={2}>2 - Moyen</option>
                  <option value={3}>3 - Haut</option>
                </select>
              </div>

              {updating && (
                <div style={{ alignSelf: 'center', marginLeft: '8px' }}>
                  <RefreshCw size={16} className="spin" style={{ color: '#4318FF' }} />
                </div>
              )}
            </div>
          </div>
          
          <button 
            style={{ marginLeft: 'auto', background: 'white', border: 'none', padding: '6px 12px', borderRadius: '8px', cursor: 'pointer', fontWeight: 700, color: '#4318FF', boxShadow: '0 2px 4px rgba(0,0,0,0.05)' }}
            onClick={() => setSelectedTalent(null)}
          >
            Fermer
          </button>
        </div>
      )}
    </div>
  );
}
