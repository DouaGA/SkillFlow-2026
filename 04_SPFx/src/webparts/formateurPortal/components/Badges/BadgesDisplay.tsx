/**
 * BadgesDisplay.tsx
 * Component to display formateur badges and rewards (OPTION 3)
 * Shows earned badges, budget, and redemption options
 */

import * as React from 'react';
import { useState, useEffect } from 'react';
import { FormatorBadgeService, IFormatorStats, BadgeType } from '@/shared/services/FormatorBadgeService';
import { 
  TrendingUp, 
  Zap, 
  Gift,
  Users,
  Clock,
  Target
} from 'lucide-react';

export interface IBadgesDisplayProps {
  formateurId: number;
  formateurEmail: string;
}

export default function BadgesDisplay({
  formateurId,
  formateurEmail
}: IBadgesDisplayProps): JSX.Element {
  const [stats, setStats] = useState<IFormatorStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    loadStats();
  }, [formateurId, refreshKey]);

  const loadStats = async () => {
    try {
      setLoading(true);
      setError(null);
      console.log(`📊 Loading stats for formator ${formateurId}...`);
      const data = await FormatorBadgeService.getFormatorStats(formateurId);
      setStats(data);
      console.log(`✅ Stats loaded:`, data);
    } catch (err: any) {
      const errorMsg = err instanceof Error ? err.message : String(err);
      console.error('❌ Error loading stats:', errorMsg);
      setError(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div style={{ padding: '20px', textAlign: 'center', color: '#707EAE' }}>
        ⏳ Chargement des statistiques...
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ padding: '20px', backgroundColor: '#ffebee', borderRadius: '8px', color: '#d13438' }}>
        ❌ Erreur: {error}
      </div>
    );
  }

  if (!stats) {
    return <div style={{ padding: '20px' }}>Aucune statistique disponible</div>;
  }

  return (
    <div style={containerStyle}>
      {/* HEADER */}
      <div style={headerStyle}>
        <h2 style={headingStyle}>🏅 Vos Badges & Récompenses</h2>
        <button onClick={() => setRefreshKey(k => k + 1)} style={refreshButtonStyle}>
          🔄 Actualiser
        </button>
      </div>

      {/* STATS GRID */}
      <div style={statsGridStyle}>
        <StatCard icon={<Target size={20} />} label="Sessions complétées" value={stats.TotalSessionsCompleted} />
        <StatCard icon={<Users size={20} />} label="Total participants" value={stats.TotalParticipants} />
        <StatCard icon={<TrendingUp size={20} />} label="Score moyen" value={`${stats.AverageScore}%`} />
        <StatCard icon={<Clock size={20} />} label="Heures dispensées" value={`${stats.TotalHoursDelivered}h`} />
        <StatCard icon={<Zap size={20} />} label="Taux d'acceptance" value={`${stats.AcceptanceRate}%`} />
        <StatCard icon={<Gift size={20} />} label="Budget gagné" value={`${stats.TotalRewardsBudget}€`} highlight />
      </div>

      {/* BADGES SECTION */}
      <div style={sectionStyle}>
        <h3 style={sectionHeadingStyle}>🎖️ Badges Débloqués ({stats.TotalBadges})</h3>
        {stats.TotalBadges > 0 ? (
          <div style={badgesGridStyle}>
            {getBadgesForStats(stats).map((badge, idx) => (
              <BadgeCard key={idx} badgeType={badge.type} description={badge.description} />
            ))}
          </div>
        ) : (
          <p style={{ color: '#707EAE', fontSize: '13px' }}>
            📈 Complétez plus de sessions pour débloquer des badges!
          </p>
        )}
      </div>

      {/* PROGRESSION SECTION */}
      <div style={sectionStyle}>
        <h3 style={sectionHeadingStyle}>📈 Votre Progression</h3>
        <div style={progressionsStyle}>
          <ProgressionItem
            title="Formateur Bronze"
            target={5}
            current={stats.TotalSessionsCompleted}
            description="5 sessions complétées"
          />
          <ProgressionItem
            title="Formateur Argent"
            target={15}
            current={stats.TotalSessionsCompleted}
            description="15 sessions complétées"
          />
          <ProgressionItem
            title="Formateur Or"
            target={30}
            current={stats.TotalSessionsCompleted}
            description="30 sessions complétées"
          />
          <ProgressionItem
            title="Excellence Pédagogique"
            target={85}
            current={stats.AverageScore}
            description="Score moyen >= 85%"
            percentage
          />
        </div>
      </div>

      {/* BUDGET REDEMPTION SECTION */}
      <div style={sectionStyle}>
        <h3 style={sectionHeadingStyle}>💰 Votre Portefeuille Virtuel</h3>
        <div style={budgetBoxStyle}>
          <div style={budgetDisplayStyle}>
            <span style={budgetLabelStyle}>Budget disponible:</span>
            <span style={budgetValueStyle}>{stats.TotalRewardsBudget}€</span>
          </div>
          <p style={budgetInfoStyle}>
            Utilisez votre budget pour:
          </p>
          <div style={redemptionOptionsStyle}>
            <RedemptionOption icon="📚" label="Formation personnelle" />
            <RedemptionOption icon="💻" label="Équipement" />
            <RedemptionOption icon="⏰" label="Jours libres" />
          </div>
          <button style={redemptionButtonStyle} onClick={() => alert('Fonctionnalité de rachat en développement')}>
            Utiliser mon budget
          </button>
        </div>
      </div>
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════
// HELPER COMPONENTS
// ═══════════════════════════════════════════════════════════════

function StatCard({
  icon,
  label,
  value,
  highlight = false
}: {
  icon: React.ReactNode;
  label: string;
  value: string | number;
  highlight?: boolean;
}): JSX.Element {
  return (
    <div style={{ ...statCardStyle, ...(highlight ? statCardHighlightStyle : {}) }}>
      <div style={statIconStyle}>{icon}</div>
      <p style={statLabelStyle}>{label}</p>
      <p style={statValueStyle}>{value}</p>
    </div>
  );
}

function BadgeCard({
  badgeType,
  description
}: {
  badgeType: BadgeType;
  description: string;
}): JSX.Element {
  const badgeIcon: Record<BadgeType, string> = {
    [BadgeType.BRONZE]: '🥉',
    [BadgeType.SILVER]: '🥈',
    [BadgeType.GOLD]: '🥇',
    [BadgeType.PLATINUM]: '💎',
    [BadgeType.BEE_EXPERT]: '🐝',
    [BadgeType.EXCELLENCE]: '⭐',
    [BadgeType.ENGAGEMENT]: '💪'
  };

  return (
    <div style={badgeCardStyle}>
      <span style={{ fontSize: '32px', marginBottom: '8px', display: 'block' }}>
        {badgeIcon[badgeType]}
      </span>
      <p style={badgeNameStyle}>{badgeType}</p>
      <p style={badgeDescriptionStyle}>{description}</p>
    </div>
  );
}

function ProgressionItem({
  title,
  target,
  current,
  description,
  percentage = false
}: {
  title: string;
  target: number;
  current: number;
  description: string;
  percentage?: boolean;
}): JSX.Element {
  const progress = Math.min((current / target) * 100, 100);
  const isComplete = current >= target;

  return (
    <div style={progressionItemStyle}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
        <p style={progressionTitleStyle}>{title}</p>
        <span style={{ fontSize: '12px', color: '#707EAE', fontWeight: 600 }}>
          {current.toFixed(percentage ? 1 : 0)}/{target}
        </span>
      </div>
      <div style={progressBarContainerStyle}>
        <div
          style={{
            ...progressBarStyle,
            width: `${progress}%`,
            backgroundColor: isComplete ? '#2e7d32' : '#ff9800'
          }}
        />
      </div>
      <p style={progressionDescriptionStyle}>{description}</p>
    </div>
  );
}

function RedemptionOption({
  icon,
  label
}: {
  icon: string;
  label: string;
}): JSX.Element {
  return (
    <div style={redemptionOptionStyle}>
      <span style={{ fontSize: '20px', marginRight: '8px' }}>{icon}</span>
      <span style={{ fontSize: '13px', color: '#2D3869' }}>{label}</span>
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════
// STYLES
// ═══════════════════════════════════════════════════════════════

const containerStyle: React.CSSProperties = {
  backgroundColor: '#f8fafc',
  borderRadius: '12px',
  padding: '20px',
  marginBottom: '20px'
};

const headerStyle: React.CSSProperties = {
  display: 'flex',
  justifyContent: 'space-between',
  alignItems: 'center',
  marginBottom: '20px',
  paddingBottom: '12px',
  borderBottom: '2px solid #e8eef7'
};

const headingStyle: React.CSSProperties = {
  margin: 0,
  fontSize: '18px',
  fontWeight: 800,
  color: '#2D3869'
};

const refreshButtonStyle: React.CSSProperties = {
  padding: '8px 16px',
  borderRadius: '6px',
  border: '1px solid #e0e5f2',
  backgroundColor: 'white',
  color: '#2D3869',
  cursor: 'pointer',
  fontWeight: 600,
  fontSize: '12px',
  transition: 'background-color 0.2s'
};

const statsGridStyle: React.CSSProperties = {
  display: 'grid',
  gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
  gap: '12px',
  marginBottom: '24px'
};

const statCardStyle: React.CSSProperties = {
  backgroundColor: 'white',
  borderRadius: '8px',
  border: '1px solid #e8eef7',
  padding: '12px',
  textAlign: 'center'
};

const statCardHighlightStyle: React.CSSProperties = {
  backgroundColor: '#e8f5e9',
  borderColor: '#c8e6c9'
};

const statIconStyle: React.CSSProperties = {
  color: '#ff9800',
  marginBottom: '8px'
};

const statLabelStyle: React.CSSProperties = {
  margin: '0 0 4px 0',
  fontSize: '11px',
  color: '#707EAE',
  fontWeight: 700,
  textTransform: 'uppercase'
};

const statValueStyle: React.CSSProperties = {
  margin: 0,
  fontSize: '18px',
  fontWeight: 800,
  color: '#2D3869'
};

const sectionStyle: React.CSSProperties = {
  marginBottom: '24px'
};

const sectionHeadingStyle: React.CSSProperties = {
  margin: '0 0 12px 0',
  fontSize: '14px',
  fontWeight: 700,
  color: '#2D3869'
};

const badgesGridStyle: React.CSSProperties = {
  display: 'grid',
  gridTemplateColumns: 'repeat(auto-fill, minmax(120px, 1fr))',
  gap: '12px'
};

const badgeCardStyle: React.CSSProperties = {
  backgroundColor: 'white',
  borderRadius: '8px',
  border: '2px solid #ffd54f',
  padding: '12px',
  textAlign: 'center',
  boxShadow: '0 2px 8px rgba(255, 213, 79, 0.2)'
};

const badgeNameStyle: React.CSSProperties = {
  margin: '0 0 4px 0',
  fontSize: '12px',
  fontWeight: 700,
  color: '#2D3869'
};

const badgeDescriptionStyle: React.CSSProperties = {
  margin: 0,
  fontSize: '10px',
  color: '#707EAE'
};

const progressionsStyle: React.CSSProperties = {
  display: 'grid',
  gridTemplateColumns: '1fr 1fr',
  gap: '16px'
};

const progressionItemStyle: React.CSSProperties = {
  backgroundColor: 'white',
  borderRadius: '8px',
  border: '1px solid #e8eef7',
  padding: '12px'
};

const progressionTitleStyle: React.CSSProperties = {
  margin: 0,
  fontSize: '12px',
  fontWeight: 700,
  color: '#2D3869'
};

const progressBarContainerStyle: React.CSSProperties = {
  height: '6px',
  backgroundColor: '#e8eef7',
  borderRadius: '3px',
  overflow: 'hidden',
  marginBottom: '4px'
};

const progressBarStyle: React.CSSProperties = {
  height: '100%',
  transition: 'width 0.3s ease-out'
};

const progressionDescriptionStyle: React.CSSProperties = {
  margin: 0,
  fontSize: '10px',
  color: '#707EAE'
};

const budgetBoxStyle: React.CSSProperties = {
  backgroundColor: 'white',
  borderRadius: '8px',
  border: '2px solid #4caf50',
  padding: '16px'
};

const budgetDisplayStyle: React.CSSProperties = {
  display: 'flex',
  justifyContent: 'space-between',
  alignItems: 'center',
  marginBottom: '12px',
  padding: '12px',
  backgroundColor: '#e8f5e9',
  borderRadius: '6px'
};

const budgetLabelStyle: React.CSSProperties = {
  fontSize: '13px',
  color: '#2D3869',
  fontWeight: 700
};

const budgetValueStyle: React.CSSProperties = {
  fontSize: '24px',
  fontWeight: 800,
  color: '#2e7d32'
};

const budgetInfoStyle: React.CSSProperties = {
  margin: '0 0 12px 0',
  fontSize: '12px',
  color: '#707EAE',
  fontWeight: 600
};

const redemptionOptionsStyle: React.CSSProperties = {
  display: 'grid',
  gridTemplateColumns: 'repeat(auto-fit, minmax(120px, 1fr))',
  gap: '8px',
  marginBottom: '12px'
};

const redemptionOptionStyle: React.CSSProperties = {
  display: 'flex',
  alignItems: 'center',
  padding: '8px',
  backgroundColor: '#f5f5f5',
  borderRadius: '6px',
  fontSize: '12px'
};

const redemptionButtonStyle: React.CSSProperties = {
  width: '100%',
  padding: '10px',
  borderRadius: '6px',
  border: 'none',
  backgroundColor: '#2e7d32',
  color: 'white',
  fontWeight: 700,
  fontSize: '13px',
  cursor: 'pointer',
  transition: 'background-color 0.2s'
};

// Helper function
function getBadgesForStats(stats: IFormatorStats): Array<{ type: BadgeType; description: string }> {
  const badges: Array<{ type: BadgeType; description: string }> = [];

  if (stats.TotalSessionsCompleted >= 5) {
    badges.push({ type: BadgeType.BRONZE, description: '5 sessions' });
  }
  if (stats.TotalSessionsCompleted >= 15) {
    badges.push({ type: BadgeType.SILVER, description: '15 sessions' });
  }
  if (stats.TotalSessionsCompleted >= 30) {
    badges.push({ type: BadgeType.GOLD, description: '30 sessions' });
  }
  if (stats.TotalSessionsCompleted >= 50) {
    badges.push({ type: BadgeType.PLATINUM, description: '50 sessions' });
  }
  if (stats.AverageScore >= 85) {
    badges.push({ type: BadgeType.EXCELLENCE, description: `Score: ${stats.AverageScore}%` });
  }
  if (stats.AcceptanceRate === 100 && stats.TotalSessionsCompleted >= 5) {
    badges.push({ type: BadgeType.ENGAGEMENT, description: '100% acceptance' });
  }

  return badges;
}
