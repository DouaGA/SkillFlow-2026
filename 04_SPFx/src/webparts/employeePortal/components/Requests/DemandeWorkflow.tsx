import * as React from 'react';
import { useEffect, useState } from 'react';
import { DemandeService, type IDemande } from '../../../../shared/services/DemandeService';

export default function DemandeWorkflow(): JSX.Element {
  const [demandes, setDemandes] = useState<IDemande[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        setLoading(true);
        const data = await DemandeService.getAll();
        setDemandes(data || []);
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
      <h3>Suivi des demandes</h3>
      {loading ? <div>Chargement...</div> : (
        <table>
          <thead>
            <tr>
              <th>Référence</th>
              <th>Formation</th>
              <th>Demandeur</th>
              <th>Etat</th>
              <th>Dernière mise à jour</th>
            </tr>
          </thead>
          <tbody>
            {demandes.map(d => (
              <tr key={d.Id}>
                <td>{d.Id}</td>
                <td>{d.FormationTitre}</td>
                <td>{d.EmployeNom || d.EmployeEmail}</td>
                <td>{d.Status || 'En attente'}</td>
                <td>{d.DateSoumission || d.DateApprobationManager || d.DateApprobationRH || ''}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
