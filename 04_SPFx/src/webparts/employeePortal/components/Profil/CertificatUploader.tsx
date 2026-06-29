import * as React from 'react';
import { useState } from 'react';
import { ICertificatUploaderProps } from './ICertificatUploaderProps';
import { Upload, X, Search, Check, AlertCircle } from 'lucide-react';
import { SharePointContext } from '../../../../shared/context/SharePointContext';
import { CertificatService } from '../../../../shared/services/CertificatService';
import { PnPService } from '../../../../shared/services/PnPService';
import styles from './Profil.module.scss';
import { EmployeService } from '../../../../shared/services/EmployeService';
import { OcrService } from '../../../../shared/services/OcrService';

export default function CertificatUploader({ onClose, onUploadSuccess, mode = 'cert', employeListId }: ICertificatUploaderProps): JSX.Element {
  const { userProfile } = React.useContext(SharePointContext);
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState<boolean>(false);
  const [analyzing, setAnalyzing] = useState<boolean>(false);
  const [analysisResult, setAnalysisResult] = useState<any | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>): void => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setAnalysisResult(null);
      setError(null);
    }
  };

  const handleAnalyse = async (): Promise<void> => {
    if (!file) return;
    
    setAnalyzing(true);
    setError(null);
    
    try {
      console.log('🚀 Démarrage de l\'analyse IA (Tesseract.js dans le navigateur)...');
      
      // Appel direct à OcrService — pas besoin de serveur Python !
      const result = await OcrService.analyser(file);
      
      if (result.success) {
        const info = result.informations;
        const typeDoc = result.type_document;
        
        console.log(`✅ Document détecté : ${typeDoc}`, info);

        if (typeDoc === 'certificat') {
          setAnalysisResult({
            titre: info.formation || info.Title || file.name,
            organisme: info.organisme || 'Organisme non détecté',
            date: info.date_obtention || info.date || new Date().toLocaleDateString('fr-FR'),
            type: 'certificat'
          });
        } else if (typeDoc === 'cv') {
          setAnalysisResult({
            titre: `Analyse CV: ${info.nom || ''} ${info.prenom || ''}`.trim(),
            organisme: info.titre || 'Profil Professionnel',
            competences: info.competences || [],
            type: 'cv',
            linkedin: info.linkedin || '',
            profilResume: info.profil || '',
            telephone: info.telephone || '',
            experiences: Array.isArray(info.experiences) ? info.experiences.join('\n') : info.experiences || '',
            formations: Array.isArray(info.formations) ? info.formations.join('\n') : info.formations || '',
            projets: Array.isArray(info.projets) ? info.projets.join('\n') : info.projets || '',
            langues: Array.isArray(info.langues) ? info.langues.join('\n') : info.langues || ''
          });
        } else {
          setAnalysisResult({
            titre: file.name,
            organisme: 'Document non reconnu',
            type: 'autre'
          });
        }
      } else {
        throw new Error(result.erreur || 'L\'analyse a échoué');
      }

    } catch (err) {
      console.error('❌ Erreur OCR:', err);
      setError(`⚠️ Erreur d'analyse IA. Veuillez réessayer.`);
      
      // Fallback manuel
      setAnalysisResult({
        titre: file.name.replace(/\.[^/.]+$/, "").replace(/_/g, " "),
        organisme: 'À préciser',
        date: new Date().toLocaleDateString('fr-FR'),
        type: 'manuel'
      });
    } finally {
      setAnalyzing(false);
    }
  };


  const handleUpload = async (): Promise<void> => {
    if (!file || !userProfile?.Id) return;
    
    setUploading(true);
    try {
      const extractedSkills = analysisResult?.competences || [];
      
      console.log(`📤 Uploading file: ${file.name}...`);
      const isCV = mode === 'cv' || analysisResult?.type === 'cv';
      const sanitizedName = isCV ? `CV_${userProfile.Title.replace(/ /g, '_')}_${file.name}` : file.name.replace(/[~"#%&*:<>?/\\{|} ]/g, "_");
      const fileUrl = await PnPService.uploadFile('Documents', sanitizedName, file);
      
      if (isCV) {
        // SCÉNARIO CV : On met à jour le profil (y compris les infos texte) ET on injecte les compétences
        const extraData = {
          LinkedIn: analysisResult?.linkedin,
          ProfilResume: analysisResult?.profilResume,
          Phone: analysisResult?.telephone,
          Experiences: analysisResult?.experiences,
          Formations: analysisResult?.formations,
          Projets: analysisResult?.projets,
          Langues: analysisResult?.langues
        };
        
        await EmployeService.updateEmployeCV(employeListId, fileUrl, extraData);
        
        if (extractedSkills.length > 0) {
           console.log("🧬 Injection des compétences du CV...");
           await EmployeService.saveEmployeeSkills(employeListId, extractedSkills);
        }
        
        console.log("✅ CV et compétences mis à jour avec succès");
      } else {
        // SCÉNARIO CERTIFICAT : On enregistre dans la liste des certifications
        await CertificatService.submitCertificatForValidation(
          employeListId,
          userProfile.Title,
          userProfile.Email,
          analysisResult?.titre || file.name,
          analysisResult?.organisme || 'Inconnu',
          analysisResult?.date || new Date().toISOString(),
          fileUrl,
          extractedSkills
        );
        console.log("✅ Certification envoyée pour validation");
      }

      console.log('✅ Enregistré avec succès');
      onUploadSuccess(file);
      onClose();
    } catch (err) {
      console.error('❌ Erreur upload:', err);
      setError('Erreur lors de l\'enregistrement dans SharePoint.');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className={styles.modalOverlay} onClick={onClose}>
      <div className={styles.modalContent} onClick={(e) => e.stopPropagation()}>
        <div className={styles['modalHeader']}>
          <h2>{mode === 'cv' ? 'Mettre à jour mon CV' : 'Ajouter une Certification'}</h2>
          <button onClick={onClose} className={styles.closeBtn}><X size={20} /></button>
        </div>
        
        <div className={styles['modalBody']}>
          {!analysisResult ? (
            <div className={styles['uploadZone']}>
              <div className={styles.uploadIcon}>
                <Upload size={40} />
              </div>
              <h3>Sélectionnez votre {mode === 'cv' ? 'CV' : 'certificat'}</h3>
              <p>Formats acceptés: PDF, JPG, PNG (Max 10Mo)</p>
              
              <input 
                type="file" 
                id="fileUpload" 
                className={styles['fileInput']} 
                onChange={handleFileChange}
                accept=".pdf,.jpg,.jpeg,.png"
                style={{ display: 'none' }}
              />
              <label htmlFor="fileUpload" className={styles['fileLabel']}>
                {file ? file.name : 'Choisir un fichier'}
              </label>

              {file && (
                <div className={styles['actionButtons']}>
                  {mode === 'cert' ? (
                    <button 
                      onClick={handleAnalyse} 
                      className={styles.analyseBtn}
                      disabled={analyzing}
                    >
                      {analyzing ? 'Analyse en cours...' : 'Analyser avec l\'IA'}
                    </button>
                  ) : (
                    <button 
                      onClick={handleUpload} 
                      className={styles['submitBtn']}
                      disabled={uploading}
                    >
                      {uploading ? 'Upload en cours...' : 'Mettre à jour le CV'}
                    </button>
                  )}
                </div>
              )}
            </div>
          ) : (
          <div className={styles.analysisCard}>
            <div className={styles.analysisHeader}>
              <Check size={20} color="#059669" />
              <span>Analyse SmartFlow (IA) terminée</span>
            </div>
            
            <div className={styles.analysisData}>
              <div className={styles.dataField}>
                <label>Titre / Poste détecté</label>
                <input 
                  type="text" 
                  value={analysisResult.titre || ''} 
                  onChange={(e) => setAnalysisResult({...analysisResult, titre: e.target.value})}
                />
              </div>

              {analysisResult.type === 'cv' ? (
                <div className={styles.dataField}>
                  <label>Compétences extraites ({analysisResult.competences?.length || 0})</label>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '8px' }}>
                    {analysisResult.competences?.map((skill: string, i: number) => (
                      <span key={i} style={{ 
                        background: '#e0e7ff', 
                        color: '#4318FF', 
                        padding: '4px 10px', 
                        borderRadius: '12px', 
                        fontSize: '11px', 
                        fontWeight: 600,
                        border: '1px solid #c7d2fe'
                      }}>
                        {skill}
                      </span>
                    ))}
                  </div>
                </div>
              ) : (
                <>
                  <div className={styles.dataField}>
                    <label>Organisme / École</label>
                    <input 
                      type="text" 
                      value={analysisResult.organisme || ''} 
                      onChange={(e) => setAnalysisResult({...analysisResult, organisme: e.target.value})}
                    />
                  </div>
                  <div className={styles.dataField}>
                    <label>Date d'obtention</label>
                    <input 
                      type="text" 
                      value={analysisResult.date || ''} 
                      onChange={(e) => setAnalysisResult({...analysisResult, date: e.target.value})}
                    />
                  </div>
                </>
              )}

              {/* Affichage des autres blocs extraits pour le CV */}
              {analysisResult.type === 'cv' && (
                <div style={{ marginTop: '16px', display: 'flex', flexDirection: 'column', gap: '12px' }}>
                  {analysisResult.experiences && (
                    <div className={styles.dataField}>
                      <label>Expériences ({analysisResult.experiences.split('\n').length})</label>
                      <textarea 
                        value={analysisResult.experiences} 
                        onChange={(e) => setAnalysisResult({...analysisResult, experiences: e.target.value})}
                        rows={3}
                        style={{ width: '100%', borderRadius: '8px', border: '1px solid #E2E8F0', padding: '8px', fontSize: '12px' }}
                      />
                    </div>
                  )}
                  {analysisResult.formations && (
                    <div className={styles.dataField}>
                      <label>Formations ({analysisResult.formations.split('\n').length})</label>
                      <textarea 
                        value={analysisResult.formations} 
                        onChange={(e) => setAnalysisResult({...analysisResult, formations: e.target.value})}
                        rows={2}
                        style={{ width: '100%', borderRadius: '8px', border: '1px solid #E2E8F0', padding: '8px', fontSize: '12px' }}
                      />
                    </div>
                  )}
                  {analysisResult.langues && (
                    <div className={styles.dataField}>
                      <label>Langues</label>
                      <input 
                        type="text"
                        value={analysisResult.langues.replace(/\n/g, ', ')} 
                        onChange={(e) => setAnalysisResult({...analysisResult, langues: e.target.value})}
                        style={{ width: '100%', borderRadius: '8px', border: '1px solid #E2E8F0', padding: '8px', fontSize: '12px' }}
                      />
                    </div>
                  )}
                </div>
              )}
            </div>
            
            <button className={styles.resetBtn} onClick={() => { setFile(null); setAnalysisResult(null); }}>
              Changer de fichier
            </button>
          </div>
        )}
      </div>

        {error && (
          <div className={styles.errorBanner}>
            <AlertCircle size={16} />
            <span>{error}</span>
          </div>
        )}

        {file && !analysisResult && !analyzing && (
          <button 
            className={styles.analyseBtn} 
            onClick={handleAnalyse}
            style={{ width: '100%', marginTop: '16px' }}
          >
            <Search size={18} /> Lancer l'analyse intelligente (OCR)
          </button>
        )}

        {analyzing && (
          <div className={styles.analyzingState}>
            <div className={styles.spinnerSmall}></div>
            <span>Extraction des données par l'IA en cours...</span>
          </div>
        )}

        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px', marginTop: '24px', borderTop: '1px solid #f1f5f9', paddingTop: '20px' }}>
          <button onClick={onClose} className={styles.btnSecondary}>Annuler</button>
          <button
            onClick={handleUpload}
            disabled={!file || uploading || analyzing}
            className={styles.btnVibrant}
            style={{ opacity: file && !uploading && !analyzing ? 1 : 0.5 }}
          >
            {uploading ? 'Enregistrement...' : 'Confirmer et Ajouter'}
          </button>
        </div>
      </div>
    </div>
  );
}
