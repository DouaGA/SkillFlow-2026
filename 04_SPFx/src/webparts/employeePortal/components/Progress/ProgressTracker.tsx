import * as React from 'react';
import { useEffect, useState, useContext } from 'react';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { EmployeService } from '../../../../shared/services/EmployeService';

type SimpleProgress = {
  Id?: number;
  FormationTitre?: string;
  Statut?: string;
  ProgressPercentage?: number;
};

export default function ProgressTracker(): JSX.Element {
  const { userProfile } = useContext(SharePointContext);
  const [progress, setProgress] = useState<SimpleProgress[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        setLoading(true);
        if (userProfile && userProfile.Id) {
          const av = await EmployeService.getAvancements(userProfile.Id);
          const mapped = (av || []).map((a: any) => ({
            Id: a.Id,
            FormationTitre: a.Title,
            Statut: a.TrainingCompleted ? 'Terminé' : 'En cours',
            ProgressPercentage: a.TrainingCompleted ? 100 : 0
          }));
          setProgress(mapped);
        } else {
          setProgress([]);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    void load();
  }, []);

  return (
    <div>
      <h3>Avancement en formation</h3>
      {loading ? <div>Chargement...</div> : (
        <ul>
          {progress.map(p => (
            <li key={p.Id}>{p.FormationTitre} — {p.Statut} ({p.ProgressPercentage}%)</li>
          ))}
        </ul>
      )}
    </div>
  );
}
