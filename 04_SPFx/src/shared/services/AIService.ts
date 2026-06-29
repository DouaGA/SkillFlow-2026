// ═══════════════════════════════════════════════════════════════════════════════
// AIService.ts - Service IA sécurisé avec journalisation des transactions
// Chaque appel au Sentinel est enregistré dans la liste IntegrationLogs
// ═══════════════════════════════════════════════════════════════════════════════

import { IntegrationService, AuditAction, AuditSystem } from './IntegrationService';

// ⚠️ CONFIGURATION — À modifier selon votre environnement de déploiement
// En production, ces valeurs devraient être injectées via les propriétés du WebPart ou Azure Key Vault
const SENTINEL_CONFIG = {
  url: "https://skillflow-sentinel-1.onrender.com/api/secure-chat",
  apiKey: "REPLACE_WITH_YOUR_SENTINEL_KEY" // ⚠️ Configurez votre clé dans le déploiement
};

export class AIService {
  // L'URL du Pare-feu (Sentinel) hébergé sur Render
  private static SENTINEL_URL = SENTINEL_CONFIG.url;

  /**
   * Envoie une question via le Sentinel de sécurité et récupère la réponse.
   * ✅ Chaque transaction est automatiquement journalisée dans IntegrationLogs.
   */
  public static async askMicroservice(
    question: string,
    context: string = "",
    userEmail?: string
  ): Promise<string> {
    const startTime = Date.now();
    const email = userEmail || "admin@skillflow.local";

    try {
      console.log("[AIService] 🛡️ Envoi au SkillGuard Sentinel pour :", question.substring(0, 80));

      const payload = {
        user_email: email,
        user_role: "employee",
        prompt: question,
        context: context
      };

      const response = await fetch(this.SENTINEL_URL, {
        method: "POST",
        headers: { 
          "Content-Type": "application/json",
          "X-API-Key": SENTINEL_CONFIG.apiKey
        },
        body: JSON.stringify(payload)
      });

      const duration = Date.now() - startTime;

      // ── REQUÊTE BLOQUÉE PAR SENTINEL ──
      if (response.status === 403) {
        console.warn("[AIService] 🛑 Requête bloquée par Sentinel");

        // 📋 LOG: Transaction bloquée (sécurité)
        void IntegrationService.logSentinelCheck(
          email, question, 'Blocked', duration,
          'Requête contient des termes non autorisés'
        );

        return "🛑 ALERTE SÉCURITÉ : Votre question contient des termes non autorisés par la gouvernance SkillFlow.";
      }

      // ── RATE LIMIT ──
      if (response.status === 429) {
        void IntegrationService.logTransaction(
          AuditAction.SENTINEL_CHECK, AuditSystem.SENTINEL, 'Warning',
          { userEmail: email, duration, details: 'Rate limit atteint (429)' }
        );
        return "⏳ Veuillez patienter, vous avez dépassé votre quota de questions (Rate Limit).";
      }

      // ── ERREUR SERVEUR ──
      if (!response.ok) {
        void IntegrationService.logSentinelCheck(
          email, question, 'Failed', duration,
          `HTTP ${response.status}: ${response.statusText}`
        );
        throw new Error(`Microservice indisponible (HTTP ${response.status})`);
      }

      // ── SUCCÈS ──
      const data = await response.json();
      const aiResponse = data.ai_response || data.message || "Réponse validée par Sentinel.";

      // 📋 LOG: Transaction réussie
      void IntegrationService.logSentinelCheck(
        email, question, 'Success', duration, aiResponse
      );

      console.log(`[AIService] ✅ Réponse reçue en ${duration}ms`);
      return aiResponse;

    } catch (error) {
      const duration = Date.now() - startTime;
      console.error("[AIService] ❌ Erreur microservice:", error);

      // 📋 LOG: Erreur de connexion
      void IntegrationService.logSentinelCheck(
        email, question, 'Failed', duration,
        `Erreur: ${error instanceof Error ? error.message : String(error)}`
      );

      return "🤖 Désolé, le pare-feu de sécurité (Sentinel) est en cours de démarrage ou injoignable. Réessayez dans quelques instants !";
    }
  }

  /**
   * Vérifie si le service Sentinel est disponible (Health Check)
   */
  public static async healthCheck(): Promise<{ available: boolean; latency: number }> {
    const start = Date.now();
    try {
      const baseUrl = this.SENTINEL_URL.replace('/api/secure-chat', '');
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 5000);

      const response = await fetch(`${baseUrl}/health`, {
        method: 'GET',
        signal: controller.signal
      });
      clearTimeout(timeoutId);
      
      const latency = Date.now() - start;
      return { available: response.ok, latency };
    } catch {
      return { available: false, latency: Date.now() - start };
    }
  }
}
