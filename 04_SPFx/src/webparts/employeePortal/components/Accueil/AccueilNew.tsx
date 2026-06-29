import * as React from 'react';
import { useState, useEffect } from 'react';
import MainLayout from '../../../../shared/components/Layout/MainLayout';
import { DemandeService } from '../../../../shared/services/index';
import { Hand, BookOpen, Calendar, Bot, CheckCircle } from 'lucide-react';
import { useSharePointContext } from '../../context/SharePointContext';

export default function AccueilNew(): JSX.Element {
  const sharePointContext = useSharePointContext();
  const userName = 'Doaa Galai';
  const [stats, setStats] = useState({
    demandesPending: 0,
    completion: 68,
    trainingHours: 12,
    certificates: 0
  });

  const [formationsRec, setFormationsRec] = useState<any[]>([]);

  useEffect(() => {
    if (!sharePointContext.initialized) return;

    const loadStats = async () => {
      try {
        const demandes = await DemandeService.getAll();
        const pending = demandes.filter((d: any) => d.Statut === 'Soumise' || d.Statut === 'Approuvee_Manager').length;
        setStats(prevStats => ({ ...prevStats, demandesPending: pending }));

        const fromCatalog = await import('../../../../shared/services/FormationService').then(m => m.FormationService.getAll(true));
        setFormationsRec(fromCatalog.slice(0, 2));
      } catch (err) {
        console.error('Erreur chargement stats:', err);
      }
    };
    void loadStats();
  }, [sharePointContext.initialized]);

  return (
    <MainLayout currentPage="Accueil">
      <div style={{ padding: '20px' }}>
        {/* Welcome Banner */}
        <div style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', borderRadius: '8px', padding: '30px', marginBottom: '30px', color: 'white' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap' }}>
            <div style={{ flex: 1, minWidth: '300px' }}>
              <h1 style={{ fontSize: '28px', margin: '0 0 10px 0', fontWeight: 600 }}>
                Bienvenue, <span style={{ color: '#ffd700' }}>{userName}</span> <Hand size={28} style={{display: 'inline-block', marginLeft: '8px'}} />
              </h1>
              <p style={{ fontSize: '16px', margin: 0, opacity: 0.95 }}>Votre parcours de formation progresse bien. Continuez pour atteindre vos objectifs SkillFlow 2026.</p>
            </div>
            <div style={{ display: 'flex', gap: '30px', flexWrap: 'wrap' }}>
              <div style={{ textAlign: 'center' }}>
                <span style={{ fontSize: '14px', opacity: 0.8, display: 'block', marginBottom: '5px' }}>En cours</span>
                <span style={{ fontSize: '32px', fontWeight: 'bold', display: 'block' }}>{stats.demandesPending}</span>
              </div>
              <div style={{ textAlign: 'center' }}>
                <span style={{ fontSize: '14px', opacity: 0.8, display: 'block', marginBottom: '5px' }}>Progression</span>
                <span style={{ fontSize: '32px', fontWeight: 'bold', display: 'block' }}>{stats.completion}%</span>
              </div>
              <div style={{ textAlign: 'center' }}>
                <span style={{ fontSize: '14px', opacity: 0.8, display: 'block', marginBottom: '5px' }}>Ce mois</span>
                <span style={{ fontSize: '32px', fontWeight: 'bold', display: 'block' }}>{stats.trainingHours}h</span>
              </div>
              <div style={{ textAlign: 'center' }}>
                <span style={{ fontSize: '14px', opacity: 0.8, display: 'block', marginBottom: '5px' }}>Certifications</span>
                <span style={{ fontSize: '32px', fontWeight: 'bold', display: 'block' }}>{stats.certificates}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Actions Rapides */}
        <section style={{ marginBottom: '30px' }}>
          <h2 style={{ margin: '0 0 20px 0' }}>Actions rapides</h2>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '15px' }}>
            <button style={{ padding: '20px', border: 'none', borderRadius: '8px', backgroundColor: '#f5f5f5', cursor: 'pointer', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '10px' }}>
              <BookOpen size={24} />
              <span>Voir catalogue</span>
            </button>
            <button style={{ padding: '20px', border: 'none', borderRadius: '8px', backgroundColor: '#f5f5f5', cursor: 'pointer', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '10px' }}>
              <Calendar size={24} />
              <span>Calendrier</span>
            </button>
            <button style={{ padding: '20px', border: 'none', borderRadius: '8px', backgroundColor: '#f5f5f5', cursor: 'pointer', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '10px' }}>
              <Bot size={24} />
              <span>Chatbot IA</span>
            </button>
          </div>
        </section>

        {/* Formations Recommandées */}
        <section style={{ marginBottom: '30px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <h2 style={{ margin: 0 }}>Formations recommandées</h2>
            <a href="#" style={{ textDecoration: 'none', color: '#667eea' }}>Voir tout dans catalogue →</a>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '15px' }}>
            {formationsRec.length > 0 ? formationsRec.map((f, i) => (
              <div key={f.Id || i} style={{ padding: '15px', border: '1px solid #ddd', borderRadius: '8px', textAlign: 'center' }}>
                <BookOpen size={24} style={{ marginBottom: '10px', color: '#667eea' }} />
                <span style={{ display: 'block', fontWeight: 'bold', marginBottom: '5px', color: '#1e293b' }}>{f.Title}</span>
                <span style={{ display: 'block', fontSize: '14px', color: '#666' }}>{f.Domaine || 'SkillFlow'}</span>
              </div>
            )) : (
              <div style={{ padding: '15px', border: '1px solid #ddd', borderRadius: '8px', textAlign: 'center', color: '#666' }}>
                Aucune recommandation disponible pour le moment.
              </div>
            )}
          </div>
        </section>

        {/* Notifications */}
        <section style={{ marginBottom: '30px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <h2 style={{ margin: 0 }}>Notifications</h2>
            <span style={{ background: '#667eea', color: 'white', borderRadius: '50%', width: '24px', height: '24px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '12px', fontWeight: 'bold' }}>1</span>
          </div>
          <div style={{ padding: '15px', border: '1px solid #ddd', borderRadius: '8px' }}>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'flex-start' }}>
              <CheckCircle size={20} style={{color: '#10B981', flexShrink: 0}} />
              <div>
                <p style={{ margin: '0 0 5px 0', fontWeight: 'bold' }}>Votre session "Python AvancéTest" est confirmée pour le 15/03/2026</p>
                <p style={{ margin: 0, fontSize: '14px', color: '#666' }}>Il y a 2 heures</p>
              </div>
            </div>
          </div>
        </section>
      </div>
    </MainLayout>
  );
}
