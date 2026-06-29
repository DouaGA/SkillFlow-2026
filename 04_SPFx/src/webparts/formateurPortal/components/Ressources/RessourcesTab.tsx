import * as React from 'react';
import { useState, useEffect } from 'react';
import { 
  FileText, 
  Video, 
  Trash2, 
  Loader2, 
  UploadCloud,
  FileSearch,
  RefreshCw,
  Archive as FileArchive,
  ArrowLeft
} from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';
import { PnPService } from '../../../../shared/services/PnPService';
import styles from './RessourcesTab.module.scss';

interface IRessource {
  Id: number;
  Title: string;
  Category: 'PDF' | 'Video' | 'Quiz' | 'Document' | 'Link' | 'Media' | 'Evaluation' | 'Archive';
  FileUrl: string;
  Description: string;
  Status: string;
}

export default function RessourcesTab({ context }: { context: any }): JSX.Element {
   const [ressources, setRessources] = useState<IRessource[]>([]);
   const [loading, setLoading] = useState(true);
   const [uploading, setUploading] = useState(false);
   const { popView } = usePortalFlow();
   const [title, setTitle] = useState('');
   const [description, setDescription] = useState('');
   const [type, setType] = useState('PDF');
   const [categorie, setCategorie] = useState('Document');

   const [selectedFile, setSelectedFile] = useState<File | null>(null);
   const [isDragActive, setIsDragActive] = useState(false);
   const fileInputRef = React.useRef<HTMLInputElement>(null);

   const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
      if (e.target.files && e.target.files[0]) {
         const file = e.target.files[0];
         setSelectedFile(file);
         setTitle(file.name);
         
         const ext = file.name.split('.').pop()?.toLowerCase();
         if (ext === 'pdf') {
            setType('PDF');
            setCategorie('Document');
         } else if (['mp4', 'mov', 'avi', 'mkv'].indexOf(ext || '') > -1) {
            setType('Vidéo');
            setCategorie('Media');
         } else if (['pptx', 'ppt'].indexOf(ext || '') > -1) {
            setType('PPTX');
            setCategorie('Document');
         } else if (['zip', 'rar', 'tar', 'gz'].indexOf(ext || '') > -1) {
            setType('Archive');
            setCategorie('Archive');
         } else {
            setType('PDF');
            setCategorie('Document');
         }
      }
   };

   const handleDrag = (e: React.DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      if (e.type === "dragenter" || e.type === "dragover") {
         setIsDragActive(true);
      } else if (e.type === "dragleave") {
         setIsDragActive(false);
      }
   };

   const handleDrop = (e: React.DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      setIsDragActive(false);

      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
         const file = e.dataTransfer.files[0];
         setSelectedFile(file);
         setTitle(file.name);
         
         const ext = file.name.split('.').pop()?.toLowerCase();
         if (ext === 'pdf') {
            setType('PDF');
            setCategorie('Document');
         } else if (['mp4', 'mov', 'avi', 'mkv'].indexOf(ext || '') > -1) {
            setType('Vidéo');
            setCategorie('Media');
         } else if (['pptx', 'ppt'].indexOf(ext || '') > -1) {
            setType('PPTX');
            setCategorie('Document');
         } else if (['zip', 'rar', 'tar', 'gz'].indexOf(ext || '') > -1) {
            setType('Archive');
            setCategorie('Archive');
         } else {
            setType('PDF');
            setCategorie('Document');
         }
      }
   };

   const triggerFileInput = () => {
      fileInputRef.current?.click();
   };

   const loadRessources = async () => {
      try {
         setLoading(true);
         await PnPService.createListIfNotExists('Ressources', 'Matériels et ressources pédagogiques');
         
         // Verification and creation of missing columns
         const existingFields = await PnPService.getListFields('Ressources');
         
         const columnsToAdd = [
           { name: 'Category', type: 'choice', options: ['PDF', 'Video', 'Quiz', 'Document', 'Link', 'Media', 'Evaluation', 'Archive'] },
           { name: 'Description', type: 'multiline' },
           { name: 'Status', type: 'text' },
           { name: 'FileUrl', type: 'text' }
         ];

         for (const col of columnsToAdd) {
           if (existingFields.indexOf(col.name) === -1) {
             console.log(`🔧 [Ressources] Creating missing field: ${col.name}`);
             await PnPService.addFieldToList('Ressources', col.name, col.type, false, col.options);
           }
         }
         
         const data = await PnPService.queryList('Ressources', {
            select: ['Id', 'Title', 'Category', 'Description', 'Status', 'FileUrl'],
            orderBy: 'Created',
            ascending: false
         });
         setRessources(data as IRessource[]);
      } catch (err: any) {
         console.error('❌ Error loading ressources:', err.message || err);
      } finally {
         setLoading(false);
      }
   };

   useEffect(() => {
      void loadRessources();
   }, [context]);

   const handleUpload = async () => {
      if (!selectedFile) {
         alert('Veuillez sélectionner un fichier à uploader.');
         return;
      }
      if (!title.trim()) {
         alert('Veuillez renseigner le titre du document.');
         return;
      }
      
      setUploading(true);
      try {
         // 1. Upload file to SharePoint library 'RessourcesDocuments'
         const libraryName = 'RessourcesDocuments';
         await PnPService.createListIfNotExists(libraryName, 'Bibliothèque pour les supports pédagogiques', 101);
         
         console.log(`📤 Uploading file "${selectedFile.name}" to SharePoint...`);
         const relativeUrl = await PnPService.uploadFile(libraryName, selectedFile.name, selectedFile);
         
         // Construct full absolute URL
         const siteUrl = context.pageContext.web.absoluteUrl;
         const fileUrl = relativeUrl.startsWith('http') 
            ? relativeUrl 
            : (siteUrl.replace(/\/$/, '') + relativeUrl);
         
         // 2. Create list item in the 'Ressources' list
         await PnPService.createListItem('Ressources', {
            Title: title,
            Category: categorie,
            ResourceType: type,
            Description: description || `Support de formation : ${title}`,
            FileUrl: fileUrl
         });

         setTitle('');
         setDescription('');
         setSelectedFile(null);
         await loadRessources();
         alert('Support publié et disponible avec succès !');
      } catch (err: any) {
         console.error('Upload Error:', err);
         alert(`Erreur lors de l'upload du support: ${err.message || err}`);
      } finally {
         setUploading(false);
      }
   };

   const handleDelete = async (id: number) => {
      if(!window.confirm('Voulez-vous vraiment supprimer cette ressource ?')) return;
      try {
         await PnPService.deleteListItem('Ressources', id);
         await loadRessources();
      } catch (err) {
         console.error('Erreur suppression:', err);
         alert('Erreur lors de la suppression');
      }
   };

   const getIconForType = (resCategory: string) => {
      const t = (resCategory || '').toLowerCase();
      if (t.includes('vid') || t.includes('media')) return <Video size={24} color="#4318FF" />;
      if (t.includes('archive') || t.includes('zip')) return <FileArchive size={24} color="#F5A623" />;
      return <FileText size={24} color="#05CD99" />;
   };

   if (loading && ressources.length === 0) {
      return (
         <div className={styles.loader}>
            <Loader2 className={styles.spin} size={40} />
            <p style={{ marginTop: '16px', fontWeight: 600, color: '#1B2559' }}>Chargement de l'espace documentaire...</p>
         </div>
      );
   }

   return (
      <div className={styles.ressourcesWrapper}>
         <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '24px', gridColumn: '1 / -1' }}>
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

         <div className={styles.uploadCard}>
            <h3>Ajouter un Support</h3>
            
            <div 
               className={`${styles.dropzone} ${isDragActive ? styles.dragActive : ''} ${selectedFile ? styles.hasFile : ''}`}
               onDragEnter={handleDrag}
               onDragLeave={handleDrag}
               onDragOver={handleDrag}
               onDrop={handleDrop}
               onClick={triggerFileInput}
            >
               <input 
                  ref={fileInputRef}
                  type="file" 
                  style={{ display: 'none' }} 
                  onChange={handleFileChange}
               />
               {selectedFile ? (
                  <div className={styles.selectedFileContainer} onClick={(e) => e.stopPropagation()}>
                     <FileText size={40} className={styles.dropIcon} color="#05CD99" />
                     <div className={styles.dropText}>
                        <span style={{ fontWeight: 800, color: '#05CD99' }}>{selectedFile.name}</span><br/>
                        {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB • Fichier sélectionné
                     </div>
                     <span style={{ fontSize: '11px', color: '#707EAE', textDecoration: 'underline', cursor: 'pointer' }} onClick={triggerFileInput}>
                        Changer de fichier
                     </span>
                  </div>
               ) : (
                  <>
                     <UploadCloud size={40} className={styles.dropIcon} />
                     <div className={styles.dropText}>
                        <span>Glissez-déposez</span> votre fichier ici<br/>
                        ou cliquez pour parcourir (Max 50MB)
                     </div>
                  </>
               )}
            </div>

            <div className={styles.formGroup}>
               <label>Titre du Référentiel</label>
               <input 
                  type="text" 
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Ex: Support_Cours_Avancé.pdf" 
               />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
               <div className={styles.formGroup}>
                  <label>Format</label>
                  <select value={type} onChange={(e) => setType(e.target.value)}>
                     <option>PDF</option>
                     <option>Vidéo</option>
                     <option>PPTX</option>
                     <option>Archive</option>
                  </select>
               </div>
               <div className={styles.formGroup}>
                  <label>Catégorie</label>
                  <select value={categorie} onChange={(e) => setCategorie(e.target.value)}>
                     <option>Document</option>
                     <option>Media</option>
                     <option>Evaluation</option>
                     <option>Archive</option>
                  </select>
               </div>
            </div>

            <div className={styles.formGroup}>
               <label>Description (Optionnel)</label>
               <textarea 
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Notes importantes sur cette ressource..."
               />
            </div>

            <div className={styles.btnGroup}>
               <button className={styles.cancelBtn} onClick={() => {setTitle(''); setDescription(''); setSelectedFile(null);}}>
                  Annuler
               </button>
               <button className={styles.submitBtn} onClick={handleUpload} disabled={uploading}>
                  {uploading ? <Loader2 className={styles.spin} size={18} style={{marginRight: '8px'}} /> : null}
                  {uploading ? 'Upload...' : 'Publier le Support'}
               </button>
            </div>
         </div>

         <div className={styles.listCard}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
               <h3 style={{ marginBottom: 0 }}>Référentiel des Sessions</h3>
               <button 
                  onClick={loadRessources}
                  className={styles.refreshBtn}
                  style={{ background: 'none', border: 'none', color: '#707EAE', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '6px', fontWeight: 600, outline: 'none' }}
               >
                  {loading ? <Loader2 className={styles.spin} size={16} /> : <RefreshCw size={16} />} Actualiser
               </button>
            </div>

            <div className={styles.resourceList}>
               {ressources.map(res => (
                  <div key={res.Id} className={styles.resourceItem}>
                     <div className={styles.typeIcon}>
                        {getIconForType(res.Category)}
                     </div>
                     <div className={styles.itemMain}>
                        {res.FileUrl ? (
                           <a 
                              href={res.FileUrl} 
                              target="_blank" 
                              rel="noopener noreferrer" 
                              className={styles.itemTitle}
                              style={{ textDecoration: 'none', color: '#1B2559', display: 'inline-flex', alignItems: 'center', gap: '6px' }}
                              onMouseEnter={(e) => e.currentTarget.style.color = '#4318FF'}
                              onMouseLeave={(e) => e.currentTarget.style.color = '#1B2559'}
                           >
                              {res.Title} 🔗
                           </a>
                        ) : (
                           <div className={styles.itemTitle}>{res.Title}</div>
                        )}
                        <div className={styles.itemMeta}>
                           {res.Category} {res.Description ? ` • ${res.Description.substring(0, 40)}...` : ''}
                        </div>
                     </div>
                     <div className={`${styles.itemStatus} ${res.Status === 'Validé' ? styles.validated : styles.revision}`}>
                        {res.Status}
                     </div>
                     <button 
                        onClick={() => handleDelete(res.Id)} 
                        style={{ background: 'none', border: 'none', color: '#EE5D50', cursor: 'pointer', padding: '4px' }}
                        title="Supprimer"
                     >
                        <Trash2 size={16} />
                     </button>
                  </div>
               ))}
               
               {ressources.length === 0 && !loading && (
                  <div style={{ padding: '60px 40px', textAlign: 'center', color: '#A3AED0', fontWeight: 600 }}>
                     <FileSearch size={48} style={{ opacity: 0.1, marginBottom: '16px' }} />
                     <div>Aucun support publié pour le moment.</div>
                  </div>
               )}
            </div>
         </div>

      </div>
   );
}

