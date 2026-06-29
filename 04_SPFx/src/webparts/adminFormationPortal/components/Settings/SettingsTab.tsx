// @ts-nocheck
import * as React from 'react';
import { useState, useEffect } from 'react';
import { 
  Settings, 
  Save, 
  RotateCcw, 
  CheckCircle, 
  Palette, 
  Building2, 
  Target, 
  Globe, 
  Bell, 
  Download, 
  Upload,
  Eye,
  EyeOff,
  ArrowLeft,
  Shield
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import styles from '../AdminFormationPortal.module.scss';

interface ISettings {
  appName: string;
  appShortName: string;
  primaryColor: string;
  secondaryColor: string;
  accentColor: string;
  logoUrl: string;
  faviconUrl: string;
  theme: 'light' | 'dark' | 'auto';
  companyName: string;
  companyEmail: string;
  companyPhone: string;
  companyAddress: string;
  footerText: string;
  language: string;
  dateFormat: string;
  timezone: string;
  notificationsEnabled: boolean;
  emailNotifications: boolean;
  teamsNotifications: boolean;
  // Activation des modules
  moduleCatalogue: boolean;
  moduleSessions: boolean;
  moduleFormateurs: boolean;
  moduleCertificats: boolean;
  moduleApprobations: boolean;
  moduleAnalytics: boolean;
  // Seuils & Règles
  budgetMaxParEmployee: number;
  autoApprovalThreshold: number;
  minScoreForCertification: number;
}

const defaultSettings: ISettings = {
  appName: "SkillFlow",
  appShortName: "SF",
  primaryColor: "#F5A623",
  secondaryColor: "#1B2A47",
  accentColor: "#d13438",
  logoUrl: "",
  faviconUrl: "",
  theme: "light",
  companyName: "Alight MEA",
  companyEmail: "contact@alight.com",
  companyPhone: "+216 31 234 567",
  companyAddress: "Tunis, Tunisie",
  footerText: "SkillFlow - Gestion des formations",
  language: "fr",
  dateFormat: "DD/MM/YYYY",
  timezone: "Africa/Tunis",
  notificationsEnabled: true,
  emailNotifications: true,
  teamsNotifications: true,
  moduleCatalogue: true,
  moduleSessions: true,
  moduleFormateurs: true,
  moduleCertificats: true,
  moduleApprobations: true,
  moduleAnalytics: true,
  budgetMaxParEmployee: 3000,
  autoApprovalThreshold: 500,
  minScoreForCertification: 80
};

export default function SettingsTab(): JSX.Element {
  const [settings, setSettings] = useState<ISettings>(defaultSettings);
  const [showPreview, setShowPreview] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);
  const { popView } = usePortalFlow();

  // Charger les paramètres sauvegardés
  useEffect(() => {
    const saved = localStorage.getItem('skillflow_admin_settings');
    if (saved) {
      try {
        setSettings({ ...defaultSettings, ...JSON.parse(saved) });
      } catch (e) {}
    }
  }, []);

  // Sauvegarder les paramètres
  const handleSave = () => {
    localStorage.setItem('skillflow_admin_settings', JSON.stringify(settings));
    
    // Notifier immédiatement l'application du changement de thème et de paramètres
    window.dispatchEvent(new CustomEvent('skillflow-theme-change', { detail: settings.theme }));
    window.dispatchEvent(new CustomEvent('skillflow-settings-change'));

    setSaveSuccess(true);
    setTimeout(() => {
      setSaveSuccess(false);
    }, 2000);
  };

  const handleReset = () => {
    if (window.confirm('Réinitialiser tous les paramètres aux valeurs par défaut ?')) {
      setSettings(defaultSettings);
    }
  };

  const handleExport = () => {
    const dataStr = JSON.stringify(settings, null, 2);
    const blob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'skillflow_settings.json';
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleImport = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (ev) => {
      try {
        const imported = JSON.parse(ev.target?.result as string);
        setSettings({ ...defaultSettings, ...imported });
      } catch (err) {
        alert('Fichier invalide');
      }
    };
    reader.readAsText(file);
  };

  return (
    <div style={{ animation: 'fadeIn 0.5s ease-out' }}>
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
      {/* Header Section */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '16px', justifyContent: 'space-between', alignItems: 'center', marginBottom: '32px' }}>
        <div>
          <h2 style={{ margin: 0, fontSize: '24px', fontWeight: 800, color: '#1B2559', display: 'flex', alignItems: 'center', gap: '12px' }}>
             <Settings size={28} color="#707EAE" /> 
             Paramètres du Portail
          </h2>
          <p style={{ margin: '4px 0 0 0', color: '#707EAE', fontSize: '14px', fontWeight: 500 }}>
             Configuration globale, branding et préférences du système
          </p>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <button 
            className={styles.premiumCard} 
            style={{ padding: '10px 20px', borderRadius: '14px', color: '#707EAE', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px', border: '1px solid #E0E5F2', fontWeight: 700, fontSize: '13px' }}
            onClick={handleReset}
          >
            <RotateCcw size={18} />
            Réinitialiser
          </button>
          
          <button 
            style={{ 
              backgroundColor: '#1B2559', 
              color: 'white', 
              border: 'none', 
              padding: '12px 24px', 
              borderRadius: '14px', 
              fontWeight: 700, 
              display: 'flex', 
              alignItems: 'center', 
              gap: '10px', 
              cursor: 'pointer',
              boxShadow: '0 4px 12px rgba(15, 23, 42, 0.2)',
              transition: 'all 0.2s'
            }}
            onClick={handleSave}
          >
            <Save size={20} />
            Sauvegarder
          </button>
        </div>
      </div>

      {saveSuccess && (
        <div style={{ backgroundColor: '#dcfce7', border: '1px solid #bbf7d0', color: '#166534', padding: '16px', borderRadius: '16px', marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '12px', animation: 'fadeIn 0.3s' }}>
          <CheckCircle size={20} />
          <span style={{ fontWeight: 600 }}>Configuration mise à jour avec succès ! Certains changements nécessitent un rafraîchissement de la page.</span>
        </div>
      )}

      {/* Main Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '24px' }}>
        
        {/* Section: Branding */}
        <div className={styles.premiumCard} style={{ background: '#fff' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
            <div style={{ padding: '10px', borderRadius: '12px', background: 'rgba(245, 166, 35, 0.1)', color: '#F5A623' }}>
              <Palette size={20} />
            </div>
            <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 800, color: '#1B2559' }}>Branding & Design</h3>
          </div>
          
          <div style={groupStyle}>
            <label style={labelStyle}>Nom de l'application</label>
            <input type="text" value={settings.appName} onChange={e => setSettings({...settings, appName: e.target.value})} className={styles.premiumCard} style={inputStyle} />
          </div>
          
          <div style={groupStyle}>
            <label style={labelStyle}>Couleur primaire</label>
            <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
              <input type="color" value={settings.primaryColor} onChange={e => setSettings({...settings, primaryColor: e.target.value})} style={colorPickStyle} />
              <input type="text" value={settings.primaryColor} onChange={e => setSettings({...settings, primaryColor: e.target.value})} className={styles.premiumCard} style={{...inputStyle, flex: 1}} />
            </div>
          </div>

          <div style={groupStyle}>
            <label style={labelStyle}>Thème visuel</label>
            <select value={settings.theme} onChange={e => setSettings({...settings, theme: e.target.value as any})} className={styles.premiumCard} style={inputStyle}>
              <option value="light">Mode Clair (Défaut)</option>
              <option value="dark">Mode Sombre</option>
              <option value="auto">Automatique (Système)</option>
            </select>
          </div>
        </div>

        {/* Section: Company */}
        <div className={styles.premiumCard} style={{ background: '#fff' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
            <div style={{ padding: '10px', borderRadius: '12px', background: '#EEE9FF', color: '#4318FF' }}>
              <Building2 size={20} />
            </div>
            <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 800, color: '#1B2559' }}>Informations Société</h3>
          </div>
          
          <div style={groupStyle}>
            <label style={labelStyle}>Nom de l'organisation</label>
            <input type="text" value={settings.companyName} onChange={e => setSettings({...settings, companyName: e.target.value})} className={styles.premiumCard} style={inputStyle} />
          </div>
          
          <div style={groupStyle}>
            <label style={labelStyle}>Contact Email Performance</label>
            <input type="email" value={settings.companyEmail} onChange={e => setSettings({...settings, companyEmail: e.target.value})} className={styles.premiumCard} style={inputStyle} />
          </div>
          
          <div style={groupStyle}>
            <label style={labelStyle}>Pied de page (Copyright)</label>
            <input type="text" value={settings.footerText} onChange={e => setSettings({...settings, footerText: e.target.value})} className={styles.premiumCard} style={inputStyle} />
          </div>
        </div>

        {/* Section: Localization */}
        <div className={styles.premiumCard} style={{ background: '#fff' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
            <div style={{ padding: '10px', borderRadius: '12px', background: '#E6FAF5', color: '#05CD99' }}>
              <Globe size={20} />
            </div>
            <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 800, color: '#1B2559' }}>Langue & Région</h3>
          </div>
          
          <div style={groupStyle}>
            <label style={labelStyle}>Langue par défaut</label>
            <select value={settings.language} onChange={e => setSettings({...settings, language: e.target.value})} className={styles.premiumCard} style={inputStyle}>
              <option value="fr">Français (France)</option>
              <option value="en">English (International)</option>
              <option value="ar">العربية (MENA)</option>
            </select>
          </div>
          
          <div style={groupStyle}>
            <label style={labelStyle}>Format de date</label>
            <select value={settings.dateFormat} onChange={e => setSettings({...settings, dateFormat: e.target.value})} className={styles.premiumCard} style={inputStyle}>
              <option>DD/MM/YYYY (24/12/2026)</option>
              <option>YYYY-MM-DD (2026-12-24)</option>
              <option>MM/DD/YYYY (12/24/2026)</option>
            </select>
          </div>
        </div>

        {/* Section: Dynamic Modules Activation */}
        <div className={styles.premiumCard} style={{ background: '#fff' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
            <div style={{ padding: '10px', borderRadius: '12px', background: 'rgba(67, 24, 255, 0.1)', color: '#4318FF' }}>
              <Shield size={20} />
            </div>
            <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 800, color: '#1B2559' }}>Activation des Modules</h3>
          </div>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {/* Catalog */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <span style={{ display: 'block', fontSize: '14px', fontWeight: 700, color: '#1B2559' }}>Catalogue de formations</span>
                <span style={{ fontSize: '11px', color: '#A3AED0' }}>Permet la consultation et demandes d'inscriptions</span>
              </div>
              <label style={{ position: 'relative', display: 'inline-block', width: '48px', height: '24px', cursor: 'pointer' }}>
                <input 
                  type="checkbox" 
                  checked={settings.moduleCatalogue} 
                  onChange={e => setSettings({...settings, moduleCatalogue: e.target.checked})}
                  style={{ opacity: 0, width: 0, height: 0 }} 
                />
                <span style={{
                  position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
                  backgroundColor: settings.moduleCatalogue ? '#05CD99' : '#A3AED0',
                  transition: '0.3s', borderRadius: '24px'
                }}>
                  <span style={{
                    position: 'absolute', height: '18px', width: '18px', left: settings.moduleCatalogue ? '26px' : '4px', bottom: '3px',
                    backgroundColor: 'white', transition: '0.3s', borderRadius: '50%'
                  }}></span>
                </span>
              </label>
            </div>

            {/* Sessions */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid #F4F7FE', paddingTop: '12px' }}>
              <div>
                <span style={{ display: 'block', fontSize: '14px', fontWeight: 700, color: '#1B2559' }}>Planification des Sessions</span>
                <span style={{ fontSize: '11px', color: '#A3AED0' }}>Permet la planification et le calendrier</span>
              </div>
              <label style={{ position: 'relative', display: 'inline-block', width: '48px', height: '24px', cursor: 'pointer' }}>
                <input 
                  type="checkbox" 
                  checked={settings.moduleSessions} 
                  onChange={e => setSettings({...settings, moduleSessions: e.target.checked})}
                  style={{ opacity: 0, width: 0, height: 0 }} 
                />
                <span style={{
                  position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
                  backgroundColor: settings.moduleSessions ? '#05CD99' : '#A3AED0',
                  transition: '0.3s', borderRadius: '24px'
                }}>
                  <span style={{
                    position: 'absolute', height: '18px', width: '18px', left: settings.moduleSessions ? '26px' : '4px', bottom: '3px',
                    backgroundColor: 'white', transition: '0.3s', borderRadius: '50%'
                  }}></span>
                </span>
              </label>
            </div>

            {/* Formateurs */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid #F4F7FE', paddingTop: '12px' }}>
              <div>
                <span style={{ display: 'block', fontSize: '14px', fontWeight: 700, color: '#1B2559' }}>Gestion des Formateurs</span>
                <span style={{ fontSize: '11px', color: '#A3AED0' }}>Supervision du vivier de formateurs</span>
              </div>
              <label style={{ position: 'relative', display: 'inline-block', width: '48px', height: '24px', cursor: 'pointer' }}>
                <input 
                  type="checkbox" 
                  checked={settings.moduleFormateurs} 
                  onChange={e => setSettings({...settings, moduleFormateurs: e.target.checked})}
                  style={{ opacity: 0, width: 0, height: 0 }} 
                />
                <span style={{
                  position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
                  backgroundColor: settings.moduleFormateurs ? '#05CD99' : '#A3AED0',
                  transition: '0.3s', borderRadius: '24px'
                }}>
                  <span style={{
                    position: 'absolute', height: '18px', width: '18px', left: settings.moduleFormateurs ? '26px' : '4px', bottom: '3px',
                    backgroundColor: 'white', transition: '0.3s', borderRadius: '50%'
                  }}></span>
                </span>
              </label>
            </div>

            {/* Certificats */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid #F4F7FE', paddingTop: '12px' }}>
              <div>
                <span style={{ display: 'block', fontSize: '14px', fontWeight: 700, color: '#1B2559' }}>Certificats & Diplômes</span>
                <span style={{ fontSize: '11px', color: '#A3AED0' }}>Délivrance et génération automatique</span>
              </div>
              <label style={{ position: 'relative', display: 'inline-block', width: '48px', height: '24px', cursor: 'pointer' }}>
                <input 
                  type="checkbox" 
                  checked={settings.moduleCertificats} 
                  onChange={e => setSettings({...settings, moduleCertificats: e.target.checked})}
                  style={{ opacity: 0, width: 0, height: 0 }} 
                />
                <span style={{
                  position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
                  backgroundColor: settings.moduleCertificats ? '#05CD99' : '#A3AED0',
                  transition: '0.3s', borderRadius: '24px'
                }}>
                  <span style={{
                    position: 'absolute', height: '18px', width: '18px', left: settings.moduleCertificats ? '26px' : '4px', bottom: '3px',
                    backgroundColor: 'white', transition: '0.3s', borderRadius: '50%'
                  }}></span>
                </span>
              </label>
            </div>

            {/* Approbations */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid #F4F7FE', paddingTop: '12px' }}>
              <div>
                <span style={{ display: 'block', fontSize: '14px', fontWeight: 700, color: '#1B2559' }}>Circuit d'Approbations</span>
                <span style={{ fontSize: '11px', color: '#A3AED0' }}>Validation hiérarchique multi-niveaux</span>
              </div>
              <label style={{ position: 'relative', display: 'inline-block', width: '48px', height: '24px', cursor: 'pointer' }}>
                <input 
                  type="checkbox" 
                  checked={settings.moduleApprobations} 
                  onChange={e => setSettings({...settings, moduleApprobations: e.target.checked})}
                  style={{ opacity: 0, width: 0, height: 0 }} 
                />
                <span style={{
                  position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
                  backgroundColor: settings.moduleApprobations ? '#05CD99' : '#A3AED0',
                  transition: '0.3s', borderRadius: '24px'
                }}>
                  <span style={{
                    position: 'absolute', height: '18px', width: '18px', left: settings.moduleApprobations ? '26px' : '4px', bottom: '3px',
                    backgroundColor: 'white', transition: '0.3s', borderRadius: '50%'
                  }}></span>
                </span>
              </label>
            </div>

            {/* Analytics */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid #F4F7FE', paddingTop: '12px' }}>
              <div>
                <span style={{ display: 'block', fontSize: '14px', fontWeight: 700, color: '#1B2559' }}>Analytiques & Power BI</span>
                <span style={{ fontSize: '11px', color: '#A3AED0' }}>Rapports de performance et finances L&D</span>
              </div>
              <label style={{ position: 'relative', display: 'inline-block', width: '48px', height: '24px', cursor: 'pointer' }}>
                <input 
                  type="checkbox" 
                  checked={settings.moduleAnalytics} 
                  onChange={e => setSettings({...settings, moduleAnalytics: e.target.checked})}
                  style={{ opacity: 0, width: 0, height: 0 }} 
                />
                <span style={{
                  position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
                  backgroundColor: settings.moduleAnalytics ? '#05CD99' : '#A3AED0',
                  transition: '0.3s', borderRadius: '24px'
                }}>
                  <span style={{
                    position: 'absolute', height: '18px', width: '18px', left: settings.moduleAnalytics ? '26px' : '4px', bottom: '3px',
                    backgroundColor: 'white', transition: '0.3s', borderRadius: '50%'
                  }}></span>
                </span>
              </label>
            </div>
          </div>
        </div>

        {/* Section: Seuils & Règles Système */}
        <div className={styles.premiumCard} style={{ background: '#fff' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
            <div style={{ padding: '10px', borderRadius: '12px', background: 'rgba(232, 97, 10, 0.1)', color: '#E8610A' }}>
              <Target size={20} />
            </div>
            <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 800, color: '#1B2559' }}>Seuils & Règles Système</h3>
          </div>
          
          <div style={groupStyle}>
            <label style={labelStyle}>Budget Max Annuel par Collaborateur (DT)</label>
            <input 
              type="number" 
              value={settings.budgetMaxParEmployee} 
              onChange={e => setSettings({...settings, budgetMaxParEmployee: Number(e.target.value)})} 
              className={styles.premiumCard} 
              style={inputStyle} 
            />
          </div>

          <div style={groupStyle}>
            <label style={labelStyle}>Seuil d'approbation automatique (DT)</label>
            <input 
              type="number" 
              value={settings.autoApprovalThreshold} 
              onChange={e => setSettings({...settings, autoApprovalThreshold: Number(e.target.value)})} 
              className={styles.premiumCard} 
              style={inputStyle} 
            />
            <span style={{ fontSize: '11px', color: '#A3AED0', display: 'block', marginTop: '4px' }}>
              Les formations coûtant moins que ce montant seront approuvées automatiquement sans circuit de validation.
            </span>
          </div>

          <div style={groupStyle}>
            <label style={labelStyle}>Score Minimum d'Évaluation pour Certification (%)</label>
            <input 
              type="number" 
              value={settings.minScoreForCertification} 
              onChange={e => setSettings({...settings, minScoreForCertification: Number(e.target.value)})} 
              className={styles.premiumCard} 
              style={inputStyle} 
            />
          </div>
        </div>

        {/* Section: Backup & Preview */}
        <div className={styles.premiumCard} style={{ background: '#fff' }}>
           <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
            <div style={{ padding: '10px', borderRadius: '12px', background: 'rgba(148, 163, 184, 0.1)', color: '#707EAE' }}>
              <Download size={20} />
            </div>
            <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 800, color: '#1B2559' }}>Maintenance & Data</h3>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <button 
              className={styles.premiumCard} 
              style={{ padding: '16px', borderRadius: '16px', color: '#475569', cursor: 'pointer', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '8px', border: '1px solid #E0E5F2', fontWeight: 700 }}
              onClick={handleExport}
            >
              <Download size={24} />
              Exporter
            </button>
            <label 
              className={styles.premiumCard} 
              style={{ padding: '16px', borderRadius: '16px', color: '#475569', cursor: 'pointer', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '8px', border: '1px solid #E0E5F2', fontWeight: 700 }}
            >
              <Upload size={24} />
              Importer
              <input type="file" accept=".json" style={{ display: 'none' }} onChange={handleImport} />
            </label>
          </div>

          <button 
            className={styles.premiumCard} 
            style={{ 
              width: '100%', 
              marginTop: '16px', 
              padding: '16px', 
              borderRadius: '16px', 
              color: '#fff', 
              background: '#1B2559',
              cursor: 'pointer', 
              display: 'flex', 
              alignItems: 'center', 
              justifyContent: 'center',
              gap: '12px', 
              border: 'none', 
              fontWeight: 700 
            }}
            onClick={() => setShowPreview(!showPreview)}
          >
            {showPreview ? <EyeOff size={20} /> : <Eye size={20} />}
            {showPreview ? 'Masquer l\'aperçu' : 'Voir l\'aperçu du Branding'}
          </button>
        </div>
      </div>

      {/* Live Preview Area */}
      {showPreview && (
        <div style={{ marginTop: '32px', animation: 'slideUp 0.4s ease-out' }}>
          <div className={styles.premiumCard} style={{ background: '#fff', padding: '40px' }}>
             <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '32px' }}>
                <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: settings.primaryColor, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#fff', fontWeight: 800, fontSize: '20px' }}>
                   {settings.appShortName}
                </div>
                <div>
                   <h1 style={{ margin: 0, fontSize: '24px', fontWeight: 800 }}>{settings.appName}</h1>
                   <p style={{ margin: 0, fontSize: '13px', color: '#707EAE' }}>Portail de formation</p>
                </div>
             </div>

             <div className={styles.premiumCard} style={{ background: `${settings.primaryColor}08`, border: `1px dashed ${settings.primaryColor}40`, padding: '32px' }}>
                <p style={{ marginBottom: '24px', fontWeight: 500, color: '#475569' }}>Ceci est un aperçu dynamique du design system appliqué à votre organisation.</p>
                <div style={{ display: 'flex', gap: '12px' }}>
                   <button style={{ padding: '12px 24px', borderRadius: '12px', border: 'none', background: settings.primaryColor, color: '#fff', fontWeight: 700 }}>Action Primaire</button>
                   <button style={{ padding: '12px 24px', borderRadius: '12px', border: `1px solid ${settings.primaryColor}40`, background: '#fff', color: settings.primaryColor, fontWeight: 700 }}>Bouton Secondaire</button>
                </div>
             </div>
          </div>
        </div>
      )}
    </div>
  );
}

const labelStyle: React.CSSProperties = {
  display: 'block',
  fontSize: '13px',
  fontWeight: 700,
  color: '#707EAE',
  marginBottom: '8px',
  textTransform: 'uppercase',
  letterSpacing: '0.05em'
};

const inputStyle: React.CSSProperties = {
  width: '100%',
  padding: '12px 16px',
  borderRadius: '12px',
  border: '1px solid #E0E5F2',
  fontSize: '14px',
  outline: 'none',
  background: '#F4F7FE',
  color: '#1B2559',
  boxSizing: 'border-box'
};

const groupStyle: React.CSSProperties = {
  marginBottom: '20px'
};

const colorPickStyle: React.CSSProperties = {
  width: '48px',
  height: '48px',
  padding: 0,
  border: 'none',
  borderRadius: '12px',
  cursor: 'pointer',
  background: 'none'
};

