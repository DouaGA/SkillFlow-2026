/**
 * RecommandationsWidget.tsx
 * Composant SPFx — Affiche les recommandations de formations
 */

import * as React from 'react';
import { useState, useEffect } from 'react';
import { RecommandationService, IRecommandation } from '../services/RecommandationService';

interface IRecommandationsWidgetProps {
  context: any;
  employeId: number;
  topN?: number;
}

const RecommandationsWidget: React.FC<IRecommandationsWidgetProps> = ({
  employeId,
  topN = 5
}) => {
  const [recommandations, setRecommandations] = useState<IRecommandation[]>([]);
  const [chargement, setChargement] = useState(true);
  const [erreur, setErreur] = useState<string | null>(null);

  useEffect(() => {
    chargerRecommandations();
  }, [employeId]);

  const chargerRecommandations = async (): Promise<void> => {
    try {
      setChargement(true);
      setErreur(null);
      const recos = await RecommandationService.recommander(employeId, topN);
      setRecommandations(recos);
    } catch (e: any) {
      setErreur(`Erreur : ${e.message}`);
      console.error('❌ Erreur chargement recommandations:', e);
    } finally {
      setChargement(false);
    }
  };

  const couleurPriorite = (p: string): string => {
    if (p === 'Haute') return '#d63031';
    if (p === 'Moyenne') return '#e17055';
    return '#636e72';
  };

  const barreScore = (score: number, couleur: string): JSX.Element => (
    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 4 }}>
      <div style={{ flex: 1, height: 4, background: '#eee', borderRadius: 2, overflow: 'hidden' }}>
        <div style={{
          width: `${Math.round(score * 100)}%`,
          height: '100%',
          background: couleur,
          borderRadius: 2,
          transition: 'width 0.6s ease'
        }} />
      </div>
      <span style={{ fontSize: 11, color: '#636e72', minWidth: 32 }}>
        {Math.round(score * 100)}%
      </span>
    </div>
  );

  if (chargement) return (
    <div style={{ padding: 24, textAlign: 'center', color: '#636e72' }}>
      ⏳ Analyse de vos compétences en cours...
    </div>
  );

  if (erreur) return (
    <div style={{ padding: 16, color: '#d63031', background: '#fff5f5', borderRadius: 8 }}>
      ⚠️ {erreur}
    </div>
  );

  return (
    <div style={{ fontFamily: 'Segoe UI, sans-serif', maxWidth: 800 }}>

      <h3 style={{ fontSize: 16, fontWeight: 600, marginBottom: 16, color: '#2d3436' }}>
        🎓 Formations recommandées pour vous
      </h3>

      {recommandations.length === 0 ? (
        <p style={{ color: '#636e72', textAlign: 'center', padding: '20px 0' }}>
          ℹ️ Aucune recommandation disponible. Vérifiez que le catalogue est bien renseigné.
        </p>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          {recommandations.map((reco, index) => (
            <div key={reco.formation.Id} style={{
              background: '#fff',
              border: `1px solid ${reco.priorite === 'Haute' ? '#fab1a0' : '#dfe6e9'}`,
              borderLeft: `4px solid ${couleurPriorite(reco.priorite)}`,
              borderRadius: 8,
              padding: '16px 20px',
              boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
            }}>
              {/* En-tête */}
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                    <span style={{
                      background: '#2d3436', color: '#fff',
                      borderRadius: '50%', width: 24, height: 24,
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                      fontSize: 12, fontWeight: 700, flexShrink: 0
                    }}>{index + 1}</span>
                    <strong style={{ fontSize: 15, color: '#2d3436' }}>
                      {reco.formation.Title}
                    </strong>
                  </div>
                  <div style={{ marginTop: 4, marginLeft: 34, fontSize: 12, color: '#636e72' }}>
                    {reco.formation.Domaine || 'Formation'} · <strong>{reco.formation.Niveau}</strong> · {reco.formation.DureeJours || '?'}j
                  </div>
                </div>
                <span style={{
                  background: couleurPriorite(reco.priorite) + '20',
                  color: couleurPriorite(reco.priorite),
                  border: `1px solid ${couleurPriorite(reco.priorite)}40`,
                  borderRadius: 4, padding: '4px 10px', fontSize: 11, fontWeight: 600,
                  whiteSpace: 'nowrap'
                }}>
                  {reco.priorite === 'Haute' ? '🔴 Priorité haute' :
                   reco.priorite === 'Moyenne' ? '🟡 Priorité moyenne' : '⚪ Optionnel'}
                </span>
              </div>

              {/* Raison */}
              <div style={{
                margin: '10px 0 10px 34px', fontSize: 12,
                color: '#0984e3', fontStyle: 'italic'
              }}>
                💡 {reco.raison}
              </div>

              {/* Barre de score global */}
              <div style={{ marginLeft: 34 }}>
                <div style={{ fontSize: 11, color: '#b2bec3', marginBottom: 6 }}>
                  <strong>Score global : {Math.round(reco.scoreTotal * 100)}%</strong>
                </div>
                {barreScore(reco.scoreTotal, couleurPriorite(reco.priorite))}
              </div>

              {/* Bouton d'action */}
              <div style={{ marginTop: 12, marginLeft: 34 }}>
                <button style={{
                  background: couleurPriorite(reco.priorite),
                  color: '#fff',
                  border: 'none',
                  borderRadius: 4,
                  padding: '6px 12px',
                  fontSize: 12,
                  fontWeight: 600,
                  cursor: 'pointer',
                  transition: 'opacity 0.2s'
                }} onMouseOver={(e) => (e.currentTarget.style.opacity = '0.9')}
                   onMouseOut={(e) => (e.currentTarget.style.opacity = '1')}>
                  + Ajouter à mes demandes
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      <div style={{ marginTop: 20, fontSize: 11, color: '#b2bec3', textAlign: 'right' }}>
        ⏰ Dernière analyse : {new Date().toLocaleDateString('fr-FR', { weekday: 'short', year: 'numeric', month: 'short', day: 'numeric' })}
        <button
          onClick={chargerRecommandations}
          style={{
            marginLeft: 12, fontSize: 11, color: '#0984e3',
            background: 'none', border: 'none', cursor: 'pointer', padding: 0,
            fontWeight: 600
          }}
        >
          🔄 Actualiser
        </button>
      </div>
    </div>
  );
};

export default RecommandationsWidget;
