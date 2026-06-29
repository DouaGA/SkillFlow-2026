import * as React from 'react';
import { useEffect, useState, useContext } from 'react';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { EmployeService, type IEmploye } from '../../../../shared/services/EmployeService';

export default function ProfileManager(): JSX.Element {
  const { userProfile } = useContext(SharePointContext);
  const [profile, setProfile] = useState<IEmploye | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        setLoading(true);
        // Prefer context-provided profile
        if (userProfile) {
          setProfile(userProfile);
        } else {
          // fallback: no profile available
          setProfile(null);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    void load();
  }, []);

  const handleSave = async () => {
    try {
      if (!profile) return;
      if (profile.Id) await EmployeService.updateEmploye(profile.Id, profile);
      alert('Profil mis à jour');
    } catch (err) {
      console.error(err);
      alert('Erreur');
    }
  };

  if (loading) return <div>Chargement profil...</div>;

  return (
    <div>
      <h3>Gestion du profil</h3>
      {profile ? (
        <div>
          <label>
            Nom
            <input value={profile.Title || ''} onChange={e => setProfile({ ...profile, Title: e.target.value })} />
          </label>
          <label>
            Email
            <input value={profile.Email || ''} onChange={e => setProfile({ ...profile, Email: e.target.value })} />
          </label>
          <button onClick={handleSave}>Enregistrer</button>
        </div>
      ) : (
        <div>Aucun profil</div>
      )}
    </div>
  );
}
