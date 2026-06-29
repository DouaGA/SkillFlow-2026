// @ts-nocheck
/**
 * CertificatsTab - Version BeeExpert Premium pour le Portail Admin
 */
import * as React from 'react';
import { useState, useEffect, useMemo, useContext } from 'react';
import { CertificatService } from '../../../../shared/services/CertificatService';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import CertificatList from './CertificatList';
import { 
  Search, 
  RefreshCw, 
  Award, 
  ShieldCheck, 
  FileText, 
  TrendingUp,
  Download,
  AlertCircle,
  ArrowLeft
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import { type ICertificat } from '../../../../shared/types';
import styles from './CertificatsTab.module.scss';

export default function CertificatsTab(): JSX.Element {
  const { initialized } = useContext(SharePointContext);
  const [certificats, setCertificats] = useState<ICertificat[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const { popView } = usePortalFlow();

  const loadCertificats = async (): Promise<void> => {
    if (!initialized) return;
    setLoading(true);
    try {
      const data = await CertificatService.getAll();
      setCertificats(data);
      setError(null);
    } catch (err) {
      console.error("❌ Error loading admin certificats:", err);
      setError("Le registre des certifications est temporairement inaccessible.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadCertificats();
  }, [initialized]);

  const filteredCertificats = useMemo(() => {
    return certificats.filter(c => 
      c.EmployeNom?.toLowerCase().includes(searchTerm.toLowerCase()) || 
      c.FormationTitle?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (c.NumeroCertificat || '').toLowerCase().includes(searchTerm.toLowerCase())
    );
  }, [certificats, searchTerm]);

  const stats = {
    total: certificats.length,
    verifies: certificats.filter(c => c.Verifie).length,
    expiring: certificats.filter(c => c.DateExpiration && new Date(c.DateExpiration) < new Date()).length
  };

  return (
    <div className={styles.tabContainer}>
      {/* Header Section Premium */}
      <div className={styles.header}>
        <div>
          <h2 className={styles.pageTitle} style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
             <Award size={28} color="#F5A623" /> 
             Registre des certifications
          </h2>
          <p style={{ margin: '4px 0 0 0', color: '#707EAE', fontSize: '14px', fontWeight: 500 }}>
             Validation et suivi de l'authenticité des diplômes émis par SkillFlow
          </p>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <button 
            onClick={() => void loadCertificats()} 
            className={styles.exportBtn}
            style={{ backgroundColor: 'white', color: '#707EAE', border: '1px solid #E0E5F2' }}
            title="Rafraîchir"
          >
            <RefreshCw size={20} className={loading ? 'animate-spin' : ''} />
          </button>
          
          <button className={styles.exportBtn}>
            <Download size={20} />
            Exporter le registre
          </button>
        </div>
      </div>

      {/* Mini Stats BeeExpert */}
      <div className={styles.statsGrid}>
        <div className={styles.statMini}>
          <div className={styles.accentBar} style={{ backgroundColor: '#F5A623' }} />
          <div className={styles.iconBox} style={{ backgroundColor: 'rgba(245, 166, 35, 0.1)', color: '#F5A623' }}>
            <FileText size={22} />
          </div>
          <div>
            <div className={styles.label}>Certificats émis</div>
            <div className={styles.value}>{stats.total}</div>
          </div>
        </div>

        <div className={styles.statMini}>
          <div className={styles.accentBar} style={{ backgroundColor: '#05CD99' }} />
          <div className={styles.iconBox} style={{ backgroundColor: 'rgba(5, 205, 153, 0.1)', color: '#05CD99' }}>
            <ShieldCheck size={22} />
          </div>
          <div>
            <div className={styles.label}>Authentifiés</div>
            <div className={styles.value}>{stats.verifies}</div>
          </div>
        </div>

        <div className={styles.statMini}>
          <div className={styles.accentBar} style={{ backgroundColor: '#4318FF' }} />
          <div className={styles.iconBox} style={{ backgroundColor: 'rgba(67, 24, 255, 0.1)', color: '#4318FF' }}>
            <TrendingUp size={22} />
          </div>
          <div>
            <div className={styles.label}>Taux de succès</div>
            <div className={styles.value}>94.2%</div>
          </div>
        </div>
      </div>

      {/* Modern Search Wrapper */}
      <div style={{ display: 'flex', gap: '24px', marginBottom: '32px', alignItems: 'center' }}>
        <div className={styles.searchWrapper}>
          <Search size={18} className={styles.searchIcon} />
          <input 
            type="text" 
            className={styles.searchInput}
            placeholder="Rechercher par employé, formation ou n° de référence..." 
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
      </div>

      {error && (
        <div style={{ backgroundColor: '#fef2f2', border: '1px solid #fee2e2', color: '#dc2626', padding: '16px', borderRadius: '16px', marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '12px' }}>
          <AlertCircle size={20} />
          <span style={{ fontWeight: 600 }}>{error}</span>
        </div>
      )}

      {loading && certificats.length === 0 ? (
        <div style={{ padding: '80px', textAlign: 'center', color: '#A3AED0' }}>
           <RefreshCw size={40} className="animate-spin" style={{ marginBottom: '16px', color: '#F5A623', opacity: 0.5 }} />
           <p style={{ fontWeight: 600 }}>Synchronisation avec le registre central...</p>
        </div>
      ) : (
        <CertificatList certificats={filteredCertificats} />
      )}
    </div>
  );
}

