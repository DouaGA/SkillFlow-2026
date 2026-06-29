import * as React from 'react';
import { useState, useEffect } from 'react';
import { SessionService, type ISession } from '../../../../shared/services/SessionService';
import { FormationService, type IFormation } from '../../../../shared/services/FormationService';
import { FormateursService, type IFormateur } from '../../../../shared/services/FormateursService';
import styles from './SessionsTab.module.scss';
import { 
  Calendar, 
  Plus, 
  Users, 
  MapPin, 
  Clock, 
  Search, 
  TrendingUp, 
  Filter,
  MoreVertical,
  User,
  Loader2,
  X,
  Target,
  ArrowLeft
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';

interface ISessionsTabProps {
  context: any;
}

export default function SessionsTab({ context }: ISessionsTabProps): JSX.Element {
  const [sessions, setSessions] = useState<ISession[]>([]);
  const [suggestions, setSuggestions] = useState<any[]>([]);
  const [formations, setFormations] = useState<IFormation[]>([]);
  const [formateurs, setFormateurs] = useState<IFormateur[]>([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const { popView } = usePortalFlow();
  
  // Form State
  const [newSession, setNewSession] = useState<Partial<ISession>>({
    Title: '',
    FormationId: 0,
    FormateurId: 0,
    DateDebut: '',
    DateFin: '',
    HeureDebut: '09:00',
    HeureFin: '17:00',
    Salle: '',
    PlacesMax: 10,
    Statut: 'Programmée'
  });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const [allSessions, allSuggestions, allFormations, allFormateurs] = await Promise.all([
        SessionService.getAllSessions(false),
        SessionService.getSuggestedSessions(),
        FormationService.getAll(true),
        FormateursService.getAll()
      ]);
      setSessions(allSessions);
      setSuggestions(allSuggestions);
      setFormations(allFormations);
      setFormateurs(allFormateurs);
    } catch (err) {
      console.error('Error loading session data:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateSession = async () => {
    if (!newSession.FormationId || !newSession.DateDebut || !newSession.DateFin) {
      alert('Veuillez remplir les informations obligatoires (Formation, Date Début, Date Fin).');
      return;
    }

    try {
      const formation = formations.find(f => f.Id === Number(newSession.FormationId));
      const formateur = formateurs.find(f => f.Id === Number(newSession.FormateurId));
      
      const sessionToCreate: ISession = {
        ...newSession as ISession,
        FormationTitre: formation?.Title || '',
        FormateurNom: formateur?.Title || 'Non assigné'
      };

      await SessionService.createSession(sessionToCreate);
      setShowModal(false);
      loadData();
    } catch (err) {
      console.error('Error creating session:', err);
      alert('Erreur lors de la création de la session.');
    }
  };

  const getStatusClass = (status: string) => {
    switch (status) {
      case 'Programmée': return styles.scheduled;
      case 'Confirmée': return styles.confirmed;
      case 'Annulée': return styles.cancelled;
      case 'Terminée': return styles.completed;
      default: return '';
    }
  };

  const filteredSessions = sessions.filter(s => 
    s.FormationTitre.toLowerCase().includes(searchTerm.toLowerCase()) ||
    s.FormateurNom.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', padding: '100px' }}>
        <Loader2 className="spin" size={48} color="#4318FF" />
      </div>
    );
  }

  return (
    <div className={styles.container}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '24px' }}>
         <button 
           onClick={popView}
           style={{ 
             display: 'flex', alignItems: 'center', gap: '8px', padding: '8px 16px', 
             background: 'white', border: '1px solid #E0E5F2', borderRadius: '8px', 
             color: '#1B2559', fontWeight: 600, cursor: 'pointer', boxShadow: '0 2px 4px rgba(0,0,0,0.02)' 
           }}
         >
           <ArrowLeft size={16} /> Retour
         </button>
      </div>

      <div className={styles.header}>
        <div className={styles.titleGroup}>
          <h2>Gestion des Sessions</h2>
          <p>Planifiez et suivez le remplissage des formations</p>
        </div>
        <button className={styles.btnNew} onClick={() => setShowModal(true)}>
          <Plus size={18} /> Nouvelle Session
        </button>
      </div>

      {/* Projection Banner */}
      <div className={styles.projectionBanner}>
        <div className={styles.projectionIcon}>
          <Target size={28} />
        </div>
        <div className={styles.projectionContent}>
          <h3>Projection Stratégique</h3>
          <p>Ces modules ont atteint une masse critique de demandes et méritent l'ouverture d'une session.</p>
          <div className={styles.suggestionsList}>
            {suggestions.map((sug, idx) => (
              <div key={idx} className={styles.suggestionChip} onClick={() => {
                setNewSession({...newSession, FormationId: sug.formationId});
                setShowModal(true);
              }}>
                <span className={styles.countBadge}>{sug.count}</span>
                <span className={styles.formationName}>{sug.Title}</span>
                <TrendingUp size={14} color="#05CD99" />
              </div>
            ))}
          </div>
        </div>
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 800, color: '#1B2559' }}>Sessions Actives</h3>
        <div style={{ display: 'flex', gap: '12px' }}>
             <div style={{ background: '#F4F7FE', borderRadius: '10px', padding: '8px 16px', display: 'flex', gap: '8px', alignItems: 'center' }}>
                <Search size={16} color="#A3AED0" />
                <input 
                    type="text" 
                    placeholder="Filtrer..." 
                    style={{ border: 'none', background: 'transparent', outline: 'none', fontSize: '14px' }}
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                />
             </div>
             <button style={{ background: '#F4F7FE', border: 'none', padding: '8px', borderRadius: '10px', cursor: 'pointer' }}>
                <Filter size={20} color="#4318FF" />
             </button>
        </div>
      </div>

      <div className={styles.sessionsGrid}>
        {filteredSessions.map(session => (
          <div key={session.Id} className={styles.sessionCard}>
            <div className={styles.cardHeader}>
              <div className={styles.formationInfo}>
                <h4>{session.FormationTitre}</h4>
                <span className={styles.trainer}><User size={12} /> {session.FormateurNom}</span>
              </div>
              <span className={`${styles.statusBadge} ${getStatusClass(session.Statut)}`}>
                {session.Statut}
              </span>
            </div>

            <div className={styles.cardBody}>
              <div className={styles.infoItem}>
                <span className={styles.label}><Calendar size={12} /> Date</span>
                <span className={styles.value}>{new Date(session.DateDebut).toLocaleDateString()}</span>
              </div>
              <div className={styles.infoItem}>
                <span className={styles.label}><MapPin size={12} /> Lieu</span>
                <span className={styles.value}>{session.Salle || 'N/A'}</span>
              </div>
              <div className={styles.infoItem}>
                <span className={styles.label}><Clock size={12} /> Horaires</span>
                <span className={styles.value}>{session.HeureDebut} - {session.HeureFin}</span>
              </div>
              <div className={styles.infoItem}>
                <span className={styles.label}><Users size={12} /> Places</span>
                <span className={styles.value}>{session.PlacesMax}</span>
              </div>
            </div>

            <div className={styles.fillingGauge}>
              <div className={styles.gaugeHeader}>
                <span>Taux de remplissage</span>
                <span>{Math.round(((session.PlacesOccupees || 0) / session.PlacesMax) * 100)}%</span>
              </div>
              <div className={styles.track}>
                <div 
                  className={styles.bar} 
                  style={{ width: `${Math.min(100, ((session.PlacesOccupees || 0) / session.PlacesMax) * 100)}%` }} 
                />
              </div>
            </div>

            <div className={styles.cardFooter}>
              <button className={styles.btnAction}><Plus size={14} /> Inscrire</button>
              <button className={styles.btnAction}><MoreVertical size={14} /></button>
            </div>
          </div>
        ))}
      </div>

      {showModal && (
        <div className={styles.modalOverlay}>
          <div className={styles.modal}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
              <h2 style={{ margin: 0, fontSize: '20px', fontWeight: 800, color: '#1B2559' }}>Nouvelle Session</h2>
              <button style={{ background: 'transparent', border: 'none', cursor: 'pointer' }} onClick={() => setShowModal(false)}>
                <X size={24} color="#A3AED0" />
              </button>
            </div>

            <div className={styles.inputGroup}>
              <label>Formation</label>
              <select 
                value={newSession.FormationId} 
                onChange={(e) => setNewSession({...newSession, FormationId: Number(e.target.value)})}
              >
                <option value="0">Sélectionner une formation...</option>
                {formations.map(f => (
                  <option key={f.Id} value={f.Id}>{f.Title}</option>
                ))}
              </select>
            </div>

            <div className={styles.inputGroup}>
              <label>Formateur</label>
              <select 
                value={newSession.FormateurId} 
                onChange={(e) => setNewSession({...newSession, FormateurId: Number(e.target.value)})}
              >
                <option value="0">Assigner plus tard...</option>
                {formateurs.map(f => (
                  <option key={f.Id} value={f.Id}>{f.Title}</option>
                ))}
              </select>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
              <div className={styles.inputGroup}>
                <label>Date Début</label>
                <input 
                  type="date" 
                  value={newSession.DateDebut} 
                  onChange={(e) => setNewSession({...newSession, DateDebut: e.target.value})}
                />
              </div>
              <div className={styles.inputGroup}>
                <label>Date Fin</label>
                <input 
                  type="date" 
                  value={newSession.DateFin} 
                  onChange={(e) => setNewSession({...newSession, DateFin: e.target.value})}
                />
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '16px' }}>
              <div className={styles.inputGroup}>
                <label>Heure Début</label>
                <input 
                  type="time" 
                  value={newSession.HeureDebut} 
                  onChange={(e) => setNewSession({...newSession, HeureDebut: e.target.value})}
                />
              </div>
              <div className={styles.inputGroup}>
                <label>Heure Fin</label>
                <input 
                  type="time" 
                  value={newSession.HeureFin} 
                  onChange={(e) => setNewSession({...newSession, HeureFin: e.target.value})}
                />
              </div>
              <div className={styles.inputGroup}>
                <label>Max Places</label>
                <input 
                  type="number" 
                  value={newSession.PlacesMax} 
                  onChange={(e) => setNewSession({...newSession, PlacesMax: Number(e.target.value)})}
                />
              </div>
            </div>

            <div className={styles.inputGroup}>
              <label>Lieu / Salle</label>
              <input 
                type="text" 
                placeholder="Ex: Salle de conférence A"
                value={newSession.Salle} 
                onChange={(e) => setNewSession({...newSession, Salle: e.target.value})}
              />
            </div>

            <div style={{ marginTop: '32px', display: 'flex', gap: '12px' }}>
              <button 
                style={{ flex: 1, padding: '12px', borderRadius: '12px', border: '1px solid #E9EDF7', background: 'white', fontWeight: 700, cursor: 'pointer' }}
                onClick={() => setShowModal(false)}
              >
                Annuler
              </button>
              <button 
                style={{ flex: 1, padding: '12px', borderRadius: '12px', border: 'none', background: '#4318FF', color: 'white', fontWeight: 700, cursor: 'pointer' }}
                onClick={handleCreateSession}
              >
                Créer la session
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
