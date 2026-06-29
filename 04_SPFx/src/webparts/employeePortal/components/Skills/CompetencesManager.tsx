import * as React from 'react';
import { useEffect, useState } from 'react';
import { CompetenceService, type ICompetence } from '../../services/CompetenceService';

export default function CompetencesManager(): JSX.Element {
  const [items, setItems] = useState<ICompetence[]>([]);
  const [loading, setLoading] = useState(true);
  const [newLabel, setNewLabel] = useState('');

  useEffect(() => {
    const load = async () => {
      try {
        setLoading(true);
        const data = await CompetenceService.getAll();
        setItems(data || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    void load();
  }, []);

  const handleCreate = async () => {
    if (!newLabel) return;
    const created = await CompetenceService.create({ Title: newLabel });
    setItems(prev => [created, ...prev]);
    setNewLabel('');
  };

  const handleDelete = async (id: number) => {
    await CompetenceService.delete(id);
    setItems(prev => prev.filter(i => i.Id !== id));
  };

  return (
    <div>
      <h3>Gestion des compétences</h3>
      <div>
        <input value={newLabel} onChange={e => setNewLabel(e.target.value)} placeholder="Nouvelle compétence" />
        <button onClick={handleCreate}>Ajouter</button>
      </div>
      {loading ? <div>Chargement...</div> : (
        <ul>
          {items.map(i => (
            <li key={i.Id}>
              {i.Title} <button onClick={() => i.Id && handleDelete(i.Id)}>Supprimer</button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
