import * as React from 'react';
import { useState } from 'react';
import { Sparkles, FileDown, Presentation, Loader2 } from 'lucide-react';
import { AiCourseService } from '../../../../shared/services/AiCourseService';
import { PnPService } from '../../../../shared/services/PnPService';
import { getResourcesForSubject, ICuratedResource } from '../../../../shared/data/CuratedResources';

import styles from './RessourcesTab.module.scss';

export const AiGeneratorModule: React.FC<{ onGenerated: () => void }> = ({ onGenerated }) => {

    const [loading, setLoading] = useState(false);
    const [subject, setSubject] = useState('');
    const [status, setStatus] = useState('');
    const [plan, setPlan] = useState<string[]>([]);
    const [fullCourse, setFullCourse] = useState<any>(null);

    const handleGetPlan = async () => {
        if (!subject.trim()) return;
        setLoading(true);
        setStatus('Analyse neurale du sujet...');
        try {
            const result = await AiCourseService.callOrchestrator('plan', { subject });
            if (result.success) {
                setPlan(result.plan || []);
                setStatus('Plan généré. Prêt pour la rédaction complète.');
            }
        } catch (err) {
            setStatus('Erreur de connexion.');
        } finally {
            setLoading(false);
        }
    };

    const handleGenerate = async (type: 'pdf' | 'pptx' | 'preview') => {
        setLoading(true);
        setStatus(type === 'preview' ? 'Rédaction du contenu détaillé...' : 'Préparation du téléchargement...');

        try {
            if (type === 'preview') {
                const course = await AiCourseService.generateFullCourse(subject);
                setFullCourse(course);
                setStatus('Cours prêt !');
            } else {
                const action = type === 'pdf' ? 'full_pdf' : 'full_pptx';
                const result = await AiCourseService.callOrchestrator(action, { subject });
                if (result.success) {
                    const mime = result.contentType || (type === 'pdf' ? 'application/pdf' : 'application/vnd.openxmlformats-officedocument.presentationml.presentation');
                    
                    // 1. Télécharger localement le fichier (toujours réussi)
                    AiCourseService.downloadBase64File(result.base64, result.fileName, mime);
                    
                    // 2. Archiver sur SharePoint (avec try/catch pour ne pas bloquer le download)
                    try {
                        setStatus('Archivage du document sur SharePoint...');
                        
                        // Convertir le base64 en ArrayBuffer
                        const binaryString = window.atob(result.base64);
                        const len = binaryString.length;
                        const bytes = new Uint8Array(len);
                        for (let i = 0; i < len; i++) {
                            bytes[i] = binaryString.charCodeAt(i);
                        }
                        const arrayBuffer = bytes.buffer;

                        // S'assurer que la bibliothèque de documents existe
                        const libraryName = 'RessourcesDocuments';
                        await PnPService.createListIfNotExists(libraryName, 'Bibliothèque de documents pour les ressources pédagogiques', 101);

                        // Téléverser le fichier dans la bibliothèque
                        const fileUrl = await PnPService.uploadFileToLibrary(
                            libraryName,
                            result.fileName,
                            arrayBuffer
                        );

                        // Créer l'élément de liste dans la liste "Ressources"
                        await PnPService.createListItem('Ressources', {
                            Title: result.fileName.replace(/\.[^/.]+$/, "").replace(/_/g, " "),
                            Category: type === 'pdf' ? 'PDF' : 'Archive',
                            ResourceType: type === 'pdf' ? 'PDF' : 'PPTX',
                            Description: `Support de formation IA sur le thème "${subject}". Généré automatiquement par l'IA SkillFlow.`,
                            Status: 'Validé',
                            FileUrl: fileUrl
                        });

                        // 3. Auto-enregistrer les ressources pédagogiques fiables dans SharePoint
                        setStatus('Enregistrement des ressources pédagogiques...');

                        // Priorité : ressources renvoyées par l'orchestrateur, sinon catalogue local
                        let resourcesToSave: ICuratedResource[] = [];
                        if (result.resources && Array.isArray(result.resources) && result.resources.length > 0) {
                            resourcesToSave = result.resources.map((r: any) => ({
                                title: r.title || '',
                                url: r.url || '',
                                type: r.type || 'documentation'
                            }));
                        } else {
                            resourcesToSave = getResourcesForSubject(subject);
                        }

                        let savedCount = 0;
                        for (const res of resourcesToSave) {
                            try {
                                await PnPService.createListItem('Ressources', {
                                    Title: res.title,
                                    Category: 'Link',
                                    ResourceType: 'Lien',
                                    Description: `Ressource pédagogique pour "${subject}" — ${res.type}`,
                                    Status: 'Validé',
                                    FileUrl: res.url
                                });
                                savedCount++;
                                setStatus(`Ressources enregistrées : ${savedCount}/${resourcesToSave.length}`);
                            } catch (resErr) {
                                console.warn(`⚠️ Échec enregistrement ressource "${res.title}":`, resErr);
                            }
                        }

                        setStatus(`✅ Document exporté, archivé + ${savedCount} ressources enregistrées !`);
                    } catch (archiveErr) {
                        console.error('⚠️ Archivage SharePoint échoué (download local réussi):', archiveErr);
                        setStatus('⚠️ Document téléchargé localement. Archivage SharePoint échoué.');
                    }

                    onGenerated();
                }
            }
        } catch (err) {
            console.error('Error generating support:', err);
            setStatus('Erreur de génération.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className={styles.aiPremiumCard}>
            {/* MODAL DE PREVIEW DU COURS */}
            {fullCourse && (
                <div style={{ position: 'fixed', top: 0, left: 0, width: '100%', height: '100%', background: 'rgba(0,0,0,0.85)', zIndex: 9999, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '40px' }}>
                    <div style={{ background: 'white', width: '100%', maxWidth: '900px', height: '90vh', borderRadius: '32px', overflow: 'hidden', display: 'flex', flexDirection: 'column', color: '#1B2559' }}>
                        <div style={{ background: '#1B2559', padding: '24px 40px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <div>
                                <h2 style={{ color: '#F5A623', margin: 0, fontSize: '20px' }}>{fullCourse.title}</h2>
                                <p style={{ color: 'white', opacity: 0.8, margin: '4px 0 0 0', fontSize: '13px' }}>Support de formation expert — SkillFlow v3.0</p>
                            </div>
                            <button onClick={() => setFullCourse(null)} style={{ background: 'rgba(255,255,255,0.1)', border: 'none', color: 'white', padding: '10px 20px', borderRadius: '12px', cursor: 'pointer', fontWeight: 700 }}>Fermer</button>
                        </div>
                        
                        <div style={{ flex: 1, overflowY: 'auto', padding: '40px' }}>
                            <div style={{ marginBottom: '40px', borderBottom: '2px solid #F4F7FE', paddingBottom: '20px' }}>
                                <h3 style={{ color: '#1B2559', fontSize: '24px' }}>Objectifs de la formation</h3>
                                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
                                    {fullCourse.objectifs.map((obj: string, i: number) => (
                                        <div key={i} style={{ display: 'flex', gap: '10px', alignItems: 'start' }}>
                                            <div style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#F5A623', marginTop: '6px' }} />
                                            <span style={{ fontWeight: 600, fontSize: '14px' }}>{obj}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            {fullCourse.chapters.map((chap: any, i: number) => (
                                <div key={i} style={{ marginBottom: '48px' }}>
                                    <div style={{ background: '#F4F7FE', padding: '12px 24px', borderRadius: '12px', marginBottom: '20px' }}>
                                        <h3 style={{ margin: 0, color: '#1B2559', fontSize: '18px' }}>{chap.title}</h3>
                                    </div>
                                    <p style={{ lineHeight: '1.7', color: '#444', marginBottom: '20px' }}>{chap.text}</p>
                                    
                                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '30px', marginBottom: '20px' }}>
                                        <div style={{ background: '#fcfcfc', border: '1px solid #eee', padding: '20px', borderRadius: '16px' }}>
                                            <h4 style={{ color: '#F5A623', margin: '0 0 10px 0', fontSize: '13px', textTransform: 'uppercase' }}>Points clés</h4>
                                            <ul style={{ margin: 0, paddingLeft: '20px', fontSize: '13px' }}>
                                                {chap.sections.map((s: string, j: number) => <li key={j} style={{ marginBottom: '6px' }}>{s}</li>)}
                                            </ul>
                                        </div>
                                        <div style={{ background: '#FFFBF2', border: '1px solid #FFE8B5', padding: '20px', borderRadius: '16px' }}>
                                            <h4 style={{ color: '#F5A623', margin: '0 0 10px 0', fontSize: '13px', textTransform: 'uppercase' }}>Atelier Pratique</h4>
                                            <p style={{ margin: 0, fontSize: '13px', fontStyle: 'italic' }}>{chap.exercise}</p>
                                        </div>
                                    </div>

                                    {chap.code && (
                                        <pre style={{ background: '#1B2559', color: '#F5A623', padding: '20px', borderRadius: '12px', fontSize: '13px', overflowX: 'auto', fontFamily: 'monospace' }}>
                                            <code>{chap.code}</code>
                                        </pre>
                                    )}
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            )}

            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '20px' }}>
                <Sparkles size={28} color="#F5A623" />
                <h3>SkillFlow Masterclass IA</h3>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr auto', gap: '16px', marginBottom: '20px' }}>
                <input 
                    type="text" 
                    className={styles.aiInput}
                    value={subject} 
                    onChange={e => setSubject(e.target.value)}
                    placeholder="Entrez le sujet de formation (ex: Python, React...)"
                />
                <button 
                    className={styles.aiBtnGold}
                    onClick={handleGetPlan}
                    disabled={loading}
                >
                    {plan.length > 0 ? 'Régénérer' : 'Créer le Plan'}
                </button>
            </div>

            {plan.length > 0 && (
                <div className={styles.aiPlanBox}>
                    <h4>Structure de la formation</h4>
                    <ul>
                        {plan.map((item, i) => <li key={i}>{item}</li>)}
                    </ul>
                </div>
            )}

            {status && (
                <div className={styles.statusInfo}>
                    <Loader2 className={styles.spin} size={16} color="#F5A623" /> {status}
                </div>
            )}

            {plan.length > 0 && (
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '12px' }}>
                    <button 
                        className={styles.aiBtnExport}
                        style={{ background: '#F5A623', color: 'white' }}
                        onClick={() => handleGenerate('preview')} 
                        disabled={loading}
                    >
                        Visualiser le Cours
                    </button>
                    <button 
                        className={styles.aiBtnExport}
                        onClick={() => handleGenerate('pdf')} 
                        disabled={loading}
                    >
                        <FileDown size={18} /> PDF
                    </button>
                    <button 
                        className={`${styles.aiBtnExport} ${styles.secondary}`}
                        onClick={() => handleGenerate('pptx')} 
                        disabled={loading}
                    >
                        <Presentation size={18} /> Slides
                    </button>
                </div>
            )}
        </div>
    );
};
