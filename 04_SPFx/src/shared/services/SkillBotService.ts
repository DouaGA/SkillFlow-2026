// src/shared/services/SkillBotService.ts
import { WebPartContext } from "@microsoft/sp-webpart-base";
import { ChatbotSharePointService, SkillFlowData } from "./ChatbotSharePointService";
import { AIService } from "./AIService";

import * as knowledgeBase from "./chatbot_dataset/skillflow_knowledge_base.json";

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
}

// ── UTILITAIRES ──────────────────────────────────────────────────────────────

function normalize(text: string): string {
  return text.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9\s]/g, " ");
}

const STOP_WORDS = [
  "formation", "formations", "cours", "quoi", "est", "une", "les", "des", "dans", "pour", "avec", 
  "qui", "quel", "quels", "quelle", "quelles", "mon", "ma", "mes", "votre", "vos", "notre", "nos",
  "est-ce", "que", "suis", "avez", "avoir", "voir", "montre", "donne", "parle", "trouve", "trouver",
  "departement", "poste", "statut", "suivi", "demande", "demandes"
];

function tokenize(text: string): string[] {
  return normalize(text).split(/\s+/).filter(t => t.length >= 2);
}

function bm25Score(queryTokens: string[], docTokens: string[], avgLen: number, k1 = 1.2, b = 0.75): number {
  const freq: Record<string, number> = {};
  docTokens.forEach(t => (freq[t] = (freq[t] || 0) + 1));
  const dl = docTokens.length;

  return queryTokens.reduce((score, term) => {
    const tf = freq[term] || 0;
    if (tf === 0) return score;
    const weight = STOP_WORDS.includes(term) ? 0.05 : 1.0;
    const num = tf * (k1 + 1);
    const den = tf + k1 * (1 - b + b * (dl / avgLen));
    return score + (weight * (num / den));
  }, 0);
}

// ── DÉTECTION D'INTENTION ──────────────────────────────────────────

type Intent = "DEMANDES" | "CATALOGUE" | "PROFIL" | "GENERAL";

function detectIntent(question: string): Intent {
  const q = normalize(question);
  
  // DEMANDES spécifiques (exiger un contexte clair de suivi personnel)
  if (/statut.*demande|statut.*inscription|statut.*formation/.test(q)) return "DEMANDES";
  if (/ma demande|mes demandes|mon inscription/.test(q)) return "DEMANDES";
  if (/suivi.*(demande|inscription|formation)/.test(q)) return "DEMANDES";
  if (/demande.*(attente|validee|refusee|annulee|acceptee)/.test(q)) return "DEMANDES";
  if (/en attente.*valid/.test(q)) return "DEMANDES";
  
  // PROFIL (exiger pronom possessif pour éviter FAQ → PROFIL)
  if (/mon profil|mes competence|mes certif|mes badge|mon niveau/.test(q)) return "PROFIL";
  if (/mon cv|mon parcours|qui suis/.test(q)) return "PROFIL";
  if (/mes diplome|mes formation.*terminee/.test(q)) return "PROFIL";
  
  // CATALOGUE avec filtres (questions sur l'offre de formations)
  if (/quel.*formation|quelles.*formation|catalogue/.test(q)) return "CATALOGUE";
  if (/formation.*(dispo|web|react|python|ia|gratuit|payant)/.test(q)) return "CATALOGUE";
  if (/cours.*(dispo|gratuit)/.test(q)) return "CATALOGUE";
  
  // GENERAL (FAQ conceptuelle — fallback)
  return "GENERAL";
}

// ── EXTRACTION DE FILTRES ─────────────────────────────────────────

interface QueryFilters {
  keyword?: string;
  category?: string;
  maxDuration?: number;
  minDuration?: number;
  isFree?: boolean;
}

function extractFilters(question: string): QueryFilters {
  const q = question.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  const filters: QueryFilters = {};
  
  // Mapper vers les catégories réelles SharePoint (champ Domaine)
  if (/web|react|angular|javascript|html|css|spfx|developpement|python|ia|intelligence|machine learning|deep|technique/.test(q)) filters.category = "Technique";
  if (/management|leadership|equipe/.test(q)) filters.category = "Management";
  if (/excel|bureautique|word|powerpoint|office/.test(q)) filters.category = "Bureautique";
  if (/securite|cybersecurite|rgpd/.test(q)) filters.category = "Sécurité";
  if (/anglais|langue|francais|espagnol/.test(q)) filters.category = "Langues";
  
  // Extraire durée
  if (/moins.*2|court|rapide/.test(q)) filters.maxDuration = 2;
  if (/plus.*8|long|complet/.test(q)) filters.minDuration = 8;
  
  // Extraire prix
  if (/gratuit|libre/.test(q)) filters.isFree = true;
  if (/payant/.test(q)) filters.isFree = false;
  
  return filters;
}

// ── FORMATAGE ──────────────────────────────────────────────────

function formatProfil(data: SkillFlowData, email: string): string {
  const monProfil = data.employes.find(e => e.email.toLowerCase() === email.toLowerCase());
  if (!monProfil) return "👤 Je n'ai pas trouvé de profil détaillé pour vous.";

  let res = `👤 **Votre Profil SkillFlow** :\n`;
  res += `• **Poste** : ${monProfil.poste || 'N/A'}\n`;
  res += `• **Département** : ${monProfil.departement || 'Général'}\n`;
  
  const skills = monProfil.competences;
  if (skills && skills.trim() !== "") {
    res += `\n🛠️ **Vos compétences techniques (Live)** :\n${skills.split(", ").map(s => `• ${s}`).join("\n")}\n`;
  }
  return res;
}

function cleanAIResponse(response: string): string {
  if (!response) return "";

  // Si c'est le fallback brut SharePoint retourné par le serveur
  if (response.includes("D'après vos données SharePoint :")) {
    const semanticMatch = response.match(/Infos\s*\(Sémantique\)\s*:\s*(?:\[Sémantique\])?\s*([\s\S]+?)(?:\nInfos\s*\(|$)/i);
    const keywordMatch = response.match(/Infos\s*\(Mots-clés\)\s*:\s*([\s\S]+?)(?:\nInfos\s*\(|$)/i);

    let cleanAns = "";
    if (keywordMatch && keywordMatch[1]) {
      cleanAns += keywordMatch[1].trim() + "\n\n";
    }
    if (semanticMatch && semanticMatch[1]) {
      let semText = semanticMatch[1].trim();
      semText = semText.replace(/^\[Sémantique\]\s*/i, "");
      cleanAns += semText;
    }

    if (cleanAns.trim()) {
      return cleanAns.trim();
    }

    // Fallback de nettoyage de secours si regex échoue
    return response
      .replace(/D'après vos données SharePoint\s*:\s*/gi, "")
      .replace(/Historique de vos demandes\s*:\s*[\s\S]+?\n/gi, "")
      .replace(/Infos\s*\(Sémantique\)\s*:\s*\[Sémantique\]\s*/gi, "")
      .replace(/Infos\s*\(Mots-clés\)\s*:\s*/gi, "")
      .replace(/Infos\s*\(Sémantique\)\s*:\s*/gi, "")
      .trim();
  }

  // Nettoyage général pour enlever les tags résiduels + dédupliquer
  let cleaned = response
    .replace(/\[Sémantique\]/g, "")
    .trim();
  
  // Dédupliquer les paragraphes identiques (IA retourne souvent le même bloc 2x)
  const paragraphs = cleaned.split(/\n\n+/);
  const seen = new Set<string>();
  const unique = paragraphs.filter(p => {
    const key = p.trim().substring(0, 80);
    if (!key || seen.has(key)) return false;
    seen.add(key);
    return true;
  });
  return unique.slice(0, 2).join("\n\n").trim();
}

function getStatusIcon(statut: string): string {
  const s = normalize(statut || "");
  if (/validee|acceptee|approuvee/.test(s)) return "✅";
  if (/refusee|rejetee|annulee/.test(s)) return "❌";
  return "⏳";
}

function formatDemandeDetail(d: any): string {
  const icon = getStatusIcon(d.statut);
  let res = `📋 **Détails de la demande ID ${d.id}** :\n\n`;
  res += `• **Formation** : **${d.formationTitre || 'Non spécifié'}**\n`;
  res += `• **Collaborateur** : ${d.employeNom || 'Non spécifié'} (${d.employeEmail || 'Non spécifié'})\n`;
  res += `• **Statut** : ${icon} *${d.statut}*\n`;
  
  if (d.dateCreation) {
    let dateStr = d.dateCreation;
    try {
      const dateObj = new Date(d.dateCreation);
      if (dateObj.toString() !== "Invalid Date") {
        dateStr = dateObj.toLocaleDateString("fr-FR");
      }
    } catch (e) {
      // Ignorer
    }
    res += `• **Date de soumission** : ${dateStr}\n`;
  }
  
  if (d.budget !== undefined && d.budget !== null) {
    res += `• **Budget estimé** : ${d.budget} DT\n`;
  }
  
  if (d.commentaire) {
    res += `• **Justification** : "${d.commentaire}"\n`;
  }
  
  if (d.managerCommentaire) {
    res += `• **Commentaire Manager** : "${d.managerCommentaire}"\n`;
  }
  
  return res;
}

function formatDemandes(data: SkillFlowData, email: string, question?: string): string {
  const mesDemandes = data.demandes.filter(d => 
    d.employeEmail.toLowerCase() === email.toLowerCase()
  );
  if (!mesDemandes.length) return "📋 Je n'ai pas trouvé de demandes pour votre profil.";
  
  // Filtrer par statut si la question le mentionne
  let filtered = mesDemandes;
  if (question) {
    const q = question.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    
    if (/en attente|pending|non.*validee/.test(q)) {
      filtered = mesDemandes.filter(d => {
        const s = normalize(d.statut || "");
        return s.includes("en attente") || s.includes("pending");
      });
    } else if (/validee|approuvee|acceptee/.test(q)) {
      filtered = mesDemandes.filter(d => {
        const s = normalize(d.statut || "");
        return /validee|acceptee|approuvee/.test(s);
      });
    } else if (/refusee|rejetee|annulee/.test(q)) {
      filtered = mesDemandes.filter(d => {
        const s = normalize(d.statut || "");
        return /refusee|rejetee|annulee/.test(s);
      });
    }
  }
  
  // Trier par ID décroissant pour avoir les plus récentes d'abord
  const sortedDemandes = [...filtered].sort((a, b) => Number(b.id) - Number(a.id));
  
  const statusLabel = filtered.length < mesDemandes.length
    ? `filtrées: ${filtered.length}/${mesDemandes.length}`
    : `${mesDemandes.length}`;
  
  let res = `📋 **Vos demandes récentes (${statusLabel})** :\n\n`;
  sortedDemandes.slice(0, 5).forEach(d => {
    const icon = getStatusIcon(d.statut);
    const title = d.formationTitre || `Formation #${d.id}`;
    res += `${icon} **ID ${d.id}** : **${title}** — *${d.statut}*\n`;
  });

  if (sortedDemandes.length > 5) {
    res += `\n*... et ${sortedDemandes.length - 5} autres demandes.* Vous pouvez me demander : "détails de la demande ID [numéro]".`;
  }
  return res;
}

function formatCatalogue(data: SkillFlowData, question?: string): string {
  let formations = data.formations.filter(f => f.statut === "Actif");
  
  if (question) {
    const filters = extractFilters(question);
    const qLower = question.toLowerCase();
    
    // Filtrer par catégorie si détectée
    if (filters.category) {
      const catFiltered = formations.filter(f =>
        f.categorie.toLowerCase().includes(filters.category!.toLowerCase())
      );
      if (catFiltered.length > 0) formations = catFiltered;
    }
    
    // Filtrer par mots-clés de la question
    const keywords = qLower.split(/\s+/).filter(w => w.length >= 3 && !STOP_WORDS.includes(w));
    if (keywords.length > 0) {
      const kwFiltered = formations.filter(f =>
        keywords.some(kw =>
          f.titre.toLowerCase().includes(kw) ||
          f.description.toLowerCase().includes(kw) ||
          f.categorie.toLowerCase().includes(kw)
        )
      );
      if (kwFiltered.length > 0) formations = kwFiltered;
    }
  }
  
  formations = formations.slice(0, 5);
  const label = question ? "Résultats" : "Sélection";
  let res = `📚 **Catalogue SkillFlow (${label} — ${formations.length} formations)** :\n\n`;
  formations.forEach(f => {
    res += `• **${f.titre}** (${f.categorie})\n`;
  });
  
  if (formations.length === 0) {
    res = `📚 Aucune formation trouvée correspondant à votre recherche. Essayez avec d'autres mots-clés ou consultez le catalogue complet.`;
  }
  
  return res;
}

// ── SERVICE PRINCIPAL ────────────────────────────────────────────────────────

export class SkillBotService {
  private spService: ChatbotSharePointService;
  private userEmail: string;

  constructor(context: WebPartContext, userEmail: string) {
    this.spService = new ChatbotSharePointService(context);
    this.userEmail = userEmail;
  }

  /**
   * RECHERCHE SÉMANTIQUE (Vector RAG via ChromaDB)
   */
  private async getSemanticContext(question: string): Promise<string> {
    try {
      // Appel au microservice de production sur Hugging Face
      const response = await fetch(`https://dgalai-skillflow-vector-engine.hf.space/search?query=${encodeURIComponent(question)}`);
      if (!response.ok) return "";
      const data = await response.json();
      if (data.results && data.results.length > 0) {
        return ` [Sémantique] ${data.results.join(" ")}`;
      }
      return "";
    } catch (e) {
      console.warn("⚠️ Vector Engine (ChromaDB) hors ligne, utilisation du BM25 uniquement.");
      return "";
    }
  }

  public async ask(question: string): Promise<string> {
    const intent = detectIntent(question);
    const data = await this.spService.getAllData();

    // ── INTERCEPT SPECIFIC DEMAND ID LOOKUP ──
    const idMatch = question.match(/(?:id|demande|n°|numéro)\s*[:#\-]?\s*(\d+)/i) || (intent === "DEMANDES" && question.match(/\b(\d+)\b/));
    if (idMatch) {
      const targetId = idMatch[1];
      const targetDemande = data.demandes.find(d => String(d.id) === targetId);
      if (targetDemande) {
        return formatDemandeDetail(targetDemande);
      } else {
        return `📋 Je n'ai pas trouvé de demande de formation avec l'ID **${targetId}** dans SharePoint.`;
      }
    }

    // ── PRÉPARATION DU CONTEXTE POUR L'IA (HYBRID RAG) ──
    let contextForIA = "";
    
    // 1. Ajout du profil utilisateur au contexte
    const monProfil = data.employes.find(e => e.email.toLowerCase() === this.userEmail.toLowerCase());
    if (monProfil) {
      contextForIA += `Utilisateur: ${monProfil.nom}, Poste: ${monProfil.poste}, Dpt: ${monProfil.departement}. `;
    }

    // 1b. Ajout des DEMANDES au contexte (pour que l'IA puisse analyser les statuts et IDs)
    const mesDemandes = data.demandes.filter(d => d.employeEmail.toLowerCase() === this.userEmail.toLowerCase());
    if (mesDemandes.length > 0) {
      contextForIA += `\nHistorique de vos demandes : ` + mesDemandes.map(d => `ID ${d.id}: ${d.formationTitre} (${d.statut})`).join(", ");
    }

    // 2. Recherche Hybride (BM25 + Vector)
    const [kbMatch, vectorContext] = await Promise.all([
      Promise.resolve(this.getBestKBMatch(question)),
      this.getSemanticContext(question)
    ]);

    if (kbMatch && kbMatch.score > 1.5) {
      contextForIA += `\nInfos (Mots-clés): ${kbMatch.answer}`;
    }
    if (vectorContext) {
      contextForIA += `\nInfos (Sémantique): ${vectorContext}`;
    }

    // 3. Détection des intentions claires (Réponse immédiate SharePoint)
    // On ne court-circuite que si la question est simple. 
    // Si la question contient des mots interrogatifs ("comment", "pourquoi", "qu'est-ce", etc.), c'est une question conceptuelle (FAQ / RAG).
    const isComplex = /(dernier|dernière|accepte|refuse|combien|quand|pourquoi|comment|qu'est-ce|qu est-ce|quest-ce|definition|explication|liste|id|\d+)/i.test(question);
    
    if (!isComplex) {
      if (intent === "DEMANDES") return formatDemandes(data, this.userEmail, question);
      if (intent === "PROFIL") return formatProfil(data, this.userEmail);
      if (intent === "CATALOGUE") return formatCatalogue(data, question);
    }

    // 4. Appel au MICROSERVICE IA avec CONTEXTE HYBRIDE
    try {
        console.log("🤖 Appel au Microservice IA avec Hybrid RAG (BM25 + ChromaDB)...");
        const aiResponse = await AIService.askMicroservice(question, contextForIA, this.userEmail);
        const cleaned = cleanAIResponse(aiResponse);
        return `✨ **Assistant SkillFlow :**\n\n${cleaned}`;
    } catch (e) {
        console.error("❌ Erreur IA:", e);
        return "🤖 Désolé, mon cerveau IA est temporairement indisponible. Je peux toujours vous renseigner sur vos **demandes**, le **catalogue** ou votre **profil** via SharePoint.";
    }
  }

  private getBestKBMatch(question: string): { answer: string, score: number } | null {
    const qTokens = tokenize(question);
    const kb: any[] = (knowledgeBase as any).default || knowledgeBase;
    const scored = kb.map(item => {
      const tokens = tokenize([item.question, item.answer, ...(item.tags || [])].join(" "));
      return { item, score: bm25Score(qTokens, tokens, 20) };
    })
    .filter(s => s.score > 1.0)
    .sort((a, b) => b.score - a.score);
    return scored.length > 0 ? { answer: scored[0].item.answer, score: scored[0].score } : null;
  }

  public async refresh(): Promise<void> {
    await this.spService.getAllData(true);
  }
}