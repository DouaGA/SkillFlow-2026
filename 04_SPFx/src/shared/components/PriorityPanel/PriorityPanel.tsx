import * as React from 'react';
import { CheckCircle2, AlertCircle, Zap, Clock } from 'lucide-react';
import styles from './PriorityPanel.module.scss';

export interface IPriority {
  id: string;
  title: string;
  status: 'completed' | 'in-progress' | 'pending';
  priority: 'critical' | 'important' | 'normal';
  module: string;
}

interface IPriorityPanelProps {
  priorities?: IPriority[];
  role?: 'RH' | 'Manager' | 'Employee' | 'Formateur' | 'Admin' | 'Fournisseur';
}

export const PriorityPanel: React.FC<IPriorityPanelProps> = ({ priorities, role = 'Manager' }) => {
  const defaultPriorities: IPriority[] = [
    // PRIORITÉ 2 (Important)
    {
      id: 'mgr-kpi',
      title: 'KPIs dashboard fonctionnels',
      status: 'in-progress',
      priority: 'important',
      module: 'Manager'
    },
    {
      id: 'mgr-proj',
      title: 'Validation par projet',
      status: 'pending',
      priority: 'important',
      module: 'Manager'
    },
    {
      id: 'fmt-sessions',
      title: 'Sessions liées aux demandes',
      status: 'pending',
      priority: 'important',
      module: 'Formateur'
    },
    // PRIORITÉ 1 (Critical)
    {
      id: 'emp-error',
      title: 'Erreur soumission demande',
      status: 'pending',
      priority: 'critical',
      module: 'Employee'
    },
    {
      id: 'admin-decision',
      title: 'Onglet Décision - choix multiple',
      status: 'pending',
      priority: 'critical',
      module: 'Admin'
    }
  ];

  const itemsToShow = priorities || defaultPriorities;

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle2 size={16} className={styles.iconCompleted} />;
      case 'in-progress':
        return <Zap size={16} className={styles.iconProgress} />;
      default:
        return <Clock size={16} className={styles.iconPending} />;
    }
  };

  const getPriorityBadge = (priority: string) => {
    switch (priority) {
      case 'critical':
        return <span className={`${styles.badge} ${styles.badgeCritical}`}>🔴 Critical</span>;
      case 'important':
        return <span className={`${styles.badge} ${styles.badgeImportant}`}>🟠 Important</span>;
      default:
        return <span className={`${styles.badge} ${styles.badgeNormal}`}>🟡 Normal</span>;
    }
  };

  const getStatusLabel = (status: string) => {
    switch (status) {
      case 'completed':
        return 'Complété';
      case 'in-progress':
        return 'En cours';
      default:
        return 'À faire';
    }
  };

  const criticalItems = itemsToShow.filter(p => p.priority === 'critical');
  const importantItems = itemsToShow.filter(p => p.priority === 'important');

  return (
    <div className={styles.priorityPanel}>
      <div className={styles.roleTag}>{role}</div>
      
      <div className={styles.header}>
        <AlertCircle size={20} />
        <h2>Priorités</h2>
      </div>

      {/* Section Critical */}
      {criticalItems.length > 0 && (
        <div className={styles.section}>
          <h3 className={styles.sectionTitle}>🔴 CRITICAL</h3>
          <div className={styles.itemsList}>
            {criticalItems.map(item => (
              <div key={item.id} className={`${styles.item} ${styles[`status-${item.status}`]}`}>
                <div className={styles.itemHeader}>
                  <div className={styles.itemIcon}>{getStatusIcon(item.status)}</div>
                  <span className={styles.itemModule}>{item.module}</span>
                </div>
                <p className={styles.itemTitle}>{item.title}</p>
                <div className={styles.itemFooter}>
                  {getPriorityBadge(item.priority)}
                  <span className={styles.status}>{getStatusLabel(item.status)}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Section Important */}
      {importantItems.length > 0 && (
        <div className={styles.section}>
          <h3 className={styles.sectionTitle}>🟠 IMPORTANT (Priorité 2)</h3>
          <div className={styles.itemsList}>
            {importantItems.map(item => (
              <div key={item.id} className={`${styles.item} ${styles[`status-${item.status}`]}`}>
                <div className={styles.itemHeader}>
                  <div className={styles.itemIcon}>{getStatusIcon(item.status)}</div>
                  <span className={styles.itemModule}>{item.module}</span>
                </div>
                <p className={styles.itemTitle}>{item.title}</p>
                <div className={styles.itemFooter}>
                  {getPriorityBadge(item.priority)}
                  <span className={styles.status}>{getStatusLabel(item.status)}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className={styles.footer}>
        <small>📊 Tableau de suivi du projet</small>
      </div>
    </div>
  );
};

export default PriorityPanel;
