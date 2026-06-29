import * as React from 'react';
import { useState } from 'react';
import { DemandeService } from '../../../../shared/services/DemandeService';
import EmptyState from '../../../../shared/components/EmptyState/EmptyState';
import { StatsCard } from '../../../../shared/components/StatsCard/StatsCard';
import { useDemandesData } from './hooks/useDemandesData';
import { calculateStats, filterDemandes, getStatusColor, getStatusLabel, isWithin24Hours } from './utils/demandeUtils';
import { MailOpen, ClipboardList, Clock, CheckCircle, XCircle, Eye, Trash2, Pencil, Save, X, RotateCcw } from 'lucide-react';
import styles from './MesDemandesNew.module.scss';

const getPriorityClass = (priority?: string): string => {
  if (!priority) return 'normal';
  const lower = priority.toLowerCase();
  if (lower === 'basse') return 'basse';
  if (lower === 'haute') return 'haute';
  return 'normal';
};

// ─── Formulaire d'édition ────────────────────────────────────────────────────
interface IEditForm {
  Justification: string;
  DateSouhaitee: string;
  Priorite: string;
}

export default function MesDemandesNew(): JSX.Element {
  const { demandes, loading, error, refresh } = useDemandesData();
  const [filterStatus, setFilterStatus] = useState<string>('Tous');
  const [viewDemand, setViewDemand] = useState<any | null>(null);
  const [editDemand, setEditDemand] = useState<any | null>(null);
  const [editForm, setEditForm] = useState<IEditForm>({ Justification: '', DateSouhaitee: '', Priorite: 'Normale' });
  const [saving, setSaving] = useState(false);

  // ─── Annuler une demande ────────────────────────────────────────────────────
  const handleCancelDemande = async (demandeId: number) => {
    if (!window.confirm('Êtes-vous sûr de vouloir annuler cette demande ?')) return;
    const result = await DemandeService.cancelDemande(demandeId);
    if (result.success) {
      alert('✓ ' + result.message);
      refresh();
    } else {
      alert('⚠️ ' + result.message);
    }
  };

  // ─── Supprimer définitivement une demande ────────────────────────────────────
  const handleDeleteDemande = async (demandeId: number) => {
    if (!window.confirm('Êtes-vous sûr de vouloir supprimer définitivement cette demande ? Cette action est irréversible.')) return;
    try {
      const result = await DemandeService.deleteDemande(demandeId);
      if (result.success) {
        alert('✓ ' + result.message);
        refresh();
      } else {
        alert('⚠️ ' + result.message);
      }
    } catch (err) {
      alert('⚠️ Erreur lors de la suppression');
      console.error(err);
    }
  };

  // ─── Ouvrir la modal d'édition ───────────────────────────────────────────────
  const openEdit = (demande: any) => {
    setEditDemand(demande);
    setEditForm({
      Justification: demande.Justification || '',
      DateSouhaitee: demande.DateSouhaitee
        ? new Date(demande.DateSouhaitee).toISOString().split('T')[0]
        : '',
      Priorite: demande.Priorite || 'Normale'
    });
  };

  // ─── Sauvegarder les modifications ─────────────────────────────────────────
  const handleSaveEdit = async () => {
    if (!editDemand?.Id) return;
    setSaving(true);
    try {
      await DemandeService.updateDemande(editDemand.Id, {
        Justification: editForm.Justification,
        DateSouhaitee: editForm.DateSouhaitee || undefined,
        Priorite: editForm.Priorite
      });
      alert('✓ Demande mise à jour avec succès');
      setEditDemand(null);
      refresh();
    } catch (err) {
      alert('⚠️ Erreur lors de la mise à jour');
      console.error(err);
    } finally {
      setSaving(false);
    }
  };

  const stats = calculateStats(demandes || []);
  const filteredDemandes = filterDemandes(demandes || [], filterStatus);

  const safeStats = {
    total: Number(stats.total) || 0,
    pending: Number(stats.pending) || 0,
    approved: Number(stats.approved) || 0,
    rejected: Number(stats.rejected) || 0
  };

  return (
    <div className={styles.mesDemandes}>

      {/* ── Statistiques ──────────────────────────────────────────────────── */}
      <div className={styles.statsGrid}>
        <StatsCard icon={<ClipboardList size={24} />} title="Total" value={safeStats.total} color="navy" />
        <StatsCard icon={<Clock size={24} />} title="En attente" value={safeStats.pending} color="gold" />
        <StatsCard icon={<CheckCircle size={24} />} title="Approuvées" value={safeStats.approved} color="success" />
        <StatsCard icon={<XCircle size={24} />} title="Rejetées" value={safeStats.rejected} color="danger" />
      </div>

      {/* ── Filtres & Refresh ────────────────────────────────────────────── */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px', flexWrap: 'wrap', gap: '16px' }}>
        <div className={styles.filters}>
          <span className={styles.filterLabel}>Filtrer par statut :</span>
          <div className={styles.filterButtons}>
            {['Tous', 'En attente', 'Approuvée', 'Rejetée', 'Annulée'].map(status => (
              <button
                key={status}
                className={`${styles.filterBtn} ${filterStatus === status ? styles.active : ''}`}
                onClick={() => setFilterStatus(status)}
              >
                {status}
              </button>
            ))}
          </div>
        </div>

        <button 
          onClick={refresh}
          className={(styles as any).refreshActionBtn}
          disabled={loading}
          style={{
            display: 'flex', alignItems: 'center', gap: '8px', padding: '8px 16px',
            background: 'white', border: '1px solid #e2e8f0', borderRadius: '10px',
            color: '#1B2559', fontSize: '13px', fontWeight: 700, cursor: 'pointer',
            boxShadow: '0 1px 2px rgba(0,0,0,0.05)'
          }}
        >
          <RotateCcw size={16} className={loading ? (styles as any).spinning : ''} />
          {loading ? 'Synchronisation...' : 'Actualiser'}
        </button>
      </div>

      {/* ── Bandeau explicatif pour l'onglet En attente ─────────────────── */}
      {filterStatus === 'En attente' && (
        <div style={{
          background: 'linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%)',
          border: '1px solid #f0c040',
          borderRadius: '12px',
          padding: '12px 18px',
          marginBottom: '16px',
          display: 'flex',
          alignItems: 'center',
          gap: '10px',
          color: '#856404',
          fontSize: '13px',
          fontWeight: 600
        }}>
          <Clock size={16} />
          <span>
            Les demandes récentes (moins de 24h) peuvent être <strong>modifiées ✏️</strong>. Vous pouvez <strong>annuler 🗑️</strong> vos demandes à tout moment tant qu'elles ne sont pas validées par le manager.
          </span>
        </div>
      )}

      {/* ── Bandeau explicatif pour l'onglet Annulée ─────────────────────── */}
      {filterStatus === 'Annulée' && (
        <div style={{
          background: 'linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%)',
          border: '1px solid #cbd5e1',
          borderRadius: '12px',
          padding: '12px 18px',
          marginBottom: '16px',
          display: 'flex',
          alignItems: 'center',
          gap: '10px',
          color: '#475569',
          fontSize: '13px',
          fontWeight: 600
        }}>
          <Trash2 size={16} />
          <span>
            Cet onglet regroupe vos demandes annulées. Vous pouvez les supprimer définitivement 🗑️ de votre historique.
          </span>
        </div>
      )}

      {/* ── Tableau ───────────────────────────────────────────────────────── */}
      {error ? (
        <div className={styles.error}>{error}</div>
      ) : filteredDemandes.length === 0 && !loading ? (
        <EmptyState
          icon={<MailOpen size={48} />}
          title="Aucune demande trouvée"
          description="Vous n'avez pas encore de demandes dans cette vue."
        />
      ) : (
        <div className={styles.table}>
          <table>
            <thead>
              <tr>
                <th>Formation</th>
                <th>Date soumission</th>
                <th>Priorité</th>
                <th>Statut</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredDemandes.map((demande: any) => {
                if (!demande || !demande.Id) return null;
                const canEdit = demande.Status === 'Soumise' && isWithin24Hours(demande.DateSoumission || '');
                const canCancel = demande.Status === 'Soumise';
                const canDeletePermanently = demande.Status === 'Annulee' || demande.Status === 'Rejetee';
                return (
                  <tr key={demande.Id}>
                    <td className={styles.formation}>{demande.FormationTitre || demande.Title || '-'}</td>
                    <td>{demande.DateSoumission ? new Date(demande.DateSoumission).toLocaleDateString('fr-FR') : '-'}</td>
                    <td>
                      <span className={`${styles.priority} ${styles[getPriorityClass(demande.Priorite) as keyof typeof styles]}`}>
                        {demande.Priorite || '-'}
                      </span>
                    </td>
                    <td>
                      <span className={`${styles.status} ${styles[getStatusColor(demande.Status) as keyof typeof styles]}`}>
                        {getStatusLabel(demande.Status)}
                      </span>
                    </td>
                    <td className={styles.actions}>
                      {/* Bouton Voir détail */}
                      <button
                        className={styles.viewBtn}
                        type="button"
                        onClick={() => setViewDemand(demande)}
                        title="Voir les détails et le suivi"
                      >
                        <Eye size={18} />
                      </button>

                      {/* Bouton Modifier — uniquement si Soumise < 24h */}
                      {canEdit && (
                        <button
                          className={styles.editBtn}
                          type="button"
                          onClick={() => openEdit(demande)}
                          title="Modifier la demande (< 24h)"
                          style={{
                            background: 'linear-gradient(135deg, #667eea, #764ba2)',
                            color: '#fff',
                            border: 'none',
                            borderRadius: '8px',
                            padding: '6px 10px',
                            cursor: 'pointer',
                            marginLeft: '6px'
                          }}
                        >
                          <Pencil size={16} />
                        </button>
                      )}

                      {/* Bouton Annuler — uniquement si Soumise (En attente) */}
                      {canCancel && (
                        <button
                          className={styles.deleteBtn}
                          type="button"
                          onClick={() => handleCancelDemande(demande.Id)}
                          title="Annuler la demande"
                        >
                          <Trash2 size={18} />
                        </button>
                      )}

                      {/* Bouton Supprimer définitivement — uniquement si Annulée ou Rejetée */}
                      {canDeletePermanently && (
                        <button
                          className={styles.deleteBtn}
                          type="button"
                          onClick={() => handleDeleteDemande(demande.Id)}
                          title="Supprimer définitivement"
                          style={{
                            background: 'linear-gradient(135deg, #ff4d4d, #cc0000)',
                            color: '#fff',
                            border: 'none',
                            borderRadius: '8px',
                            padding: '6px 10px',
                            cursor: 'pointer',
                            marginLeft: '6px'
                          }}
                        >
                          <Trash2 size={18} />
                        </button>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {/* ══════ MODAL : VOIR DÉTAIL & WORKFLOW ══════════════════════════════ */}
      {viewDemand && (
        <div className={styles.modalOverlay} onClick={() => setViewDemand(null)}>
          <div className={styles.modalContent} onClick={e => e.stopPropagation()}>
            <div className={styles.modalHeader}>
              <h3>Détails de la demande #{viewDemand.Id}</h3>
              <button className={styles.closeBtn} onClick={() => setViewDemand(null)}>×</button>
            </div>

            <div className={styles.detailGrid}>
              <div className={styles.detailItem}>
                <label>Formation</label>
                <div className={styles.val}>{viewDemand.FormationTitre || viewDemand.Title || '-'}</div>
              </div>
              <div className={styles.detailItem}>
                <label>Date souhaitée</label>
                <div className={styles.val}>{viewDemand.DateSouhaitee ? new Date(viewDemand.DateSouhaitee).toLocaleDateString('fr-FR') : '-'}</div>
              </div>
              <div className={styles.detailItem}>
                <label>Priorité</label>
                <div className={styles.val}>{viewDemand.Priorite || '-'}</div>
              </div>
              <div className={styles.detailItem}>
                <label>Département</label>
                <div className={styles.val}>{viewDemand.Departement || '-'}</div>
              </div>
              <div className={styles.detailItemFull}>
                <label>Justification</label>
                <div className={styles.val}>{viewDemand.Justification || 'Aucune justification'}</div>
              </div>
              {viewDemand.CommentaireManager && (
                <div className={styles.detailItemFull}>
                  <label>Commentaire Manager</label>
                  <div className={styles.val}>{viewDemand.CommentaireManager}</div>
                </div>
              )}
              {viewDemand.CommentaireRH && (
                <div className={styles.detailItemFull}>
                  <label>Commentaire RH</label>
                  <div className={styles.val}>{viewDemand.CommentaireRH}</div>
                </div>
              )}
            </div>

            {/* STEPPER WORKFLOW */}
            <div className={styles.workflowSection}>
              <h4>Suivi du Workflow</h4>
              <div className={styles.stepper}>
                {/* Step 1: Soumission */}
                <div className={`${styles.step} ${styles.completed}`}>
                  <div className={styles.stepCircle}><CheckCircle size={16} /></div>
                  <div className={styles.stepLabel}>Soumission</div>
                </div>

                <div className={`${styles.connector} ${viewDemand.Status !== 'Soumise' ? styles.completedLink : ''}`} />

                {/* Step 2: Manager */}
                <div className={`${styles.step} ${viewDemand.Status === 'Rejetee' ? styles.rejetee :
                    viewDemand.Status !== 'Soumise' ? styles.completed : styles.active
                  }`}>
                  <div className={styles.stepCircle}>
                    {viewDemand.Status === 'Soumise' ? <Clock size={16} /> :
                      viewDemand.Status === 'Rejetee' ? <XCircle size={16} /> :
                        <CheckCircle size={16} />}
                  </div>
                  <div className={styles.stepLabel}>Validation Manager</div>
                </div>

                <div className={`${styles.connector} ${['Acceptee', 'Approuvee_RH', 'Approuvee_Manager'].includes(viewDemand.Status) ? styles.completedLink : ''}`} />

                {/* Step 3: RH */}
                <div className={`${styles.step} ${viewDemand.Status === 'Rejetee' ? styles.rejetee :
                    viewDemand.Status === 'Acceptee' || viewDemand.Status === 'Approuvee_RH' ? styles.completed :
                      viewDemand.Status === 'Approuvee_Manager' ? styles.active : ''
                  }`}>
                  <div className={styles.stepCircle}>
                    {(viewDemand.Status === 'Acceptee' || viewDemand.Status === 'Approuvee_RH') ? <CheckCircle size={16} /> :
                      viewDemand.Status === 'Rejetee' ? <XCircle size={16} /> :
                        <Clock size={16} />}
                  </div>
                  <div className={styles.stepLabel}>Validation RH</div>
                </div>
              </div>

              {/* Message si validée */}
              {(viewDemand.Status === 'Acceptee' || viewDemand.Status === 'Approuvee_RH') && (
                <div className={styles.rejectionNotice} style={{ background: '#e6fff6', borderLeft: '4px solid #05CD99', color: '#047857' }}>
                  <CheckCircle size={16} />
                  <span>Demande validée par la RH. {viewDemand.CommentaireRH ? `Commentaire : ${viewDemand.CommentaireRH}` : ''}</span>
                </div>
              )}

              {/* Message si rejetée */}
              {viewDemand.Status === 'Rejetee' && (
                <div className={styles.rejectionNotice}>
                  <XCircle size={16} />
                  <span>
                    Demande refusée. 
                    {viewDemand.RejectionReason ? (
                      <> <br /><strong>Motif :</strong> {viewDemand.RejectionReason}</>
                    ) : (
                      <> Motif : {viewDemand.CommentaireRH || viewDemand.CommentaireManager || 'Non spécifié'}</>
                    )}
                  </span>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ══════ MODAL : MODIFIER LA DEMANDE (< 24h) ═════════════════════════ */}
      {editDemand && (
        <div className={styles.modalOverlay} onClick={() => setEditDemand(null)}>
          <div className={styles.modalContent} onClick={e => e.stopPropagation()} style={{ maxWidth: '520px' }}>
            <div className={styles.modalHeader}>
              <h3>✏️ Modifier la demande #{editDemand.Id}</h3>
              <button className={styles.closeBtn} onClick={() => setEditDemand(null)}>×</button>
            </div>

            <div style={{ padding: '4px 0 16px', color: '#856404', fontSize: '13px', fontWeight: 600, display: 'flex', alignItems: 'center', gap: 8 }}>
              <Clock size={14} />
              Modification possible uniquement dans les 24h suivant la soumission.
            </div>

            {/* Champ : Formation (lecture seule) */}
            <div style={{ marginBottom: 16 }}>
              <label style={labelStyle}>Formation</label>
              <div style={{ ...inputStyle, background: '#f0f0f0', color: '#888' }}>
                {editDemand.FormationTitre || editDemand.Title || '-'}
              </div>
            </div>

            {/* Champ : Date souhaitée */}
            <div style={{ marginBottom: 16 }}>
              <label style={labelStyle}>Date souhaitée</label>
              <input
                type="date"
                value={editForm.DateSouhaitee}
                onChange={e => setEditForm({ ...editForm, DateSouhaitee: e.target.value })}
                style={inputStyle}
              />
            </div>

            {/* Champ : Priorité */}
            <div style={{ marginBottom: 16 }}>
              <label style={labelStyle}>Priorité</label>
              <select
                value={editForm.Priorite}
                onChange={e => setEditForm({ ...editForm, Priorite: e.target.value })}
                style={inputStyle}
              >
                <option value="Basse">Basse</option>
                <option value="Normale">Normale</option>
                <option value="Haute">Haute</option>
                <option value="Critique">Critique</option>
              </select>
            </div>

            {/* Champ : Justification */}
            <div style={{ marginBottom: 20 }}>
              <label style={labelStyle}>Justification</label>
              <textarea
                value={editForm.Justification}
                onChange={e => setEditForm({ ...editForm, Justification: e.target.value })}
                rows={4}
                style={{ ...inputStyle, resize: 'vertical' }}
                placeholder="Précisez votre justification..."
              />
            </div>

            {/* Boutons */}
            <div style={{ display: 'flex', gap: 12, justifyContent: 'flex-end' }}>
              <button
                type="button"
                onClick={() => setEditDemand(null)}
                style={{ padding: '10px 20px', borderRadius: 10, border: '1px solid #ddd', background: '#fff', cursor: 'pointer', fontWeight: 600, display: 'flex', alignItems: 'center', gap: 6 }}
              >
                <X size={16} /> Annuler
              </button>
              <button
                type="button"
                onClick={handleSaveEdit}
                disabled={saving}
                style={{ padding: '10px 20px', borderRadius: 10, border: 'none', background: 'linear-gradient(135deg, #667eea, #764ba2)', color: '#fff', cursor: saving ? 'wait' : 'pointer', fontWeight: 700, display: 'flex', alignItems: 'center', gap: 6 }}
              >
                <Save size={16} /> {saving ? 'Enregistrement...' : 'Enregistrer'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

const labelStyle: React.CSSProperties = {
  display: 'block',
  fontSize: '12px',
  fontWeight: 700,
  color: '#475569',
  marginBottom: 6,
  textTransform: 'uppercase',
  letterSpacing: '0.04em'
};

const inputStyle: React.CSSProperties = {
  width: '100%',
  padding: '10px 14px',
  borderRadius: 10,
  border: '1px solid #e0e5f2',
  fontSize: '14px',
  outline: 'none',
  background: '#f8fafc',
  color: '#1e293b',
  boxSizing: 'border-box',
  fontFamily: 'inherit'
};
