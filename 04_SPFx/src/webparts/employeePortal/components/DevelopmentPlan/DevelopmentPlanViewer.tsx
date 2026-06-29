import * as React from 'react';
import { useEffect, useState } from 'react';
import { PlanDevService, type IPlanDev } from '../../../../shared/services/PlanDevService';

export default function DevelopmentPlanViewer(): JSX.Element {
  const [plans, setPlans] = useState<IPlanDev[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        setLoading(true);
        const data = await PlanDevService.getAllPlans();
        setPlans(data || []);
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
      <h3>Plan de développement</h3>
      {loading ? <div>Chargement...</div> : (
        <ul>
          {plans.map(p => (
            <li key={p.Id}>{p.FormationsPlanifiees || 'Plan'} — Skills cibles: {p.SkillsCibles?.length || 0}</li>
          ))}
        </ul>
      )}
    </div>
  );
}
