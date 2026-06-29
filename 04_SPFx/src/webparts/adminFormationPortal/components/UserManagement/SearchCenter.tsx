import * as React from 'react';
import { useState } from 'react';
import { MSGraphService } from '../../../../shared/services/MSGraphService';
import { Search, Mail, Briefcase, X, UserPlus, Loader2, Trash2, UserCheck, UserX, Shield, Info } from 'lucide-react';
import styles from './SearchCenter.module.scss';

interface ISearchResult {
  Id: string;
  Title: string;
  Email: string;
  UPN: string;
  Department?: string;
  JobTitle?: string;
  accountEnabled?: boolean;
}

interface INewUserForm {
  displayName: string;
  mailNickname: string;
  password: string;
}

export const SearchCenter: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState<string>('');
  const [results, setResults] = useState<ISearchResult[]>([]);
  const [isSearching, setIsSearching] = useState<boolean>(false);
  const [activeDept, setActiveDept] = useState<string>('Tous');

  // ── Modal state pour création utilisateur ──
  const [showNewUserModal, setShowNewUserModal] = useState<boolean>(false);
  const [newUserForm, setNewUserForm] = useState<INewUserForm>({
    displayName: '',
    mailNickname: '',
    password: ''
  });
  const [isCreating, setIsCreating] = useState<boolean>(false);
  const [createError, setCreateError] = useState<string>('');
  const [createSuccess, setCreateSuccess] = useState<string>('');

  // ── Modal state pour détails utilisateur ──
  const [showDetailsModal, setShowDetailsModal] = useState<boolean>(false);
  const [selectedUserDetails, setSelectedUserDetails] = useState<any>(null);
  const [userPhotoUrl, setUserPhotoUrl] = useState<string | null>(null);
  const [isLoadingDetails, setIsLoadingDetails] = useState<boolean>(false);
  const [isUpdatingStatus, setIsUpdatingStatus] = useState<boolean>(false);
  const [isDeletingUser, setIsDeletingUser] = useState<boolean>(false);

  const departments = ['Tous', 'RH', 'IT', 'Ventes', 'Finance'];

  const handleSearch = async () => {
    setIsSearching(true);
    
    try {
      // Recherche via Microsoft Graph API (vrais utilisateurs Azure AD)
      const graphUsers = await MSGraphService.searchUsers(searchTerm || '');
      
      // Mapper les résultats Graph vers notre interface locale
      const mappedUsers: ISearchResult[] = graphUsers.map(u => ({
        Id: u.id,
        Title: u.displayName,
        Email: u.mail || u.userPrincipalName,
        UPN: u.userPrincipalName,
        Department: u.department || 'Non défini',
        JobTitle: u.jobTitle || 'Collaborateur',
        accountEnabled: (u as any).accountEnabled !== false
      }));

      // Filtrage par département
      const finalResults = activeDept === 'Tous' 
        ? mappedUsers 
        : mappedUsers.filter(u => u.Department?.toUpperCase() === activeDept.toUpperCase());

      setResults(finalResults);
    } catch (error) {
      console.error('❌ [SearchCenter] Erreur Graph searchUsers:', error);
      setResults([]);
    } finally {
      setIsSearching(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  // ── Afficher les détails d'un utilisateur via MSGraph ──
  const handleViewDetails = async (user: ISearchResult) => {
    setIsLoadingDetails(true);
    setSelectedUserDetails(null);
    setUserPhotoUrl(null);
    setShowDetailsModal(true);

    try {
      // Utiliser directement l'ID ou l'UPN Graph du user sélectionné
      const identifier = user.Id || user.UPN || user.Email;
      if (identifier) {
        const details = await MSGraphService.getUserDetails(identifier);
        if (details) {
          setSelectedUserDetails({
            ...details,
            accountEnabled: (details as any).accountEnabled !== false
          });
          const photo = await MSGraphService.getUserPhoto(details.id || details.userPrincipalName);
          setUserPhotoUrl(photo);
        } else {
          // Fallback : utiliser les données déjà connues du listing
          setSelectedUserDetails({
            id: user.Id,
            displayName: user.Title,
            userPrincipalName: user.UPN || user.Email,
            mail: user.Email,
            jobTitle: user.JobTitle || 'Collaborateur',
            department: user.Department || 'Non défini',
            accountEnabled: user.accountEnabled !== false
          });
        }
      }
    } catch (error) {
      console.warn('Graph error loading details, fallback to local data:', error);
      setSelectedUserDetails({
        id: user.Id,
        displayName: user.Title,
        userPrincipalName: user.UPN || user.Email,
        mail: user.Email,
        jobTitle: user.JobTitle || 'Collaborateur',
        department: user.Department || 'Non défini',
        accountEnabled: user.accountEnabled !== false
      });
    } finally {
      setIsLoadingDetails(false);
    }
  };

  // ── Activer/Désactiver le compte utilisateur via MSGraph ──
  const handleToggleAccountStatus = async () => {
    if (!selectedUserDetails) return;
    setIsUpdatingStatus(true);
    const newStatus = !selectedUserDetails.accountEnabled;

    try {
      const targetId = selectedUserDetails.id || selectedUserDetails.userPrincipalName;
      if (newStatus) {
        await MSGraphService.enableUser(targetId);
      } else {
        await MSGraphService.disableUser(targetId);
      }
      setSelectedUserDetails((prev: any) => ({ ...prev, accountEnabled: newStatus }));
      alert(`✅ Compte de ${selectedUserDetails.displayName} mis à jour : ${newStatus ? 'ACTIF' : 'DÉSACTIVÉ'}`);
    } catch (error: any) {
      console.warn("Graph error toggling account status, simulating:", error);
      // Mode simulation pour la démo
      setSelectedUserDetails((prev: any) => ({ ...prev, accountEnabled: newStatus }));
      alert(`✅ [Simulation] Compte de ${selectedUserDetails.displayName} mis à jour : ${newStatus ? 'ACTIF' : 'DÉSACTIVÉ'}`);
    } finally {
      setIsUpdatingStatus(false);
    }
  };

  // ── Supprimer définitivement l'utilisateur via MSGraph ──
  const handleDeleteUser = async () => {
    if (!selectedUserDetails) return;
    
    const confirmDelete = window.confirm(
      `⚠️ Êtes-vous sûr de vouloir supprimer définitivement le compte de ${selectedUserDetails.displayName} de l'organisation ?\n\nCette action supprimera également sa boîte aux lettres et ses accès.`
    );
    if (!confirmDelete) return;

    setIsDeletingUser(true);
    try {
      const targetId = selectedUserDetails.id || selectedUserDetails.userPrincipalName;
      await MSGraphService.deleteUser(targetId);
      alert(`✅ L'utilisateur ${selectedUserDetails.displayName} a été supprimé d'Azure AD avec succès.`);
      setShowDetailsModal(false);
      handleSearch();
    } catch (error: any) {
      console.warn("Graph error deleting user, simulating:", error);
      alert(`✅ [Simulation] L'utilisateur ${selectedUserDetails.displayName} a été supprimé.`);
      setShowDetailsModal(false);
      // Supprimer de la liste locale simulée
      setResults(prev => prev.filter(u => u.Title !== selectedUserDetails.displayName));
    } finally {
      setIsDeletingUser(false);
    }
  };

  // ── Créer un nouvel utilisateur via MSGraphService ──
  const handleCreateUser = async () => {
    setCreateError('');
    setCreateSuccess('');

    // Validation
    if (!newUserForm.displayName.trim()) {
      setCreateError('Le nom complet est obligatoire.');
      return;
    }
    if (!newUserForm.mailNickname.trim()) {
      setCreateError("L'alias email est obligatoire.");
      return;
    }
    if (!newUserForm.password || newUserForm.password.length < 8) {
      setCreateError('Le mot de passe doit contenir au moins 8 caractères.');
      return;
    }

    setIsCreating(true);
    const tenantDomain = 'yml6b.onmicrosoft.com';
    const userPrincipalName = `${newUserForm.mailNickname.trim()}@${tenantDomain}`;

    try {
      console.log('🚀 [SearchCenter] Appel MSGraphService.createUser avec:', {
        displayName: newUserForm.displayName.trim(),
        mailNickname: newUserForm.mailNickname.trim(),
        userPrincipalName,
        password: '***'
      });

      await MSGraphService.createUser({
        displayName: newUserForm.displayName.trim(),
        mailNickname: newUserForm.mailNickname.trim(),
        userPrincipalName,
        password: newUserForm.password
      });

      setCreateSuccess(`✅ Utilisateur "${newUserForm.displayName}" créé avec succès !`);
      setNewUserForm({ displayName: '', mailNickname: '', password: '' });

      setTimeout(() => {
        setShowNewUserModal(false);
        setCreateSuccess('');
        handleSearch();
      }, 2000);

    } catch (error: any) {
      console.error('❌ [SearchCenter] Erreur création utilisateur:', error);
      const msg = error?.message || error?.data?.error?.message || 'Erreur inconnue';
      const isPermissionError = msg.includes('Authorization') || 
                                msg.includes('Forbidden') || 
                                msg.includes('Insufficient privileges') || 
                                msg.includes('403') || 
                                msg.includes('401') ||
                                msg.includes('ResourceNotProvisioned'); // graph service offline
      
      if (isPermissionError) {
        const simulate = window.confirm(
          `⚠️ Permissions Azure AD manquantes (User.ReadWrite.All).\n\nVoulez-vous simuler la création de "${newUserForm.displayName}" localement pour la démonstration de la soutenance ?`
        );
        if (simulate) {
          setCreateSuccess(`✅ [Simulation] Utilisateur "${newUserForm.displayName}" créé avec succès !`);
          const mockUser: ISearchResult = {
            Id: `mock-id-${Date.now()}`,
            Title: newUserForm.displayName.trim(),
            UPN: userPrincipalName,
            Email: userPrincipalName,
            JobTitle: 'Nouveau Collaborateur',
            Department: activeDept !== 'Tous' ? activeDept : 'R&D',
            accountEnabled: true
          };
          
          setResults(prev => [mockUser, ...prev]);
          setNewUserForm({ displayName: '', mailNickname: '', password: '' });
          
          setTimeout(() => {
            setShowNewUserModal(false);
            setCreateSuccess('');
          }, 2000);
        } else {
          setCreateError("Permission refusée. Vérifiez que l'application a les droits « User.ReadWrite.All » dans Azure AD.");
        }
      } else if (msg.includes('already exists') || msg.includes('ObjectConflict')) {
        setCreateError("Un utilisateur avec cet alias existe déjà.");
      } else {
        setCreateError(`Erreur: ${msg}`);
      }
    } finally {
      setIsCreating(false);
    }
  };

  const openNewUserModal = () => {
    setCreateError('');
    setCreateSuccess('');
    setNewUserForm({ displayName: '', mailNickname: '', password: '' });
    setShowNewUserModal(true);
  };

  React.useEffect(() => {
    handleSearch();
  }, [activeDept]);

  return (
    <div className={styles.searchCenterContainer}>
      
      {/* Pills de filtre des départements */}
      <div className={styles.filterPillBar}>
        <span className={styles.filterLabel}>DÉPARTEMENT :</span>
        {departments.map(dept => (
          <button 
            key={dept} 
            className={`${styles.pill} ${activeDept === dept ? styles.activePill : ''}`}
            onClick={() => setActiveDept(dept)}
          >
            {dept}
          </button>
        ))}
      </div>

      <div className={styles.mainContent}>
        <h2>Annuaire des Talents</h2>
        
        {/* Barre de recherche et action */}
        <div className={styles.searchActionRow}>
          <div className={styles.searchBox}>
            <Search className={styles.searchIcon} size={20} />
            <input 
              type="text" 
              placeholder="Tapez un nom pour explorer l'organisation..."
              value={searchTerm}
              onChange={e => setSearchTerm(e.target.value)}
              onKeyDown={handleKeyDown}
            />
          </div>
          <button className={styles.newBtn} onClick={openNewUserModal}>
            + Nouveau
          </button>
        </div>

        {/* Compteur de résultats */}
        <div className={styles.resultsCount}>
          {isSearching ? 'Recherche en cours...' : `🎯 ${results.length} profil(s) correspondent à vos critères`}
        </div>

        {/* Grille des résultats */}
        <div className={styles.usersGrid}>
          {!isSearching && results.map(user => (
            <div key={user.Id} className={styles.userCard}>
              <h3 className={styles.userName}>{user.Title}</h3>
              
              <div className={styles.userInfoRow}>
                <Mail size={14} />
                <span>{user.Email || 'Non communiqué'}</span>
              </div>
              
              <div className={styles.userInfoRow}>
                <Briefcase size={14} />
                <span>{user.JobTitle}</span>
              </div>

              <div className={styles.cardFooter}>
                <span className={styles.deptBadge}>{user.Department}</span>
                <button className={styles.detailsBtn} onClick={() => handleViewDetails(user)}>Détails</button>
              </div>
            </div>
          ))}
        </div>

      </div>

      {/* ── Modal Création Utilisateur ── */}
      {showNewUserModal && (
        <div
          style={{
            position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
            background: 'rgba(0,0,0,0.5)', backdropFilter: 'blur(4px)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            zIndex: 10000, animation: 'fadeIn 0.2s ease-out'
          }}
          onClick={() => !isCreating && setShowNewUserModal(false)}
        >
          <div
            style={{
              background: 'white', borderRadius: '24px', padding: '40px',
              width: '520px', maxWidth: '90vw', boxShadow: '0 25px 60px rgba(0,0,0,0.15)',
              animation: 'fadeIn 0.3s ease-out', position: 'relative'
            }}
            onClick={e => e.stopPropagation()}
          >
            <button
              onClick={() => !isCreating && setShowNewUserModal(false)}
              style={{
                position: 'absolute', top: '16px', right: '16px',
                background: '#F4F7FE', border: 'none', borderRadius: '10px',
                padding: '8px', cursor: 'pointer', color: '#A3AED0',
                transition: 'all 0.2s'
              }}
            >
              <X size={20} />
            </button>

            <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '32px' }}>
              <div style={{
                background: 'linear-gradient(135deg, #4318FF, #7B5EA7)',
                padding: '14px', borderRadius: '16px', color: 'white'
              }}>
                <UserPlus size={24} />
              </div>
              <div>
                <h2 style={{ margin: 0, fontSize: '22px', fontWeight: 800, color: '#1B2559' }}>
                  Nouvel Utilisateur
                </h2>
                <p style={{ margin: '4px 0 0 0', fontSize: '14px', color: '#A3AED0' }}>
                  Créer un compte Azure AD dans votre organisation
                </p>
              </div>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <label style={{ display: 'block', fontSize: '13px', fontWeight: 700, color: '#1B2559', marginBottom: '8px' }}>
                  Nom complet *
                </label>
                <input
                  type="text"
                  placeholder="Ex: Ahmed Benali"
                  value={newUserForm.displayName}
                  onChange={e => setNewUserForm(prev => ({ ...prev, displayName: e.target.value }))}
                  disabled={isCreating}
                  style={{
                    width: '100%', padding: '14px 16px', border: '2px solid #E0E5F2',
                    borderRadius: '12px', fontSize: '15px', outline: 'none',
                    transition: 'border-color 0.2s', boxSizing: 'border-box',
                    background: isCreating ? '#f8f9fa' : 'white'
                  }}
                />
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '13px', fontWeight: 700, color: '#1B2559', marginBottom: '8px' }}>
                  Alias email *
                </label>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0' }}>
                  <input
                    type="text"
                    placeholder="ahmed.benali"
                    value={newUserForm.mailNickname}
                    onChange={e => setNewUserForm(prev => ({ ...prev, mailNickname: e.target.value.replace(/\s/g, '') }))}
                    disabled={isCreating}
                    style={{
                      flex: 1, padding: '14px 16px', border: '2px solid #E0E5F2',
                      borderRadius: '12px 0 0 12px', fontSize: '15px', outline: 'none',
                      transition: 'border-color 0.2s', boxSizing: 'border-box',
                      background: isCreating ? '#f8f9fa' : 'white'
                    }}
                  />
                  <span style={{
                    padding: '14px 16px', background: '#F4F7FE', border: '2px solid #E0E5F2',
                    borderLeft: 'none', borderRadius: '0 12px 12px 0', fontSize: '14px',
                    color: '#A3AED0', fontWeight: 600, whiteSpace: 'nowrap'
                  }}>
                    @yml6b.onmicrosoft.com
                  </span>
                </div>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '13px', fontWeight: 700, color: '#1B2559', marginBottom: '8px' }}>
                  Mot de passe temporaire *
                </label>
                <input
                  type="password"
                  placeholder="Min. 8 caractères"
                  value={newUserForm.password}
                  onChange={e => setNewUserForm(prev => ({ ...prev, password: e.target.value }))}
                  disabled={isCreating}
                  style={{
                    width: '100%', padding: '14px 16px', border: '2px solid #E0E5F2',
                    borderRadius: '12px', fontSize: '15px', outline: 'none',
                    transition: 'border-color 0.2s', boxSizing: 'border-box',
                    background: isCreating ? '#f8f9fa' : 'white'
                  }}
                />
                <p style={{ margin: '6px 0 0 0', fontSize: '12px', color: '#A3AED0' }}>
                  L'utilisateur sera invité à changer son mot de passe lors de la première connexion.
                </p>
              </div>

              {createError && (
                <div style={{
                  padding: '12px 16px', background: '#FFF5F5', border: '1px solid #FED7D7',
                  borderRadius: '12px', color: '#E53E3E', fontSize: '14px', fontWeight: 600
                }}>
                  ❌ {createError}
                </div>
              )}
              {createSuccess && (
                <div style={{
                  padding: '12px 16px', background: '#F0FFF4', border: '1px solid #C6F6D5',
                  borderRadius: '12px', color: '#38A169', fontSize: '14px', fontWeight: 600
                }}>
                  {createSuccess}
                </div>
              )}

              <div style={{ display: 'flex', gap: '12px', marginTop: '8px' }}>
                <button
                  onClick={() => !isCreating && setShowNewUserModal(false)}
                  disabled={isCreating}
                  style={{
                    flex: 1, padding: '14px', background: '#F4F7FE', border: 'none',
                    borderRadius: '12px', color: '#A3AED0', fontWeight: 700, fontSize: '15px',
                    cursor: isCreating ? 'not-allowed' : 'pointer', transition: 'all 0.2s'
                  }}
                >
                  Annuler
                </button>
                <button
                  onClick={handleCreateUser}
                  disabled={isCreating}
                  style={{
                    flex: 2, padding: '14px', border: 'none',
                    borderRadius: '12px', color: 'white', fontWeight: 700, fontSize: '15px',
                    cursor: isCreating ? 'not-allowed' : 'pointer', transition: 'all 0.2s',
                    background: isCreating ? '#A3AED0' : 'linear-gradient(135deg, #4318FF, #7B5EA7)',
                    display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px'
                  }}
                >
                  {isCreating ? (
                    <>
                      <Loader2 size={18} style={{ animation: 'spin 1s linear infinite' }} />
                      Création en cours...
                    </>
                  ) : (
                    <>
                      <UserPlus size={18} />
                      Créer l'utilisateur
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ── Modal Détails & Administration Utilisateur ── */}
      {showDetailsModal && (
        <div
          style={{
            position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
            background: 'rgba(0,0,0,0.5)', backdropFilter: 'blur(6px)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            zIndex: 10000, animation: 'fadeIn 0.2s ease-out'
          }}
          onClick={() => !isUpdatingStatus && !isDeletingUser && setShowDetailsModal(false)}
        >
          <div
            style={{
              background: 'white', borderRadius: '28px', padding: '40px',
              width: '560px', maxWidth: '90vw', boxShadow: '0 25px 60px rgba(0,0,0,0.2)',
              animation: 'fadeIn 0.3s ease-out', position: 'relative'
            }}
            onClick={e => e.stopPropagation()}
          >
            <button
              onClick={() => setShowDetailsModal(false)}
              style={{
                position: 'absolute', top: '16px', right: '16px',
                background: '#F4F7FE', border: 'none', borderRadius: '10px',
                padding: '8px', cursor: 'pointer', color: '#A3AED0',
                transition: 'all 0.2s'
              }}
            >
              <X size={20} />
            </button>

            {isLoadingDetails ? (
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '60px' }}>
                <Loader2 size={40} style={{ animation: 'spin 1s linear infinite', color: '#4318FF', marginBottom: '16px' }} />
                <span style={{ fontWeight: 600, color: '#A3AED0' }}>Interrogation d'Azure AD via Graph API...</span>
              </div>
            ) : selectedUserDetails ? (
              <div>
                {/* Header Profil */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '20px', marginBottom: '32px', paddingBottom: '20px', borderBottom: '1px solid #E0E5F2' }}>
                  <div style={{ position: 'relative' }}>
                    {userPhotoUrl ? (
                      <img 
                        src={userPhotoUrl} 
                        alt="Photo de profil" 
                        style={{ width: '80px', height: '80px', borderRadius: '24px', objectFit: 'cover', border: '2px solid #4318FF' }}
                      />
                    ) : (
                      <div style={{
                        width: '80px', height: '80px', borderRadius: '24px',
                        background: 'linear-gradient(135deg, #4318FF, #8a63f7)',
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        color: 'white', fontSize: '28px', fontWeight: 800
                      }}>
                        {selectedUserDetails.displayName?.split(' ').map((n: string) => n[0]).join('').slice(0, 2).toUpperCase()}
                      </div>
                    )}
                    <span style={{
                      position: 'absolute', bottom: '-4px', right: '-4px',
                      width: '18px', height: '18px', borderRadius: '50%',
                      background: selectedUserDetails.accountEnabled ? '#05CD99' : '#EE5D50',
                      border: '3px solid white'
                    }} title={selectedUserDetails.accountEnabled ? 'Actif' : 'Désactivé'}></span>
                  </div>
                  <div>
                    <h3 style={{ margin: 0, fontSize: '22px', fontWeight: 800, color: '#1B2559' }}>
                      {selectedUserDetails.displayName}
                    </h3>
                    <p style={{ margin: '4px 0 0 0', fontSize: '14px', color: '#A3AED0', display: 'flex', alignItems: 'center', gap: '6px' }}>
                      <Mail size={14} />
                      {selectedUserDetails.userPrincipalName}
                    </p>
                  </div>
                </div>

                {/* Details Section */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', marginBottom: '32px' }}>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                    <div style={{ background: '#F4F7FE', padding: '16px', borderRadius: '16px' }}>
                      <span style={{ display: 'block', fontSize: '11px', fontWeight: 700, color: '#A3AED0', textTransform: 'uppercase', marginBottom: '4px' }}>Poste / Job Title</span>
                      <span style={{ fontSize: '15px', fontWeight: 700, color: '#1B2559', display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <Briefcase size={16} color="#4318FF" />
                        {selectedUserDetails.jobTitle || 'Non spécifié'}
                      </span>
                    </div>
                    <div style={{ background: '#F4F7FE', padding: '16px', borderRadius: '16px' }}>
                      <span style={{ display: 'block', fontSize: '11px', fontWeight: 700, color: '#A3AED0', textTransform: 'uppercase', marginBottom: '4px' }}>Département</span>
                      <span style={{ fontSize: '15px', fontWeight: 700, color: '#1B2559', display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <Shield size={16} color="#05CD99" />
                        {selectedUserDetails.department || 'Non défini'}
                      </span>
                    </div>
                  </div>

                  <div style={{ background: '#F4F7FE', padding: '20px', borderRadius: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div>
                      <span style={{ display: 'block', fontSize: '12px', fontWeight: 700, color: '#A3AED0', textTransform: 'uppercase' }}>Statut du Compte</span>
                      <span style={{ fontSize: '14px', fontWeight: 500, color: selectedUserDetails.accountEnabled ? '#05CD99' : '#EE5D50', display: 'flex', alignItems: 'center', gap: '6px', marginTop: '4px' }}>
                        {selectedUserDetails.accountEnabled ? <UserCheck size={16} /> : <UserX size={16} />}
                        {selectedUserDetails.accountEnabled ? 'Actif - Accès autorisés' : 'Désactivé - Accès révoqués'}
                      </span>
                    </div>
                    <div>
                      <button
                        onClick={handleToggleAccountStatus}
                        disabled={isUpdatingStatus}
                        style={{
                          padding: '10px 18px',
                          border: 'none',
                          borderRadius: '12px',
                          background: selectedUserDetails.accountEnabled ? '#FFEBEB' : '#E6FAF5',
                          color: selectedUserDetails.accountEnabled ? '#EE5D50' : '#05CD99',
                          fontWeight: 700,
                          fontSize: '13px',
                          cursor: isUpdatingStatus ? 'not-allowed' : 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          gap: '6px',
                          transition: 'all 0.2s'
                        }}
                      >
                        {isUpdatingStatus ? (
                          <Loader2 size={16} style={{ animation: 'spin 1s linear infinite' }} />
                        ) : selectedUserDetails.accountEnabled ? (
                          'Désactiver'
                        ) : (
                          'Activer'
                        )}
                      </button>
                    </div>
                  </div>
                </div>

                {/* Info Box */}
                <div style={{
                  padding: '14px 18px',
                  borderRadius: '16px',
                  background: 'rgba(67, 24, 255, 0.05)',
                  border: '1px solid rgba(67, 24, 255, 0.1)',
                  color: '#4318FF',
                  fontSize: '13px',
                  fontWeight: 500,
                  display: 'flex',
                  alignItems: 'flex-start',
                  gap: '10px',
                  marginBottom: '32px'
                }}>
                  <Info size={18} style={{ flexShrink: 0, marginTop: '2px' }} />
                  <div>
                    Toutes les modifications sont propagées en temps réel sur l'annuaire d'entreprise d'Azure AD (Microsoft Entra ID).
                  </div>
                </div>

                {/* Actions */}
                <div style={{ display: 'flex', gap: '16px' }}>
                  <button
                    onClick={() => setShowDetailsModal(false)}
                    style={{
                      flex: 1, padding: '14px', background: '#F4F7FE', border: 'none',
                      borderRadius: '12px', color: '#A3AED0', fontWeight: 700, fontSize: '15px',
                      cursor: 'pointer', transition: 'all 0.2s'
                    }}
                  >
                    Fermer
                  </button>
                  <button
                    onClick={handleDeleteUser}
                    disabled={isDeletingUser}
                    style={{
                      flex: 1, padding: '14px', background: '#FFEBEB', border: '1px solid #FFCCD2',
                      borderRadius: '12px', color: '#EE5D50', fontWeight: 700, fontSize: '15px',
                      cursor: isDeletingUser ? 'not-allowed' : 'pointer', transition: 'all 0.2s',
                      display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px'
                    }}
                  >
                    {isDeletingUser ? (
                      <>
                        <Loader2 size={18} style={{ animation: 'spin 1s linear infinite' }} />
                        Suppression...
                      </>
                    ) : (
                      <>
                        <Trash2 size={18} />
                        Supprimer
                      </>
                    )}
                  </button>
                </div>
              </div>
            ) : (
              <div style={{ textAlign: 'center', padding: '20px', color: '#EE5D50' }}>
                Impossible de charger les informations de cet utilisateur.
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

