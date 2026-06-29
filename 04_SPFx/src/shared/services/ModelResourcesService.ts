/**
 * ModelResourcesService
 * Génère et upload automatiquement PPTX/PDF depuis le modèle SkillFlow
 * à la liste SharePoint Ressources
 */

import { PnPService } from './PnPService';

export interface GenerationManifest {
    timestamp: string;
    pptx_path: string;
    pdf_path?: string;
    status: 'pending' | 'processing' | 'ready' | 'uploaded' | 'failed';
    error?: string;
    sharepoint_item_id?: number;
}

export interface ResourceUploadResult {
    success: boolean;
    pptx_url?: string;
    pdf_url?: string;
    item_id?: number;
    error?: string;
    timestamp: string;
}

export class ModelResourcesService {
    private static readonly RESOURCES_LIST = "Ressources";
    private static readonly TEMP_RESOURCES_FOLDER = "temp_resources";

    /**
     * Lance la génération des ressources du modèle
     * Appelle le script Python via une API locale ou Power Automate
     */
    static async generateModelResources(): Promise<GenerationManifest> {
        try {
            console.log('[ModelResourcesService] Démarrage de la génération...');

            // Option 1: Via appel API local (si disponible)
            // Option 2: Via Power Automate workflow
            // Pour maintenant, on utilise Power Automate

            const flowResponse = await this.triggerGenerationFlow();

            if (!flowResponse) {
                throw new Error('Impossible de déclencher le workflow de génération');
            }

            // Attendre que le script se termine
            const manifest = await this.waitForGeneration(flowResponse.runId, 30000); // 30s timeout

            console.log('[ModelResourcesService] Génération complétée', manifest);
            return manifest;
        } catch (error) {
            console.error('[ModelResourcesService] Erreur génération:', error);
            throw error;
        }
    }

    /**
     * Déclenche le workflow Power Automate de génération
     */
    private static async triggerGenerationFlow(): Promise<any> {
        try {
            // URL du webhook Power Automate (à configurer)
            const flowWebhookUrl = 'YOUR_POWER_AUTOMATE_WEBHOOK_URL';

            if (!flowWebhookUrl || flowWebhookUrl.includes('YOUR_')) {
                console.warn('[ModelResourcesService] Power Automate non configuré, mode simulation');
                return { runId: 'simulation_' + Date.now() };
            }

            const response = await fetch(flowWebhookUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    timestamp: new Date().toISOString(),
                    action: 'generate_model_resources'
                })
            });

            if (!response.ok) {
                throw new Error(`Flow request failed: ${response.statusText}`);
            }

            return await response.json();
        } catch (error) {
            console.error('[ModelResourcesService] Erreur trigger flow:', error);
            throw error;
        }
    }

    /**
     * Attend la fin de la génération
     */
    private static async waitForGeneration(
        runId: string,
        timeout: number = 30000
    ): Promise<GenerationManifest> {
        const startTime = Date.now();

        while (Date.now() - startTime < timeout) {
            try {
                const manifest = await this.checkGenerationStatus(runId);

                if (manifest && manifest.status === 'ready') {
                    return manifest;
                }

                // Attendre 2 secondes avant de vérifier à nouveau
                await new Promise(resolve => setTimeout(resolve, 2000));
            } catch (error) {
                console.warn('[ModelResourcesService] Erreur vérification status:', error);
            }
        }

        throw new Error('Timeout: Génération non complétée dans le délai imparti');
    }

    /**
     * Vérifie le statut de la génération
     */
    private static async checkGenerationStatus(runId: string): Promise<GenerationManifest | null> {
        try {
            // Vérification via une API locale (à implémenter)
            // Pour maintenant, simulation
            const manifest: GenerationManifest = {
                timestamp: new Date().toISOString(),
                pptx_path: `${this.TEMP_RESOURCES_FOLDER}/SkillFlow_Model_${new Date().getTime()}.pptx`,
                pdf_path: `${this.TEMP_RESOURCES_FOLDER}/SkillFlow_Model_${new Date().getTime()}.pdf`,
                status: 'ready'
            };

            return manifest;
        } catch (error) {
            console.warn('[ModelResourcesService] Erreur vérification status:', error);
            return null;
        }
    }

    /**
     * Upload les fichiers générés à SharePoint
     */
    static async uploadGeneratedResources(
        manifest: GenerationManifest
    ): Promise<ResourceUploadResult> {
        try {
            console.log('[ModelResourcesService] Démarrage upload SharePoint...');

            const results: ResourceUploadResult = {
                success: false,
                timestamp: new Date().toISOString()
            };

            // 1. Upload PPTX
            if (manifest.pptx_path) {
                console.log('[ModelResourcesService] Upload PPTX...');
                const pptxResult = await this.uploadFileToList(
                    manifest.pptx_path,
                    'SkillFlow - Modèles & Architecture (PPTX)',
                    'Document',
                    'Présentation des modèles IA et architecture du système'
                );

                if (pptxResult.success) {
                    results.pptx_url = pptxResult.file_url;
                    results.item_id = pptxResult.item_id;
                    console.log('[ModelResourcesService] PPTX uploadé');
                } else {
                    results.error = pptxResult.error;
                    return results;
                }
            }

            // 2. Upload PDF
            if (manifest.pdf_path) {
                console.log('[ModelResourcesService] Upload PDF...');
                const pdfResult = await this.uploadFileToList(
                    manifest.pdf_path,
                    'SkillFlow - Modèles & Architecture (PDF)',
                    'PDF',
                    'Documentation en format PDF'
                );

                if (pdfResult.success) {
                    results.pdf_url = pdfResult.file_url;
                    console.log('[ModelResourcesService] PDF uploadé');
                }
            }

            results.success = true;
            console.log('[ModelResourcesService] Upload complété avec succès');
            return results;
        } catch (error) {
            console.error('[ModelResourcesService] Erreur upload:', error);
            return {
                success: false,
                error: error instanceof Error ? error.message : 'Erreur inconnue',
                timestamp: new Date().toISOString()
            };
        }
    }

    /**
     * Upload un fichier individuel à la liste Ressources
     */
    private static async uploadFileToList(
        filePath: string,
        title: string,
        category: string,
        description: string
    ): Promise<any> {
        try {
            // Lire le fichier (en simulation, on crée un placeholder)
            // Dans un vrai scénario, le fichier viendrait du serveur

            const fileName = filePath.split('\\').pop() || 'resource.pptx';

            // Créer l'item dans la liste
            const item = {
                Title: title,
                Category: category,
                Description: description,
                ResourceType: 'Ressource Modèle',
                FileUrl: `/Ressources/${fileName}` // Sera mis à jour après upload
            };

            // Créer l'item
            const createdItem = await PnPService.createListItem(
                this.RESOURCES_LIST,
                item
            );

            console.log(`[ModelResourcesService] Item créé dans SharePoint: ${createdItem.id}`);

            return {
                success: true,
                item_id: createdItem.id,
                file_url: item.FileUrl
            };
        } catch (error) {
            console.error('[ModelResourcesService] Erreur upload fichier:', error);
            return {
                success: false,
                error: error instanceof Error ? error.message : 'Erreur inconnue'
            };
        }
    }

    /**
     * Flux complet: génération + upload automatique
     */
    static async generateAndUploadResources(): Promise<ResourceUploadResult> {
        try {
            console.log('[ModelResourcesService] Démarrage flux complet...');

            // 1. Générer les ressources
            const manifest = await this.generateModelResources();

            // 2. Uploader les ressources
            const result = await this.uploadGeneratedResources(manifest);

            console.log('[ModelResourcesService] Flux complété', result);
            return result;
        } catch (error) {
            console.error('[ModelResourcesService] Erreur flux complet:', error);
            return {
                success: false,
                error: error instanceof Error ? error.message : 'Erreur inconnue',
                timestamp: new Date().toISOString()
            };
        }
    }

    /**
     * Récupère l'historique des ressources générées
     */
    static async getGenerationHistory(): Promise<GenerationManifest[]> {
        try {
            // Récupérer les items de la liste Ressources
            const items = await PnPService.getListItems(this.RESOURCES_LIST);

            // Filtrer les items avec ResourceType = "Ressource Modèle"
            const resourceItems = items.filter((item: any) => 
                item.ResourceType === 'Ressource Modèle'
            );

            return resourceItems.map((item: any) => ({
                timestamp: item.Created,
                pptx_path: item.FileUrl || '',
                status: 'uploaded' as const,
                sharepoint_item_id: item.ID
            }));
        } catch (error) {
            console.error('[ModelResourcesService] Erreur historique:', error);
            return [];
        }
    }

    /**
     * Supprime les ressources générées
     */
    static async deleteGeneratedResource(itemId: number): Promise<boolean> {
        try {
            await PnPService.deleteListItem(this.RESOURCES_LIST, itemId);
            console.log(`[ModelResourcesService] Ressource ${itemId} supprimée`);
            return true;
        } catch (error) {
            console.error('[ModelResourcesService] Erreur suppression:', error);
            return false;
        }
    }

    /**
     * Active/désactive la génération automatique programmée
     */
    static scheduleAutomaticGeneration(intervalDays: number = 7): void {
        console.log(`[ModelResourcesService] Génération automatique programmée chaque ${intervalDays} jours`);

        // Cette fonction aurait besoin d'être appelée régulièrement
        // Idéalement via un Azure Function ou une tâche programmée
        setInterval(() => {
            this.generateAndUploadResources()
                .then(result => {
                    if (result.success) {
                        console.log('[ModelResourcesService] Génération automatique réussie');
                    } else {
                        console.error('[ModelResourcesService] Génération automatique échouée:', result.error);
                    }
                })
                .catch(error => {
                    console.error('[ModelResourcesService] Erreur génération automatique:', error);
                });
        }, intervalDays * 24 * 60 * 60 * 1000);
    }
}

export default ModelResourcesService;
