import * as React from 'react';
import { useState, useEffect } from 'react';
import { MSGraphService, IGraphUser } from '../../../../shared/services/MSGraphService';
import { ArrowLeft, UserPlus, Trash2 } from 'lucide-react';
import { NormalPeoplePicker, IPersonaProps } from '@fluentui/react';
import styles from './GroupDetails.module.scss';

interface IGroupDetailsProps {
  groupId: string; // GUID de groupe Azure AD
  groupTitle: string;
  onBack: () => void;
}

export const GroupDetails: React.FC<IGroupDetailsProps> = ({ groupId, groupTitle, onBack }) => {
  const [users, setUsers] = useState<IGraphUser[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  
  const [showAddModal, setShowAddModal] = useState<boolean>(false);
  const [selectedUsers, setSelectedUsers] = useState<IPersonaProps[]>([]);

  useEffect(() => {
    loadUsers();
  }, [groupId]);

  const loadUsers = async () => {
    setIsLoading(true);
    try {
      // ✅ APPEL MICROSOFT GRAPH API (Comme demandé par l'encadrant)
      const groupUsers = await MSGraphService.getGroupMembers(groupId);
      setUsers(groupUsers);
    } catch (error) {
      console.error("Error loading users via Graph", error);
    } finally {
      setIsLoading(false);
    }
  };

  const onResolveSuggestions = async (filterText: string, currentPersonas?: IPersonaProps[]): Promise<IPersonaProps[]> => {
    if (!filterText) return [];
    try {
      const graphUsers = await MSGraphService.searchUsers(filterText);
      const suggestions = graphUsers.map(user => ({
        text: user.displayName,
        secondaryText: user.userPrincipalName,
        id: user.userPrincipalName, // Utilise l'UPN pour l'ajout
        userPrincipalName: user.userPrincipalName
      }));
      return suggestions.filter(suggestion => 
        !currentPersonas?.some(persona => persona.id === suggestion.id)
      );
    } catch (error) {
      console.error("Error fetching suggestions via Graph:", error);
      return [];
    }
  };

  const onEmptyResolveSuggestions = async (currentPersonas?: IPersonaProps[]): Promise<IPersonaProps[]> => {
    return onResolveSuggestions('', currentPersonas);
  };

  const handleAddUser = async () => {
    if (selectedUsers.length === 0) return;
    try {
      // ✅ AJOUT VIA MICROSOFT GRAPH (Nécessite Group.ReadWrite.All)
      const userToAdd = selectedUsers[0].id as string; 
      await MSGraphService.addUserToGroup(userToAdd, groupId);
      
      setShowAddModal(false);
      setSelectedUsers([]);
      loadUsers(); // Refresh
    } catch (error: any) {
      console.error("Error adding user via Graph", error);
      const msg = error.message || "";
      if (msg.includes("403") || msg.includes("Access Denied")) {
        alert("🔒 Erreur de Permission Graph : Vous devez approuver 'Group.ReadWrite.All' dans le Centre d'administration SharePoint > Accès aux API.");
      } else {
        alert(`❌ Erreur Graph API: ${msg}\n\nVérifiez que le groupe existe dans Azure AD et que l'ID est un GUID.`);
      }
    }
  };

  const handleRemoveUser = async (userId: string, userName: string) => {
    if (window.confirm(`Retirer ${userName} du groupe Azure AD via Microsoft Graph ?`)) {
      try {
        await MSGraphService.removeUserFromGroup(userId, groupId);
        loadUsers();
      } catch (error) {
        console.error("Error removing user via Graph", error);
        alert("Erreur lors de la suppression. Vérifiez les permissions Graph.");
      }
    }
  };

  return (
    <div className={styles.groupDetailsContainer}>
      <div className={styles.breadcrumb}>
        <button className={styles.retourBtn} onClick={onBack}>
          <ArrowLeft size={16} /> Retour aux groupes
        </button>
        <div className={styles.path}>
          Groupes / <span>{groupTitle}</span>
        </div>
      </div>

      <div className={styles.headerActions}>
        <h2>{groupTitle} - Membres</h2>
        <button className={styles.addBtn} onClick={() => setShowAddModal(true)}>
          <UserPlus size={18} /> Ajouter un membre
        </button>
      </div>

      <div className={styles.tableContainer}>
        <table>
          <thead>
            <tr>
              <th>Nom de l'utilisateur</th>
              <th>Adresse e-mail</th>
              <th className={styles.actions}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {isLoading ? (
              <tr>
                <td colSpan={3} style={{ textAlign: 'center', padding: '30px' }}>Chargement...</td>
              </tr>
            ) : users.length === 0 ? (
              <tr>
                <td colSpan={3} style={{ textAlign: 'center', padding: '30px', color: '#64748b' }}>
                  Aucun membre dans ce groupe.
                </td>
              </tr>
            ) : (
              users.map(user => (
                <tr key={user.id}>
                  <td><strong>{user.displayName}</strong></td>
                  <td>{user.mail || 'Non défini'}</td>
                  <td className={styles.actions}>
                    <button 
                      className={styles.removeBtn} 
                      title="Retirer via Microsoft Graph"
                      onClick={() => handleRemoveUser(user.id, user.displayName)}
                    >
                      <Trash2 size={18} />
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {showAddModal && (
        <div className={styles.inputOverlay}>
          <div className={styles.inputModal}>
            <h3>Ajouter un membre</h3>
            <div style={{ marginBottom: '20px' }}>
              <NormalPeoplePicker
                onResolveSuggestions={onResolveSuggestions}
                onEmptyInputFocus={onEmptyResolveSuggestions}
                getTextFromItem={(persona: IPersonaProps) => persona.text as string}
                pickerSuggestionsProps={{
                  suggestionsHeaderText: 'Utilisateurs suggérés',
                  noResultsFoundText: 'Aucun utilisateur trouvé',
                  loadingText: 'Recherche...',
                }}
                selectedItems={selectedUsers}
                onChange={(items) => setSelectedUsers(items || [])}
                itemLimit={1}
                inputProps={{
                  placeholder: "Rechercher par nom ou email",
                  style: { padding: '8px', minHeight: '40px', borderRadius: '8px', border: '1px solid #E0E5F2' }
                }}
              />
            </div>
            <div className={styles.modalActions}>
              <button 
                className={styles.cancelBtn} 
                onClick={() => {
                  setShowAddModal(false);
                  setSelectedUsers([]);
                }}
              >
                Annuler
              </button>
              <button 
                className={styles.submitBtn}
                onClick={handleAddUser}
                disabled={selectedUsers.length === 0}
              >
                Ajouter
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
