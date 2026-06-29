import { PnPService } from './PnPService';
import { FormationService } from './FormationService';
import { EmployeService } from './EmployeService';

export interface IKnowledgeItem {
  category: string;
  question: string;
  answer: string;
  tags: string[];
}

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
  userId: string;
}

export class ChatbotService {
  private static knowledgeBase: IKnowledgeItem[] = [];
  private static initialized = false;
  private static conversationHistory: ChatMessage[] = [];

  public static async init(): Promise<void> {
    if (this.initialized) return;
    try {
      const data = await import('../../chatbot_dataset/skillflow_knowledge_base.json');
      this.knowledgeBase = data.default || data;
      this.initialized = true;
      console.log(`🤖 [ChatbotService] Intelligence initialisée`);
    } catch (error) {
      console.error('❌ [ChatbotService] Erreur initialisation:', error);
    }
  }

  /**
   * Ajout au suivi conversationnel
   */
  private static addToHistory(role: "user" | "assistant", content: string, userId: string): void {
    this.conversationHistory.push({
      role,
      content,
      timestamp: new Date(),
      userId
    });
    
    // Garder seulement 10 derniers messages
    if (this.conversationHistory.length > 10) {
      this.conversationHistory.shift();
    }
  }


  /**
   * Point d'entrée principal pour poser une question
   */
  public static async ask(userQuery: string, userId?: string): Promise<string> {
    if (!this.initialized) await this.init();
    const query = userQuery.toLowerCase().trim();
    if (!query) return "Je suis là pour vous aider. Que souhaitez-vous savoir ?";

    const effectiveUserId = userId || "anonymous";
    this.addToHistory("user", userQuery, effectiveUserId);
    
    // --- PHASE 1 : Recherche dans la base de connaissances FAQ (Local) ---
    const localMatch = this.findLocalMatch(query);
    if (localMatch.score > 15) return localMatch.answer; // Score très haut = réponse sûre

    // --- PHASE 2 : Recherche de données SharePoint (SkillFlow Data) ---
    if (query.includes('compétence') || query.includes('qui sait') || query.includes('expert')) {
      const result = await this.searchSkillsInSharePoint(query);
      if (result) return result;
    }

    if (query.includes('formation') || query.includes('prochaine') || query.includes('cours')) {
      const result = await this.searchFormationsInSharePoint(query);
      if (result) return result;
    }

    if (query.includes('demande') || query.includes('statut') || query.includes('suivi')) {
      const result = await this.searchDemandesInSharePoint(query);
      if (result) return result;
    }

    // --- PHASE 3 : Intelligence IA (API Locale désactivée) ---
    try {
       // Ancien port 8001 désactivé au profit du SkillBotService (port 11434)
       throw new Error("Legacy API disabled.");
    } catch (error) {
      console.warn("⚠️ [ChatbotService] Ancien service IA désactivé.");
    }

    // --- PHASE 4 : Fallback Classique ---
    if (query.includes('bonjour') || query.includes('salut')) {
      return "Bonjour ! Je suis l'assistant SkillFlow. Je peux vous renseigner sur les formations, les compétences ou vous aider à utiliser le portail.";
    }

    if (localMatch.score > 0) {
      const response = localMatch.answer;
      this.addToHistory("assistant", response, effectiveUserId);
      return response;
    }

    const fallback = "Désolé, je n'ai pas la réponse et mon IA avancée est actuellement hors ligne. Consultez le catalogue de formations !";
    this.addToHistory("assistant", fallback, effectiveUserId);
    return fallback;
  }

  private static findLocalMatch(query: string): { answer: string, score: number } {
    const tokens = query.split(/\s+/).filter(t => t.length > 2);
    let bestMatch = { answer: '', score: 0 };

    for (const item of this.knowledgeBase) {
      let score = 0;
      if (item.question.toLowerCase().includes(query)) score += 10;
      item.tags.forEach(tag => { if (query.includes(tag.toLowerCase())) score += 5; });
      tokens.forEach(token => {
        if (item.question.toLowerCase().includes(token)) score += 3;
        if (item.answer.toLowerCase().includes(token)) score += 1;
      });

      if (score > bestMatch.score) {
        bestMatch = { answer: item.answer, score: score };
      }
    }
    return bestMatch;
  }

  private static async searchSkillsInSharePoint(query: string): Promise<string | null> {
    try {
      const employes = await EmployeService.getAllEmployes();
      const match = employes.filter(e => 
        (e.Specialites && query.includes(e.Specialites.toLowerCase())) ||
        (e.Poste && query.includes(e.Poste.toLowerCase()))
      );

      if (match.length > 0) {
        const names = match.slice(0, 3).map(e => e.Title).join(', ');
        return `D'après mes listes, les personnes suivantes ont des compétences liées à votre recherche : ${names}.`;
      }
    } catch (e) { return null; }
    return null;
  }

  private static async searchFormationsInSharePoint(query: string): Promise<string | null> {
    try {
      const formations = await FormationService.getAcceptedFormations();
      if (formations.length > 0) {
        const list = formations.slice(0, 2).map(f => `• ${f.Title} (${f.Domaine})`).join('\n');
        return `Voici quelques formations disponibles actuellement :\n${list}\nVous pouvez les retrouver dans le catalogue.`;
      }
    } catch (e) { return null; }
    return null;
  }

  private static async searchDemandesInSharePoint(query: string): Promise<string | null> {
    try {
      // 1. Récupérer l'email de l'utilisateur connecté via PnP
      const currentUser = await (window as any).PnPService?.getCurrentUser() || await PnPService.getCurrentUser();
      if (!currentUser || !currentUser.Email) return "Je ne parviens pas à identifier votre adresse email.";

      // 2. Récupérer le profil employé SkillFlow via l'email
      const user = await EmployeService.getEmployeByEmail(currentUser.Email);
      if (!user) return "Votre profil n'est pas encore enregistré dans la liste des employés.";

      // 3. Chercher les demandes
      const demandes = await (window as any).DemandeService?.getDemandesByEmploye(user.Id) || 
                       await (window as any).PnPService?.queryList('DemandesFormation', { filter: `EmployeId eq ${user.Id}` });

      if (demandes && demandes.length > 0) {
        const last = demandes[demandes.length - 1];
        return `Votre dernière demande pour la formation "${last.FormationTitre || last.Title}" est actuellement au statut : ${last.Statut || 'En attente'}.`;
      }
      return "Vous n'avez aucune demande de formation en cours pour le moment.";
    } catch (e) { return null; }
  }

  public static getSuggestions(count: number = 3): string[] {
    if (this.knowledgeBase.length === 0) return ["Quelles sont les formations ?", "Qui est expert en React ?", "Comment utiliser SkillFlow ?"];
    const shuffled = [...this.knowledgeBase].sort(() => 0.5 - Math.random());
    return shuffled.slice(0, count).map(i => i.question);
  }
}
