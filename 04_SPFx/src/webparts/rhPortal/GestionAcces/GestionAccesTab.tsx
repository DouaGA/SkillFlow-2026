import * as React from 'react';
import { useState, useEffect } from 'react';
import EmployeAccesList from './EmployeAccesList';
import EmployeAccesDetails from './EmployeAccesDetails';
import { Users, CheckCircle, Settings, TrendingUp, Lock } from 'lucide-react';

interface IEmployeAcces {
  peutVoirProfil: boolean;
  peutVoirCompetences: boolean;
  peutVoirAvancement: boolean;
  peutModifier: boolean;
}

interface IEmploye {
  id: number;
  nom: string;
  email: string;
  departement: string;
  poste: string;
  dateEntree: string;
  formationsSuivies: number;
  certifications: number;
  noteMoyenne?: number;
  accesRH?: IEmployeAcces;
}

interface IGestionAccesTabProps {
  context: Record<string, unknown>;
}

export default function GestionAccesTab({ context }: IGestionAccesTabProps): JSX.Element {
  const [employes, setEmployes] = useState<IEmploye[]>([]);
  const [selectedEmploye, setSelectedEmploye] = useState<IEmploye | null>(null);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    // TODO: Load employes from SharePoint service
    const loadEmployes = async () => {
      try {
        // Replace with real data loading when service is ready
        setEmployes([]);
      } catch (err) {
        console.error('❌ Error loading employes:', err);
        setEmployes([]);
      } finally {
        setLoading(false);
      }
    };
    loadEmployes();
  }, []);

  const filteredEmployes = employes.filter((emp: IEmploye) => 
    emp.nom.toLowerCase().includes(searchTerm.toLowerCase()) ||
    emp.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
    emp.departement.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleUpdateAcces = (employeId: number, nouvellesPermissions: IEmployeAcces): void => {
    setEmployes(employes.map((emp: IEmploye) => 
      emp.id === employeId ? { ...emp, accesRH: nouvellesPermissions } : emp
    ));
    // TODO: Save changes to service
    console.log('💾 Update accès for employee', employeId, nouvellesPermissions);
  };

  if (loading) {
    return <div style={{ textAlign: 'center', padding: '40px' }}>Chargement des données...</div>;
  }

  return (
    <div>
      <h2 style={{ margin: '0 0 20px 0' }}><Lock size={28} style={{display: 'inline-block', marginRight: '8px'}} /> Gestion des accès RH</h2>
      
      {/* Barre de recherche */}
      <div style={{ marginBottom: '20px' }}>
        <input
          type="text"
          placeholder="Rechercher un employé..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          style={{
            width: '100%',
            padding: '12px',
            border: '1px solid #ddd',
            borderRadius: '5px',
            fontSize: '14px'
          }}
        />
      </div>

      {/* Stats des accès */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(4, 1fr)',
        gap: '15px',
        marginBottom: '20px'
      }}>
        <StatCard 
          icon={<Users size={20} />} 
          value={employes.length} 
          label="Employés" 
          color="#8661c5" 
        />
        <StatCard 
          icon={<CheckCircle size={20} />} 
          value={employes.filter(e => e.accesRH?.peutVoirProfil).length} 
          label="Accès profil" 
          color="#28a745" 
        />
        <StatCard 
          icon={<Settings size={20} />} 
          value={employes.filter(e => e.accesRH?.peutVoirCompetences).length} 
          label="Accès compétences" 
          color="#17a2b8" 
        />
        <StatCard 
          icon={<TrendingUp size={20} />} 
          value={employes.filter(e => e.accesRH?.peutVoirAvancement).length} 
          label="Accès avancement" 
          color="#ffc107" 
        />
      </div>

      {/* Liste des employés avec leurs accès */}
      <EmployeAccesList 
        employes={filteredEmployes as any}
        onSelectEmploye={(emp: any) => setSelectedEmploye(emp)}
        selectedId={selectedEmploye?.id}
      />

      {/* Modal de gestion des accès */}
      {selectedEmploye && (
        <EmployeAccesDetails
          employe={selectedEmploye}
          competences={[]}
          avancements={[]}
          onUpdateAcces={handleUpdateAcces}
          onClose={() => setSelectedEmploye(null)}
        />
      )}
    </div>
  );
}

function StatCard({ icon, value, label, color }: { icon: React.ReactNode | string; value: number; label: string; color: string }): JSX.Element {
  return (
    <div style={{
      background: 'white',
      padding: '15px',
      borderRadius: '8px',
      boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
      textAlign: 'center'
    }}>
      <div style={{ fontSize: '24px', marginBottom: '5px' }}>{icon}</div>
      <div style={{ fontSize: '20px', fontWeight: 'bold', color }}>{value}</div>
      <div style={{ fontSize: '12px', color: '#666' }}>{label}</div>
    </div>
  );
}
