import * as React from 'react';
import { useEffect, useState } from 'react';
import { PortfolioService, type IPortfolioItem } from '../../services/PortfolioService';

export default function PortfolioManager(): JSX.Element {
  const [items, setItems] = useState<IPortfolioItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [title, setTitle] = useState('');

  useEffect(() => {
    const load = async () => {
      try {
        setLoading(true);
        const data = await PortfolioService.getAll();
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
    if (!title) return;
    const created = await PortfolioService.create({ Title: title });
    setItems(prev => [created, ...prev]);
    setTitle('');
  };

  const handleDelete = async (id: number) => {
    await PortfolioService.delete(id);
    setItems(prev => prev.filter(i => i.Id !== id));
  };

  return (
    <div>
      <h3>Portfolio & Certificats</h3>
      <div>
        <input value={title} onChange={e => setTitle(e.target.value)} placeholder="Titre" />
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
