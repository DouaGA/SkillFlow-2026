import * as React from 'react';
import { IStatsCardsProps } from './IStatsCardsProps';
import { BookOpen, Users, Calendar, UserCheck, ShieldCheck, CreditCard } from 'lucide-react';
import styles from './StatsCards.module.scss';

export default function StatsCards({ stats }: IStatsCardsProps): JSX.Element {
  return (
    <div className={styles.grid}>
      <StatCard 
        icon={<BookOpen size={24} />} 
        value={stats.formations} 
        label="Formations" 
        color="#E6640D" 
        bgColor="rgba(230, 100, 13, 0.1)" 
      />
      <StatCard 
        icon={<Users size={24} />} 
        value={stats.formateurs} 
        label="Formateurs" 
        color="#0A192F" 
        bgColor="rgba(10, 25, 47, 0.1)" 
      />
      <StatCard 
        icon={<Calendar size={24} />} 
        value={stats.sessions} 
        label="Sessions" 
        color="#E6640D" 
        bgColor="rgba(230, 100, 13, 0.1)" 
      />
      <StatCard 
        icon={<UserCheck size={24} />} 
        value={stats.inscriptions} 
        label="Inscrits" 
        color="#0A192F" 
        bgColor="rgba(10, 25, 47, 0.1)" 
      />
      <StatCard 
        icon={<ShieldCheck size={24} />} 
        value={stats.certificats} 
        label="Certificats" 
        color="#E6640D" 
        bgColor="rgba(230, 100, 13, 0.1)" 
      />
      <StatCard 
        icon={<CreditCard size={24} />} 
        value={`${stats.budgetMois} DT`} 
        label="Budget mois" 
        color="#0A192F" 
        bgColor="rgba(10, 25, 47, 0.1)" 
      />
    </div>
  );
}

function StatCard({ 
  icon, 
  value, 
  label, 
  color, 
  bgColor 
}: { 
  icon: JSX.Element; 
  value: string | number; 
  label: string; 
  color: string;
  bgColor: string;
}): JSX.Element {
  return (
    <div className={styles.card}>
      <div 
        className={styles.iconWrapper} 
        style={{ '--stat-color': color, '--stat-bg': bgColor } as React.CSSProperties}
      >
        {icon}
      </div>
      <div className={styles.info}>
        <div className={styles.value}>{value}</div>
        <div className={styles.label}>{label}</div>
      </div>
    </div>
  );
}
