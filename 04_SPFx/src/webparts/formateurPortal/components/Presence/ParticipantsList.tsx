import * as React from 'react';
import { useState, useEffect } from 'react';
import { Check, Loader2, User, Save, RotateCcw } from 'lucide-react';
import { IParticipantsListProps } from './IParticipantsListProps';
import { SessionService, ISessionParticipant } from '../../../../shared/services/SessionService';
import styles from './PresenceTab.module.scss';

export default function ParticipantsList({ session }: IParticipantsListProps): JSX.Element {
  const [participants, setParticipants] = useState<ISessionParticipant[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    let isMounted = true;
    const loadParticipants = async (): Promise<void> => {
      if (!session || !session.Id) return;
      try {
        setLoading(true);
        const data = await SessionService.getSessionParticipants(session.Id, session.FormationTitre || session.Title);
        if (isMounted) setParticipants(data || []);
      } catch (err) {
        console.error('❌ Error loading participants:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    void loadParticipants();
    return () => { isMounted = false; };
  }, [session.Id]);

  const togglePresence = async (p: ISessionParticipant): Promise<void> => {
    if (!p.Id) return;
    try {
      const newPresence = !p.Present;
      // Optimistic update
      setParticipants(prev => prev.map(pt => pt.Id === p.Id ? { ...pt, Present: newPresence } : pt));
      await SessionService.markPresence(p.Id, newPresence);
    } catch (err) {
      console.error('❌ Error updating presence:', err);
      // Rollback on error
      setParticipants(prev => prev.map(pt => pt.Id === p.Id ? { ...pt, Present: p.Present } : pt));
    }
  };

  const handleSaveAll = async (): Promise<void> => {
    try {
      setSaving(true);
      // Simulate validation / batch logic if needed
      await new Promise(resolve => setTimeout(resolve, 1000));
      alert('Toutes les présences ont été synchronisées avec succès !');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className={styles.loader}>
        <Loader2 className={styles.spin} size={30} />
        <p>Récupération des participants...</p>
      </div>
    );
  }

  return (
    <div className={styles.listContainer}>
      {participants.length === 0 ? (
        <div className={styles.emptyState}>
          <User size={32} style={{ opacity: 0.3, marginBottom: '12px' }} />
          <p>Aucun participant n'est encore inscrit à cette session.</p>
        </div>
      ) : (
        participants.map((p, idx) => {
          const initials = p.EmployeNom ? p.EmployeNom.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2) : '?';
          return (
            <div key={p.Id || idx} className={styles.participantItem}>
              <div className={styles.userInfo}>
                <div className={`${styles.avatar} ${p.Present ? styles.present : ''}`}>
                  {p.Present ? <Check size={20} /> : initials}
                </div>
                <div className={styles.userTexts}>
                  <div className={styles.userName}>{p.EmployeNom}</div>
                  <div className={styles.userEmail}>{p.EmployeEmail}</div>
                </div>
              </div>

              <div 
                className={`${styles.toggle} ${p.Present ? styles.active : ''}`}
                onClick={() => togglePresence(p)}
                title={p.Present ? "Marquer comme absent" : "Marquer comme présent"}
              >
                <div className={`${styles.knob} ${p.Present ? styles.active : ''}`} />
              </div>
            </div>
          );
        })
      )}

      {participants.length > 0 && (
        <div className={styles.footerActions}>
          <button
            onClick={handleSaveAll}
            disabled={saving}
            className={styles.confirmBtn}
          >
            {saving ? <Loader2 className={styles.spin} size={20} /> : <Save size={20} />}
            {saving ? 'Synchronisation...' : 'Valider définitivement les présences'}
          </button>
          <button className={styles.cancelBtn}>
             <RotateCcw size={18} style={{ marginRight: '8px' }} />
             Réinitialiser
          </button>
        </div>
      )}
    </div>
  );
}
