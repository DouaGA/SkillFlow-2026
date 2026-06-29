import * as React from 'react';
import { useState, useEffect } from 'react';
import { MSGraphService } from '../../../../shared/services/MSGraphService';
import { Users, Search, Settings, ChevronRight } from 'lucide-react';
import { GroupDetails } from './GroupDetails';
import { SearchCenter } from './SearchCenter';
import { RoleSimulator } from '../../../../shared/components/Admin/RoleSimulator';

interface IGroup {
  Id: string; // GUID pour Graph
  Title: string;
  Description: string;
}

export const UserManagementTab: React.FC = () => {
  const [activeView, setActiveView] = useState<'groups' | 'groupDetails' | 'search'>('groups');
  const [selectedGroupId, setSelectedGroupId] = useState<string | null>(null);
  const [selectedGroupTitle, setSelectedGroupTitle] = useState<string>('');
  
  const [groups, setGroups] = useState<IGroup[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  useEffect(() => {
    if (activeView === 'groups') {
      loadGroups();
    }
  }, [activeView]);

  const loadGroups = async () => {
    setIsLoading(true);
    try {
      console.log("🔍 [Debug] Tentative de chargement des groupes via Graph API...");
      const adGroups = await MSGraphService.getAllGroups();
      console.log("📦 [Debug] Groupes reçus de Graph:", adGroups);
      
      const filteredGroups = adGroups.map(g => ({
        Id: g.id, 
        Title: g.displayName,
        Description: g.description || 'Groupe Azure AD'
      }));
      
      setGroups(filteredGroups);
    } catch (error) {
      console.error("❌ [Debug] Erreur dans loadGroups:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleViewGroup = (id: string, title: string) => {
    setSelectedGroupId(id);
    setSelectedGroupTitle(title);
    setActiveView('groupDetails');
  };

  const [currentTab, setCurrentTab] = useState<'search' | 'roles'>('search');

  const renderGroupsView = () => (
    <div style={{ animation: 'fadeIn 0.3s ease-out' }}>
      {isLoading ? (
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '60px', color: '#64748b' }}>
          <div className="spinner" style={{ marginRight: '12px' }}></div>
          Chargement des rôles Azure AD (Microsoft Graph)...
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '20px' }}>
          {groups.map(group => (
            <div key={group.Id} className="premiumCard" style={{ background: 'white', borderRadius: '16px', padding: '24px', border: '1px solid #E0E5F2', transition: 'all 0.3s ease', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', boxShadow: '0 4px 15px rgba(0,0,0,0.03)' }}>
              <div style={{ display: 'flex', alignItems: 'flex-start', gap: '16px', marginBottom: '24px' }}>
                <div style={{ background: '#F4F7FE', padding: '12px', borderRadius: '12px', color: '#4318FF' }}>
                  <Users size={24} />
                </div>
                <div>
                  <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 700, color: '#1B2559' }}>{group.Title}</h3>
                  <p style={{ margin: '4px 0 0 0', fontSize: '13px', color: '#A3AED0' }}>Groupe de sécurité Azure AD</p>
                </div>
              </div>
              <button 
                onClick={() => handleViewGroup(group.Id, group.Title)}
                style={{ width: '100%', padding: '12px', background: '#F4F7FE', border: 'none', borderRadius: '10px', color: '#4318FF', fontWeight: 700, cursor: 'pointer', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '8px', transition: 'all 0.2s' }}
                onMouseOver={(e) => e.currentTarget.style.background = '#E0E5F2'}
                onMouseOut={(e) => e.currentTarget.style.background = '#F4F7FE'}
              >
                Gérer les membres (Graph) <ChevronRight size={18} />
              </button>
            </div>
          ))}
          {groups.length === 0 && !isLoading && (
            <div style={{ color: '#64748b', padding: '40px', textAlign: 'center', width: '100%', gridColumn: '1 / -1' }}>
              Aucun groupe Azure AD trouvé ou erreur de permission Graph.
            </div>
          )}
        </div>
      )}
    </div>
  );

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '32px', animation: 'fadeIn 0.4s ease-out' }}>
      
      {/* Header Section Premium */}
      <div style={{ background: 'linear-gradient(135deg, #111C44 0%, #4318FF 100%)', borderRadius: '24px', padding: '40px', color: 'white', boxShadow: '0 15px 40px rgba(67, 24, 255, 0.2)', position: 'relative', overflow: 'hidden' }}>
        <div style={{ position: 'absolute', top: '-50px', right: '-50px', width: '200px', height: '200px', background: 'rgba(255,255,255,0.1)', borderRadius: '50%', filter: 'blur(20px)' }}></div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '24px', position: 'relative', zIndex: 1 }}>
           <div style={{ background: 'rgba(255,255,255,0.15)', padding: '20px', borderRadius: '20px', backdropFilter: 'blur(10px)' }}>
             <Settings size={36} color="white" />
           </div>
           <div>
             <h1 style={{ margin: 0, fontSize: '32px', fontWeight: 800, letterSpacing: '-0.5px' }}>Hub des Accès & Sécurité</h1>
             <p style={{ margin: '10px 0 0 0', opacity: 0.85, fontSize: '16px', maxWidth: '600px', lineHeight: '1.5' }}>
               Supervisez l'annuaire de l'entreprise, gérez les permissions granulaires et assignez les rôles via les groupes SharePoint.
             </p>
           </div>
        </div>
      </div>

      {/* Simulateur de rôle (Uniquement ici comme demandé) */}
      <div style={{ marginBottom: '16px' }}>
        <RoleSimulator />
      </div>

      {/* Tabs Switcher (Pills) */}
      <div style={{ display: 'flex', gap: '16px', borderBottom: '2px solid #E0E5F2', paddingBottom: '20px' }}>
         <button 
            onClick={() => setCurrentTab('search')}
            style={{ 
              display: 'flex', alignItems: 'center', gap: '10px', padding: '12px 24px', 
              background: currentTab === 'search' ? '#4318FF' : 'transparent', 
              color: currentTab === 'search' ? 'white' : '#A3AED0', 
              border: 'none', borderRadius: '12px', fontWeight: 700, fontSize: '16px', cursor: 'pointer', transition: 'all 0.3s ease'
            }}
         >
           <Search size={20} /> Annuaire Employés
         </button>
         <button 
            onClick={() => setCurrentTab('roles')}
            style={{ 
              display: 'flex', alignItems: 'center', gap: '10px', padding: '12px 24px', 
              background: currentTab === 'roles' ? '#4318FF' : 'transparent', 
              color: currentTab === 'roles' ? 'white' : '#A3AED0', 
              border: 'none', borderRadius: '12px', fontWeight: 700, fontSize: '16px', cursor: 'pointer', transition: 'all 0.3s ease'
            }}
         >
           <Users size={20} /> Groupes & Rôles
         </button>
      </div>

      {/* Dynamic Content Area */}
      <div style={{ minHeight: '500px' }}>
         {currentTab === 'search' && (
           <div style={{ animation: 'fadeIn 0.3s ease-out' }}>
              <div className="premiumCard" style={{ background: 'white', borderRadius: '24px', padding: '32px', border: '1px solid #E0E5F2', boxShadow: '0 4px 20px rgba(0,0,0,0.02)' }}>
                <SearchCenter />
              </div>
           </div>
         )}

         {currentTab === 'roles' && (
           <div style={{ animation: 'fadeIn 0.3s ease-out' }}>
              {activeView === 'groups' && renderGroupsView()}
              {activeView === 'groupDetails' && selectedGroupId !== null && (
                <div className="premiumCard" style={{ background: 'white', borderRadius: '24px', padding: '32px', border: '1px solid #E0E5F2', boxShadow: '0 4px 20px rgba(0,0,0,0.02)' }}>
                  <GroupDetails 
                    groupId={selectedGroupId} 
                    groupTitle={selectedGroupTitle} 
                    onBack={() => setActiveView('groups')} 
                  />
                </div>
              )}
           </div>
         )}
      </div>
    </div>
  );
};
