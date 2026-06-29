import * as React from 'react';
import { useState, useEffect } from 'react';

import { SessionService, type ISession } from '../../../../shared/services/SessionService';
import { PnPService } from '../../../../shared/services/PnPService';
import styles from './SessionsFormateursTab.module.scss';
import { Users, Calendar, MapPin, AlertCircle, Zap } from 'lucide-react';

interface ISessionsFormateursTabProps {
  webPartContext?: any;
}

export const SessionsFormateursTab: React.FC<ISessionsFormateursTabProps> = ({ webPartContext }) => {
  const [sessions, setSessions] = useState<ISession[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    initializeData();
  }, []);

  const initializeData = async () => {
    try {
      setLoading(true);
      setError(null);

      // 1. Récupérer l'utilisateur SharePoint
      const spUser = await PnPService.getCurrentUser();
      console.log('👤 [SessionsFormateursTab] Current SP User:', spUser);

      // 2. Récupérer le profil EMPLOYÉ correspondant dans SkillFlow
      const { EmployeService } = await import('../../../../shared/services/EmployeService');
      const employeProfile = await EmployeService.getEmployeByEmail(spUser.Email, spUser.Title);
      console.log('💎 [SessionsFormateursTab] SkillFlow Profile:', employeProfile);

      // 3. Récupérer les sessions dédiées au formateur (via ID et Email pour la résilience)
      console.log('📥 [SessionsFormateursTab] Fetching sessions for trainer...');
      const userEmail = spUser.Email;
      const sfId = employeProfile?.Id || 0;
      
      const userSessions = await SessionService.getSessionsByFormateur(sfId, userEmail, spUser.Title);

      console.log(`🎯 [SessionsFormateursTab] Found ${userSessions.length} sessions:`, userSessions);
      setSessions(userSessions);
    } catch (err) {
      console.error('❌ [SessionsFormateursTab] Error initializing data:', err);
      setError('Erreur lors du chargement des sessions.');
    } finally {
      setLoading(false);
    }
  };


  if (loading) {
    return <div className={styles.loading}>Chargement des sessions...</div>;
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h2>
          <Calendar size={28} />
          Mes Sessions de Formation
        </h2>
      </div>

      {error && (
        <div className={styles.errorMessage}>
          <AlertCircle size={20} />
          {error}
        </div>
      )}


      {/* Liste des Sessions */}
      <div className={styles.sessionsList}>
        {sessions.length === 0 ? (
          <div className={styles.emptyState}>
            <Calendar size={48} />
            <h3>Aucune session</h3>
            <p>Créez une nouvelle session pour commencer</p>
          </div>
        ) : (
          sessions.map(session => (
            <div key={session.Id} className={`${styles.sessionCard} ${(styles as any)[`status-${session.Statut.toLowerCase()}`]}`}>
              <div className={styles.cardHeader}>
                <h3>{session.FormationTitre}</h3>
                <span className={`${styles.statut} ${(styles as any)[`statut-${session.Statut.toLowerCase()}`]}`}>
                  {session.Statut}
                </span>
              </div>

              <div className={styles.cardDetails}>
                <div className={styles.detail}>
                  <Calendar size={16} />
                  <span>{session.DateDebut} - {session.DateFin}</span>
                </div>
                <div className={styles.detail}>
                  <span>⏰ {session.HeureDebut} - {session.HeureFin}</span>
                </div>
                <div className={styles.detail}>
                  <MapPin size={16} />
                  <span>{session.Salle}</span>
                </div>
                <div className={styles.detail}>
                  <Users size={16} />
                  <span>{session.PlacesOccupees}/{session.PlacesMax} participants</span>
                </div>
              </div>

              <div className={styles.cardActions}>
                <div className={styles.qrPlaceholder}>
                  <Zap size={18} />
                  <span>QR Code - Power Automate</span>
                </div>
                <button className={styles.moreButton}>
                  Plus d'actions
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default SessionsFormateursTab;
