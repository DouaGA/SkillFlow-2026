import * as React from 'react';
import { useSfNavActive } from '../../../../shared/hooks/useSfNavActive';
import { Header } from '../../../../shared/components/Header/Header';
import styles from './Layout.module.scss';
import {
  BarChart3,
  CheckCircle,
  DollarSign,
  Users,
  BookOpen,
  TrendingUp,
  Calendar
} from 'lucide-react';

export interface ILayoutProps {
  children: React.ReactNode;
  user: { name: string; email: string };
  activeTab: string;
  onTabChange: (tab: string) => void;
}

const NAV_ITEMS = [
  { id: 'validations', label: 'Décisions', icon: CheckCircle },
  { id: 'dashboard', label: 'Tableau de Bord', icon: BarChart3 },
  { id: 'suivi', label: 'Suivi Employés', icon: Users },
  { id: 'sessions', label: 'Sessions', icon: Calendar },
  { id: 'budget', label: 'Budget', icon: DollarSign },
  { id: 'catalogue', label: 'Catalogue', icon: BookOpen },
  { id: 'analytics', label: 'Analytics', icon: TrendingUp }
];

export default function Layout({ children, user, activeTab, onTabChange }: ILayoutProps): JSX.Element {
  const sfExtActive = useSfNavActive('rh');

  return (
    <div className={styles.outer}>
      <Header user={user} pageTitle="Portail RH - Administration" />

      {/* Sub-nav — hidden when global BeeExpert extension is active */}
      {!sfExtActive && (
        <div className={styles.subNav}>
          <div className={styles.tabItems}>
            {NAV_ITEMS.map(item => {
              const Icon = item.icon;
              return (
                <button
                  key={item.id}
                  className={`${styles.tabBtn} ${activeTab === item.id ? styles.activeTab : ''}`}
                  onClick={() => onTabChange(item.id)}
                  title={item.label}
                >
                  <Icon size={16} />
                  {item.label}
                  {activeTab === item.id && <div className={styles.activeIndicator} />}
                </button>
              );
            })}
          </div>
        </div>
      )}

      <main className={styles.main}>
        {children}
      </main>
    </div>
  );
}
