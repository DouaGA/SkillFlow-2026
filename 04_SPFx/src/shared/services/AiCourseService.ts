import { SkillFlowBrain } from './trainer_ai_brain';
import PowerAutomateIntegrationService from './PowerAutomateIntegrationService';

export class AiCourseService {
    // ─── SKILLFLOW DESIGN SYSTEM (Porté de pdf_gen.py) ───
    public static readonly COLORS = {
        NAVY: "#1B2559",
        GOLD: "#F5A623",
        LIGHT: "#F4F7FE",
        WHITE: "#FFFFFF",
        GRAY: "#888888"
    };

    /**
     * Moteur de Génération de Contenu Riche
     */
    public static async generateFullCourse(subject: string): Promise<any> {
        console.log(`🚀 [AiCourseService] Génération complète pour : ${subject}`);
        
        try {
            const result = await PowerAutomateIntegrationService.callAICourseGen('generate', subject, "Expert", 7);
            
            if (result.success && result.data) {
                const aiData = result.data;
                return {
                    success: true,
                    title: aiData.title,
                    level: aiData.level || "Expert",
                    objectifs: aiData.chapters[0]?.objectives || ["Maîtriser les concepts clés", "Appliquer les meilleures pratiques"],
                    chapters: aiData.chapters.map((ch: any) => ({
                        title: ch.title,
                        text: ch.sections[0]?.content || "Contenu en cours de rédaction...",
                        sections: ch.key_concepts || ["Théorie", "Pratique"],
                        code: ch.sections[0]?.code || null,
                        exercise: ch.exercises && ch.exercises.length > 0 ? ch.exercises[0].statement : "Réalisez une étude de cas sur ce module."
                    })),
                    duration: aiData.days ? `${aiData.days * 4}h` : "40h",
                    generator: "SkillFlow Neural Engine v3.0 (Clean Architecture)"
                };
            }
        } catch (error) {
            console.warn("⚠️ Orchestrateur non disponible, repli sur le Brain local.");
        }

        // FALLBACK : Brain local (Mock amélioré)
        const brain = SkillFlowBrain as any;
        const input = subject.toLowerCase().trim();
        const key = Object.keys(brain).find(k => input.includes(k) || k.includes(input));
        
        const source = key ? brain[key] : {
            title: `Formation Experte : ${subject.toUpperCase()}`,
            level: "Intermédiaire",
            objectifs: [`Maîtriser les bases de ${subject}`, `Implémenter des solutions ${subject}`, `Optimiser les workflows`],
            plan: [`1. Introduction à ${subject}`, `2. Concepts avancés`, `3. Études de cas`, `4. Conclusion`],
            details: "Cours généré par le moteur neuronal SkillFlow (Mode Fallback)."
        };

        const chapters = source.plan.map((title: string) => {
            const brainContent = source.content && source.content[title];
            return {
                title: title,
                text: brainContent?.text || `Ce module approfondit les connaissances sur ${title}. Nous explorons les mécanismes internes de ${subject}.`,
                sections: brainContent?.sections || ["Théorie fondamentale", "Architecture", "Atelier pratique"],
                code: brainContent?.code || null,
                exercise: `Défi SkillFlow : Réalisez une implémentation sur ${title}.`
            };
        });

        return {
            success: true,
            title: source.title,
            level: source.level,
            objectifs: source.objectifs,
            chapters: chapters,
            duration: "40h",
            generator: "SkillFlow local fallback engine"
        };
    }

    public static async callOrchestrator(action: string, params: any): Promise<any> {
        const input = (params.subject || "").toLowerCase().trim();
        console.log(`🧠 [NeuralEngine] Action : ${action} | Sujet : ${input}`);

        try {
            if (action === 'plan') {
                const result = await PowerAutomateIntegrationService.callAICourseGen('plan', params.subject);
                if (result.success) {
                    return {
                        success: true,
                        plan: result.plan,
                        description: `Plan pédagogique expert pour ${params.subject}`,
                        mode: "SkillFlow Neural Engine (v3.0)"
                    };
                }
            }

            if (action === 'full_pdf' || action === 'full_pptx') {
                const result = await PowerAutomateIntegrationService.callAICourseGen(action, params.subject);
                if (result.success && result.file_content) {
                    return {
                        success: true,
                        message: "Document Premium généré !",
                        fileName: result.file_name,
                        contentType: action === 'full_pdf' ? "application/pdf" : "application/vnd.openxmlformats-officedocument.presentationml.presentation",
                        base64: result.file_content
                    };
                }
            }
        } catch (error) {
            console.error(`❌ [AiCourseService] Erreur appel orchestrateur (${action}):`, error);
        }

        // Fallback pour le plan si l'IA échoue
        if (action === 'plan') {
            const brain = SkillFlowBrain as any;
            const key = Object.keys(brain).find(k => input.includes(k) || k.includes(input));
            
            return {
                success: true,
                plan: key ? brain[key].plan : ["1. Intro", "2. Concepts", "3. Pratique", "4. Bilan"],
                description: "Plan (Mode Fallback local)",
                mode: "SkillFlow Static Mode"
            };
        }

        if (action === 'make_quiz') {
            return {
                success: true,
                quiz: [
                    { question: `Quelle est la base de ${params.subject} ?`, options: ["Option A", "Option B", "Option C", "Option D"], answer_idx: 0, explanation: "Concept fondamental maîtrisé par le modèle." }
                ]
            };
        }

        return { success: false, message: "Action non supportée ou service indisponible." };
    }

    /**
     * Algorithme de Leitner (Flashcards)
     */
    public static evaluateFlashcard(box: number, isCorrect: boolean): any {
        const nextBox = isCorrect ? Math.min(box + 1, 5) : 1;
        const intervals: any = { 1: 1, 2: 3, 3: 7, 4: 14, 5: 30 };
        return { nextBox, nextReviewDays: intervals[nextBox] };
    }

    /**
     * Tuteur Socratique
     */
    public static evaluateSocraticResponse(answer: string): any {
        const words = answer.trim().split(/\s+/).length;
        const score = Math.min(10, Math.max(1, Math.floor(words / 3)));
        return { 
            score, 
            feedback: score >= 7 ? "Excellent ! Compréhension profonde." : "Bien, continuez à approfondir.",
            mastered: score >= 7 
        };
    }

    public static downloadBase64File(base64: string, fileName: string, contentType: string): void {
        try {
            const link = document.createElement('a');
            link.href = `data:${contentType};base64,${base64}`;
            link.download = fileName;
            link.click();
        } catch (e) {
            console.error("Download failed:", e);
        }
    }
}
