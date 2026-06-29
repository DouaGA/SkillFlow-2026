import * as React from 'react';
import { IRecentActivitiesProps, IActivity } from './IRecentActivitiesProps';
import { Activity, Clock, User, ArrowRight } from 'lucide-react';
import styles from './RecentActivities.module.scss';

const FALLBACK_ACTIVITIES: IActivity[] = [
  { id: 1, action: 'Nouvelle formation', details: 'Python Avancé', date: new Date().toISOString(), user: 'Admin', color: '#F5A623' },
  { id: 2, action: 'Session confirmée', details: 'Excel Expert', date: new Date().toISOString(), user: 'Admin', color: '#10B981' },
];

export default function RecentActivities({ activities }: IRecentActivitiesProps): JSX.Element {
  const displayActivities: IActivity[] = (activities && activities.length > 0) ? activities : FALLBACK_ACTIVITIES;

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <Activity size={20} color="#F5A623" />
        <h3>Activités récentes</h3>
        <span style={{ marginLeft: 'auto', fontSize: '12px', color: '#A3AED0', fontWeight: 600 }}>
          {displayActivities.length} événement{displayActivities.length !== 1 ? 's' : ''}
        </span>
      </div>
      <div className={styles.tableWrapper}>
        <table className={styles.table}>
          <thead>
            <tr>
              <th className={styles.th}>Action</th>
              <th className={styles.th}>Détails</th>
              <th className={styles.th}>Date</th>
              <th className={styles.th}>Utilisateur</th>
              <th className={styles.th} style={{ textAlign: 'right' }}>Vue</th>
            </tr>
          </thead>
          <tbody>
            {displayActivities.map(a => (
              <tr key={a.id} className={styles.tr}>
                <td className={styles.td}>
                  <div className={styles.actionBadge}>
                    <span
                      className={styles.statusDot}
                      style={{ background: a.color, boxShadow: `0 0 8px ${a.color}66` }}
                    />
                    {a.action}
                  </div>
                </td>
                <td className={styles.td} style={{ fontWeight: 600 }}>{a.details}</td>
                <td className={styles.td}>
                  <div className={styles.dateBadge}>
                    <Clock size={12} style={{ marginRight: '4px' }} />
                    {new Date(a.date).toLocaleDateString('fr-FR')}
                  </div>
                </td>
                <td className={styles.td}>
                  <div className={styles.userBadge}>
                    <User size={14} style={{ marginRight: '6px', color: '#94A3B8' }} />
                    {a.user}
                  </div>
                </td>
                <td className={styles.td} style={{ textAlign: 'right' }}>
                  <button className={styles.iconBtn}>
                    <ArrowRight size={16} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
