// @ts-nocheck
import * as React from 'react';
import { useState, useEffect } from 'react';
import { 
  X, 
  Star, 
  Mail, 
  Calendar, 
  Briefcase, 
  MapPin, 
  Award, 
  BookOpen, 
  TrendingUp,
  Target,
  FileText,
  BadgeCheck
} from 'lucide-react';
import { EmployeService, IEmploye, ICompetence, IAvancement } from '../../../../shared/services/EmployeService';
import { CertificatService } from '../../../../shared/services/CertificatService';
import styles from './SuiviEmployesTab.module.scss';

interface IEmployeDetailsProps {
  employe: IEmploye & { formationsSuivies?: number, certifications?: number, noteMoyenne?: number };
  onClose: () => void;
}

export default function EmployeDetails({ employe, onClose }: IEmployeDetailsProps): JSX.Element {
  const [competences, setCompetences] = useState<any[]>([]);
  const [avancements, setAvancements] = useState<IAvancement[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchFullDetails = async () => {
      if (!employe.Id) return;
      try {
        setLoading(true);
        const [comps, avs] = await Promise.all([
          EmployeService.getCompetencesByEmployeId(employe.Id),
          EmployeService.getAvancementsByEmployeId(employe.Id)
        ]);
        setCompetences(comps);
        setAvancements(avs);
      } catch (err) {
        console.error('❌ Error fetching employee details:', err);
      } finally {
        setLoading(false);
      }
    };
    void fetchFullDetails();
  }, [employe.Id]);

  const handleExportRH = () => {
    const lines = [
      `FICHE RH - ${employe.Title}`,
      `Email: ${employe.Email}`,
      `Département: ${employe.Departement || 'N/A'}`,
      `Poste: ${employe.Poste || 'N/A'}`,
      `Date d'entrée: ${employe.StartDate ? new Date(employe.StartDate).toLocaleDateString() : 'N/A'}`,
      `---`,
      `MÉTRIQUES GLOBALES`,
      `Formations suivies: ${employe.formationsSuivies || 0}`,
      `Certifications: ${employe.certifications || 0}`,
      `Note moyenne (Engagement): ${employe.noteMoyenne ? employe.noteMoyenne.toFixed(1) : '-'} / 10`,
      `---`,
      `COMPÉTENCES (${competences.length})`,
      ...competences.map((c: any) => `- ${c.Nom} (${c.Categorie}): ${c.Niveau}/10`),
      `---`,
      `HISTORIQUE D'AVANCEMENT (${avancements.length})`,
      ...avancements.map(a => `- ${a.AdvancementDate ? new Date(a.AdvancementDate).toLocaleDateString() : 'Date inconnue'} [${a.Title || 'Avancement'}] ${a.Reason || ''}`)
    ];

    const blob = new Blob([lines.join('\n')], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `Fiche_RH_${employe.Title?.replace(/\s+/g, '_')}.txt`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className={styles.detailOverlay} onClick={onClose}>
      <div className={styles.detailModal} onClick={(e) => e.stopPropagation()}>
        
        {/* Header Banner */}
        <div className={styles.detailBanner}>
          <button className={styles.detailCloseBtn} onClick={onClose}>
            <X size={16} />
          </button>
        </div>

        {/* Body */}
        <div className={styles.detailBody}>
          {/* Profile Row */}
          <div className={styles.detailProfile}>
            <div className={styles.detailAvatar}>
              <div>{employe.Title?.charAt(0)}</div>
            </div>
            <div style={{ paddingBottom: '4px', minWidth: 0 }}>
              <h2 style={{ margin: 0, fontSize: '18px', fontWeight: 800, color: '#111827' }}>{employe.Title}</h2>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '3px', flexWrap: 'wrap' }}>
                <span style={{ fontSize: '12px', color: '#6b7280', display: 'flex', alignItems: 'center', gap: '3px' }}>
                  <Mail size={11} /> {employe.Email}
                </span>
                <span style={{ backgroundColor: '#f0fdf4', color: '#166534', padding: '2px 8px', borderRadius: '20px', fontSize: '10px', fontWeight: 700 }}>
                  Actif
                </span>
              </div>
            </div>
          </div>

          {/* Two-column grid (responsive via CSS) */}
          <div className={styles.detailGrid}>
            {/* Left Column: Compétences & Historique */}
            <div>
              <SectionTitle icon={<Target size={16} color="#F5A623" />}>Matrice de Compétences</SectionTitle>
              {loading ? (
                 <div style={{ padding: '16px', color: '#6b7280', fontSize: '13px' }}>Chargement...</div>
              ) : competences.length === 0 ? (
                <div style={{ padding: '16px', color: '#9ca3af', fontStyle: 'italic', fontSize: '13px' }}>Aucune compétence enregistrée.</div>
              ) : (
                <div style={{ display: 'grid', gap: '14px', marginBottom: '24px' }}>
                  {competences.map((comp) => (
                    <div key={comp.Id}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '5px' }}>
                        <span style={{ fontWeight: 600, color: '#374151', fontSize: '13px' }}>{comp.Nom}</span>
                        <span style={{ fontWeight: 800, color: '#F5A623', fontSize: '13px' }}>{comp.Niveau}/10</span>
                      </div>
                      <div style={{ width: '100%', height: '6px', backgroundColor: '#f3f4f6', borderRadius: '3px', overflow: 'hidden' }}>
                        <div style={{ width: `${comp.Niveau * 10}%`, height: '100%', backgroundColor: '#F5A623', borderRadius: '3px' }} />
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '3px' }}>
                        <span style={{ fontSize: '10px', color: '#9ca3af', textTransform: 'uppercase' }}>{comp.Categorie}</span>
                        <span style={{ fontSize: '10px', color: '#9ca3af' }}>{comp.DateAcquisition ? new Date(comp.DateAcquisition).toLocaleDateString() : ''}</span>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              <SectionTitle icon={<TrendingUp size={16} color="#F5A623" />}>Historique d'Avancement</SectionTitle>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                {avancements.length === 0 ? (
                  <div style={{ padding: '16px', color: '#9ca3af', fontStyle: 'italic', fontSize: '13px' }}>Aucun historique disponible.</div>
                ) : (
                  avancements.map((av) => (
                    <div key={av.Id} style={{ display: 'flex', gap: '12px' }}>
                      <div style={{ width: '2px', backgroundColor: '#e5e7eb', position: 'relative' }}>
                        <div style={{ position: 'absolute', top: '0', left: '-3px', width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#1e1b4b' }}></div>
                      </div>
                      <div style={{ paddingBottom: '10px' }}>
                        <div style={{ fontSize: '11px', fontWeight: 700, color: '#1e1b4b', textTransform: 'uppercase' }}>{av.AdvancementDate ? new Date(av.AdvancementDate).toLocaleDateString('fr-FR') : 'Date inconnue'} — {av.Title || 'Avancement'}</div>
                        <p style={{ margin: '3px 0 0 0', fontSize: '13px', color: '#4b5563', lineHeight: 1.4 }}>{av.Reason || ''}</p>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>

            {/* Right Column: Infos & Stats */}
            <div>
              <div className={styles.detailInfoCard}>
                <h4>Informations RH</h4>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                  <InfoRow icon={<MapPin size={14} />} label="Département" value={employe.Departement} />
                  <InfoRow icon={<Briefcase size={14} />} label="Poste Actuel" value={employe.Poste} />
                  <InfoRow icon={<Calendar size={14} />} label="Date d'entrée" value={employe.StartDate ? new Date(employe.StartDate).toLocaleDateString('fr-FR') : 'Non renseignée'} />
                </div>
              </div>

              <div className={styles.detailMetrics}>
                <div className={styles.detailMetricCard}>
                  <div className={styles.metricIcon}><BookOpen color="#1e1b4b" size={18} /></div>
                  <div>
                    <div className={styles.metricLabel}>Parcours</div>
                    <div className={styles.metricValue}>{employe.formationsSuivies || 0} Modules</div>
                  </div>
                </div>
                <div className={styles.detailMetricCard}>
                  <div className={styles.metricIcon}><BadgeCheck color="#10b981" size={18} /></div>
                  <div>
                    <div className={styles.metricLabel}>Succès</div>
                    <div className={styles.metricValue}>{employe.certifications || 0} Diplômes</div>
                  </div>
                </div>
                <div className={styles.detailMetricCard}>
                  <div className={styles.metricIcon}><Star color="#f59e0b" size={18} /></div>
                  <div>
                    <div className={styles.metricLabel}>Engagement</div>
                    <div className={styles.metricValue}>{employe.noteMoyenne ? employe.noteMoyenne.toFixed(1) : '-'} / 10</div>
                  </div>
                </div>
              </div>

              <div className={styles.detailActions}>
                <button 
                  className={styles.detailPrimaryBtn} 
                  onClick={() => alert(`Plan de formation suggéré pour ${employe.Title} en cours de génération...`)}
                >
                  <TrendingUp size={15} /> Générer Plan Individualisé
                </button>
                <button 
                  className={styles.detailSecondaryBtn} 
                  onClick={handleExportRH}
                >
                  <FileText size={15} /> Exporter la Fiche RH
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function SectionTitle({ icon, children }: { icon: React.ReactNode, children: React.ReactNode }) {
  return (
    <h3 style={{ margin: '0 0 14px 0', fontSize: '15px', fontWeight: 800, color: '#111827', display: 'flex', alignItems: 'center', gap: '8px' }}>
      {icon} {children}
    </h3>
  );
}

function InfoRow({ icon, label, value }: { icon: React.ReactNode, label: string, value: string }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
      <div style={{ color: '#9ca3af' }}>{icon}</div>
      <div>
        <div style={{ fontSize: '10px', color: '#9ca3af', textTransform: 'uppercase', fontWeight: 700 }}>{label}</div>
        <div style={{ fontSize: '13px', color: '#374151', fontWeight: 600 }}>{value}</div>
      </div>
    </div>
  );
}
