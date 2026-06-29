import * as React from 'react';
import { useEffect, useState } from 'react';
import { NotificationService, type INotification } from '../../../../shared/services/NotificationService';

export default function NotificationsInbox(): JSX.Element {
  const [items, setItems] = useState<INotification[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        setLoading(true);
        const data = await NotificationService.getAllNotifications();
        setItems(data || []);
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
      <h3>Notifications</h3>
      {loading ? <div>Chargement...</div> : (
        <ul>
          {items.map(n => (
            <li key={n.Id}>
              <strong>{n.Subject}</strong> - {n.Body}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
