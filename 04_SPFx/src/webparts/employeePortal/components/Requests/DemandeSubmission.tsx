import * as React from 'react';
import { useState } from 'react';
import { DemandeService } from '../../../../shared/services/DemandeService';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { IFormation } from '../../../../shared/services/FormationService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';

interface Props {
  formation?: IFormation | null;
  onSubmitted?: () => void;
}

export default function DemandeSubmission({ formation, onSubmitted }: Props): JSX.Element {
  const { userProfile } = React.useContext(SharePointContext);
  const [justification, setJustification] = useState('');
  const [dateSouhaitee, setDateSouhaitee] = useState<string>(new Date().toISOString().split('T')[0]);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    if (!formation) return alert('Aucune formation sélectionnée');
    if (!userProfile) return alert('Profil utilisateur non disponible');

    try {
      setLoading(true);

      const currentUser = await EmployeService.getEmployeByEmail(userProfile.Email).catch(() => null);

      await DemandeService.submitDemande({
        Title: `Demande - ${formation.Title}`,
        FormationId: formation.Id || 0,
        FormationTitre: formation.Title || '',
        DateSouhaitee: dateSouhaitee,
        DateSoumission: new Date().toISOString(),    // pour la règle 24h
        Justification: justification,
        EmployeId: currentUser?.Id || 0,
        // EmployeNom supprimé — n'existe pas dans DemandesFormation
        EmployeEmail: userProfile.Email || '',
        ManagerId: currentUser?.ManagerId || 0,
        ManagerNom: currentUser?.ManagerNom || '',
        ManagerEmail: currentUser?.ManagerEmail || '',
        Departement: currentUser?.Departement || 'Général',
        Priorite: 'Normale'
      });
      alert('Demande soumise avec succès !');
      onSubmitted && onSubmitted();
    } catch (err) {
      console.error('[DemandeSubmission] Erreur soumission:', err);
      alert('Erreur lors de la soumission. Vérifiez la console pour plus de détails.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h3>Soumettre une demande</h3>
      <div>
        <div>Titre: {formation?.Title}</div>
        <label>
          Date souhaitée
          <input type="date" value={dateSouhaitee} onChange={e => setDateSouhaitee(e.target.value)} />
        </label>
        <label>
          Justification
          <textarea value={justification} onChange={e => setJustification(e.target.value)} />
        </label>
        <button type="button" onClick={handleSubmit} disabled={loading}>Soumettre</button>
      </div>
    </div>
  );
}
