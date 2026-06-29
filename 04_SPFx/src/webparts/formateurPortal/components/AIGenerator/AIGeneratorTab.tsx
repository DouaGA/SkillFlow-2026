import * as React from 'react';
import { Sparkles, ExternalLink, ArrowLeft, Loader2 } from 'lucide-react';
import { usePortalFlow } from '../../../../shared/context/PortalFlowContext';

export default function AIGeneratorTab(): JSX.Element {
  // URL embeddable directe (sous-domaine .hf.space) — ne PAS utiliser huggingface.co/spaces/
  // car HF bloque l'embedding via X-Frame-Options sur le domaine principal
  const hfEmbedUrl = "https://dgalai-skillflow.hf.space";
  // URL de navigation (pour "Ouvrir en plein écran")
  const hfPageUrl = "https://huggingface.co/spaces/DGalai/skillflow";

  const { popView } = usePortalFlow();
  const [status, setStatus] = React.useState<string>('');

  React.useEffect(() => {
    console.log('🎧 [AIGeneratorTab] Message listener INSTALLED on window');

    const handleMessage = async (event: MessageEvent) => {
      // Debug: log all incoming messages (except React DevTools noise)
      if (event.data && typeof event.data === 'object' && event.data.type && !String(event.data.type).startsWith('webpack')) {
        console.log('📨 [AIGeneratorTab] Message reçu:', event.data.type, 'origin:', event.origin);
      }

      if (event.data && event.data.type === 'SKILLFLOW_UPLOAD_RESOURCE') {
        const { fileName, fileContentBase64, category, subject, description } = event.data;
        console.log("📥 [AIGeneratorTab] Reçu demande d'archivage SharePoint pour :", fileName, '| category:', category, '| base64 length:', fileContentBase64?.length);
        setStatus(`Archivage automatique de "${fileName}" sur SharePoint...`);
        
        try {
          // Validate base64 data
          if (!fileContentBase64 || fileContentBase64.length === 0) {
            throw new Error('Données base64 vides — le fichier ne peut pas être archivé.');
          }

          // Convert base64 to ArrayBuffer
          const binaryString = window.atob(fileContentBase64);
          const len = binaryString.length;
          const bytes = new Uint8Array(len);
          for (let i = 0; i < len; i++) {
            bytes[i] = binaryString.charCodeAt(i);
          }
          const arrayBuffer = bytes.buffer;
          console.log("📦 [AIGeneratorTab] ArrayBuffer créé:", arrayBuffer.byteLength, "bytes");

          // S'assurer que la bibliothèque de documents existe
          const libraryName = 'RessourcesDocuments';
          const { PnPService } = await import('../../../../shared/services/PnPService');
          
          console.log("📚 [AIGeneratorTab] Vérification/création de la bibliothèque:", libraryName);
          await PnPService.createListIfNotExists(libraryName, 'Bibliothèque de documents pour les ressources pédagogiques', 101);

          // Téléverser le fichier dans la bibliothèque
          console.log("⬆️ [AIGeneratorTab] Upload du fichier:", fileName);
          const fileUrl = await PnPService.uploadFileToLibrary(
            libraryName,
            fileName,
            arrayBuffer
          );
          console.log("✅ [AIGeneratorTab] Fichier uploadé, URL:", fileUrl);

          // Créer l'élément de liste dans la liste "Ressources"
          await PnPService.createListItem('Ressources', {
            Title: fileName.replace(/\.[^/.]+$/, "").replace(/_/g, " "),
            Category: category === 'Archive' ? 'Archive' : (category === 'PDF' ? 'PDF' : (category || 'Document')),
            ResourceType: category === 'Archive' ? 'PPTX' : (category || 'PDF'),
            Description: description || `Support de formation IA sur le thème "${subject}". Généré via l'interface IA.`,
            Status: 'Validé',
            FileUrl: fileUrl
          });
          
          console.log("✅ [AIGeneratorTab] Archivage réussi !");
          setStatus(`✓ "${fileName}" archivé avec succès dans le Référentiel des Sessions !`);
          setTimeout(() => setStatus(''), 5000);
        } catch (error: any) {
          console.error("❌ [AIGeneratorTab] Erreur lors de l'archivage :", error);
          setStatus(`⚠️ Échec de l'archivage automatique : ${error.message || error}`);
          setTimeout(() => setStatus(''), 7000);
        }
      }
    };

    window.addEventListener('message', handleMessage);
    return () => {
      console.log('🔇 [AIGeneratorTab] Message listener REMOVED from window');
      window.removeEventListener('message', handleMessage);
    };
  }, []);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      {/* Bouton Retour */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', justifyContent: 'space-between' }}>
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

         {status && (
           <div style={{
             display: 'flex',
             alignItems: 'center',
             gap: '8px',
             background: status.startsWith('✓') ? '#E6FFFA' : status.startsWith('⚠️') ? '#FFF5F5' : '#FFFBF2',
             border: `1px solid ${status.startsWith('✓') ? '#319795' : status.startsWith('⚠️') ? '#E53E3E' : '#FFE8B5'}`,
             color: status.startsWith('✓') ? '#234E52' : status.startsWith('⚠️') ? '#9B2C2C' : '#B7791F',
             padding: '8px 16px',
             borderRadius: '12px',
             fontSize: '13px',
             fontWeight: 700,
             boxShadow: '0 4px 12px rgba(0,0,0,0.05)',
             transition: 'all 0.3s ease'
           }}>
             {!status.startsWith('✓') && !status.startsWith('⚠️') && <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} />}
             <span>{status}</span>
           </div>
         )}
      </div>

      {/* Conteneur iframe */}
      <div style={{ 
        display: 'flex', 
        flexDirection: 'column', 
        height: 'calc(100vh - 240px)', 
        background: '#fff', 
        borderRadius: '24px', 
        overflow: 'hidden',
        boxShadow: '0 10px 40px rgba(0,0,0,0.05)',
        animation: 'fadeIn 0.5s ease-out',
        border: '1px solid rgba(67, 24, 255, 0.1)'
      }}>
        {/* Mini Header Interne */}
        <div style={{ 
          padding: '16px 24px', 
          background: 'linear-gradient(90deg, #4318FF 0%, #7048FF 100%)',
          color: 'white',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <Sparkles size={20} />
            <span style={{ fontWeight: 700, fontSize: '16px' }}>Moteur de Génération Pédagogique IA</span>
          </div>
          <a 
            href={hfPageUrl} 
            target="_blank" 
            rel="noopener noreferrer"
            style={{ 
              color: 'white', 
              textDecoration: 'none', 
              fontSize: '12px', 
              display: 'flex', 
              alignItems: 'center', 
              gap: '6px',
              opacity: 0.8
            }}
          >
            Ouvrir en plein écran <ExternalLink size={14} />
          </a>
        </div>

        {/* L'iframe Hugging Face — utilise le sous-domaine .hf.space embeddable */}
        <iframe
          src={hfEmbedUrl}
          style={{
            width: '100%',
            height: '100%',
            border: 'none',
          }}
          title="SkillFlow AI Engine"
          allow="accelerometer; ambient-light-sensor; camera; encrypted-media; geolocation; gyroscope; hid; microphone; midi; payment; usb; vr; xr-spatial-tracking"
          sandbox="allow-forms allow-modals allow-popups allow-popups-to-escape-sandbox allow-same-origin allow-scripts allow-downloads"
        />
      </div>
    </div>
  );
}
