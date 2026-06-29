/**
 * ModelResourcesGenerator Component
 * Composant UI pour générer et uploader les ressources du modèle
 */

import React, { useState } from 'react';
import { Zap, Download, CheckCircle, AlertCircle, Loader } from 'lucide-react';
import ModelResourcesService, { ResourceUploadResult } from '../../../../shared/services/ModelResourcesService';
import styles from './ModelResourcesGenerator.module.scss';

interface ModelResourcesGeneratorProps {
    onGenerationComplete?: (result: ResourceUploadResult) => void;
    onError?: (error: string) => void;
    compact?: boolean; // Mode compact pour affichage dans Settings
}

export const ModelResourcesGenerator: React.FC<ModelResourcesGeneratorProps> = ({
    onGenerationComplete,
    onError,
    compact = false
}) => {
    const [isLoading, setIsLoading] = useState(false);
    const [progress, setProgress] = useState<string>('');
    const [lastResult, setLastResult] = useState<ResourceUploadResult | null>(null);
    const [error, setError] = useState<string | null>(null);

    const handleGenerateAndUpload = async () => {
        try {
            setIsLoading(true);
            setError(null);
            setProgress('Initialisation...');

            // Étape 1: Génération
            setProgress('📊 Génération des ressources du modèle...');
            console.log('[UI] Lancement de la génération');

            // Étape 2: Upload
            setProgress('📤 Upload à SharePoint...');
            const result = await ModelResourcesService.generateAndUploadResources();

            setIsLoading(false);

            if (result.success) {
                setProgress('');
                setLastResult(result);
                console.log('[UI] Génération réussie:', result);

                onGenerationComplete?.(result);
            } else {
                const errorMsg = result.error || 'Erreur inconnue';
                setError(errorMsg);
                console.error('[UI] Génération échouée:', errorMsg);

                onError?.(errorMsg);
            }
        } catch (err) {
            setIsLoading(false);
            const errorMsg = err instanceof Error ? err.message : 'Erreur inconnue';
            setError(errorMsg);
            console.error('[UI] Erreur:', err);

            onError?.(errorMsg);
        }
    };

    if (compact) {
        // Mode compact pour Settings
        return (
            <div className={styles.compactContainer}>
                <div className={styles.compactHeader}>
                    <Zap size={20} />
                    <h4>Générer Ressources du Modèle</h4>
                </div>
                <p className={styles.description}>
                    Crée automatiquement les slides PPTX et PDF du modèle SkillFlow et les enregistre
                    dans la liste Ressources SharePoint.
                </p>

                <button
                    onClick={handleGenerateAndUpload}
                    disabled={isLoading}
                    className={styles.generateButton}
                >
                    {isLoading ? (
                        <>
                            <Loader size={16} className={styles.spinning} />
                            {progress || 'Génération en cours...'}
                        </>
                    ) : lastResult?.success ? (
                        <>
                            <CheckCircle size={16} />
                            Ressources générées ✓
                        </>
                    ) : (
                        <>
                            <Zap size={16} />
                            Générer maintenant
                        </>
                    )}
                </button>

                {error && (
                    <div className={styles.errorBox}>
                        <AlertCircle size={16} />
                        <span>{error}</span>
                    </div>
                )}

                {lastResult?.success && (
                    <div className={styles.successBox}>
                        <CheckCircle size={16} />
                        <div className={styles.successContent}>
                            <strong>Génération réussie !</strong>
                            {lastResult.pptx_url && (
                                <div>📄 PPTX: {lastResult.pptx_url}</div>
                            )}
                            {lastResult.pdf_url && (
                                <div>📄 PDF: {lastResult.pdf_url}</div>
                            )}
                            <div className={styles.timestamp}>
                                {new Date(lastResult.timestamp).toLocaleString('fr-FR')}
                            </div>
                        </div>
                    </div>
                )}
            </div>
        );
    }

    // Mode complet pour page dédiée
    return (
        <div className={styles.fullContainer}>
            <div className={styles.header}>
                <Zap size={32} className={styles.icon} />
                <h2>Générateur de Ressources</h2>
                <p>Crée automatiquement PPTX et PDF depuis le modèle SkillFlow</p>
            </div>

            <div className={styles.section}>
                <h3>📋 Résumé du Process</h3>
                <ol className={styles.processList}>
                    <li>
                        <span className={styles.step}>1</span>
                        <strong>Génération</strong> - Analyse le modèle et crée les slides
                    </li>
                    <li>
                        <span className={styles.step}>2</span>
                        <strong>Conversion PDF</strong> - Génère la version PDF
                    </li>
                    <li>
                        <span className={styles.step}>3</span>
                        <strong>Upload SharePoint</strong> - Enregistre les fichiers dans Ressources
                    </li>
                </ol>
            </div>

            <div className={styles.section}>
                <h3>⚙️ Configuration</h3>
                <div className={styles.configBox}>
                    <p>
                        <strong>Source du modèle:</strong>
                        <code>skillflow_clean_v3/skillflow_clean/models</code>
                    </p>
                    <p>
                        <strong>Destination:</strong>
                        <code>SharePoint &gt; Ressources list</code>
                    </p>
                    <p>
                        <strong>Format:</strong>
                        <span className={styles.badge}>PPTX</span>
                        <span className={styles.badge}>PDF</span>
                    </p>
                </div>
            </div>

            <div className={styles.section}>
                <button
                    onClick={handleGenerateAndUpload}
                    disabled={isLoading}
                    className={styles.primaryButton}
                >
                    {isLoading ? (
                        <>
                            <Loader size={20} className={styles.spinning} />
                            {progress || 'En cours...'}
                        </>
                    ) : (
                        <>
                            <Zap size={20} />
                            Lancer la génération
                        </>
                    )}
                </button>
            </div>

            {progress && (
                <div className={styles.progressSection}>
                    <div className={styles.progressItem}>
                        <Loader size={16} className={styles.spinning} />
                        <span>{progress}</span>
                    </div>
                </div>
            )}

            {error && (
                <div className={styles.errorSection}>
                    <AlertCircle size={20} />
                    <div>
                        <strong>Erreur</strong>
                        <p>{error}</p>
                    </div>
                </div>
            )}

            {lastResult && (
                <div
                    className={`${styles.resultSection} ${
                        lastResult.success ? styles.success : styles.failed
                    }`}
                >
                    {lastResult.success ? (
                        <>
                            <CheckCircle size={24} />
                            <div>
                                <h4>Génération réussie ! ✓</h4>
                                {lastResult.pptx_url && (
                                    <div className={styles.fileLink}>
                                        <Download size={16} />
                                        <span>{lastResult.pptx_url}</span>
                                    </div>
                                )}
                                {lastResult.pdf_url && (
                                    <div className={styles.fileLink}>
                                        <Download size={16} />
                                        <span>{lastResult.pdf_url}</span>
                                    </div>
                                )}
                                <div className={styles.meta}>
                                    ID SharePoint: {lastResult.item_id} •{' '}
                                    {new Date(lastResult.timestamp).toLocaleString('fr-FR')}
                                </div>
                            </div>
                        </>
                    ) : (
                        <>
                            <AlertCircle size={24} />
                            <div>
                                <h4>Génération échouée</h4>
                                <p>{lastResult.error}</p>
                            </div>
                        </>
                    )}
                </div>
            )}
        </div>
    );
};

export default ModelResourcesGenerator;
