// src/services/SharePointDataService.ts
// ─────────────────────────────────────────────────────────────────────────────
// Lit les listes SharePoint en temps réel via Microsoft Graph.
// Fonctionne DANS SPFx : le token est fourni automatiquement par le contexte
// SharePoint de l'utilisateur connecté — aucune clé API, aucun secret.
//
// Listes lues :
//   • Catalogue          → formations disponibles
//   • DemandesFormation  → inscriptions en cours
//   • Employes           → profils utilisateurs
// ─────────────────────────────────────────────────────────────────────────────

import { WebPartContext } from "@microsoft/sp-webpart-base";
import { PnPService } from "./PnPService";

// ── Types ────────────────────────────────────────────────────────────────────

export interface Formation {
  id: string;
  titre: string;
  categorie: string;
  format: string;          // Présentiel | Distanciel | Hybride
  duree: string;
  description: string;
  competences: string[];
  dateSession?: string;
  capacite?: number;
  formateur?: string;
  statut: string;          // Actif | Archivé
}

export interface DemandeFormation {
  id: string;
  employeNom: string;
  employeEmail: string;
  formationTitre: string;
  statut: string;          // En attente | Acceptée | Refusée | Terminée
  dateCreation: string;
  commentaire?: string;
  managerCommentaire?: string;
  budget?: number;
}

export interface Employe {
  id: string;
  nom: string;
  email: string;
  departement: string;
  poste: string;
  role: string;            // Employé | Manager | RH | Admin
  competences?: string;
}

export interface SkillFlowData {
  formations: Formation[];
  demandes: DemandeFormation[];
  employes: Employe[];
  lastFetched: Date;
}

// ── Configuration ─────────────────────────────────────────────────────────────

// Noms EXACTS de tes listes SharePoint (vérifiés dans FormationService/DemandeService)
const LISTS = {
  catalogue: "CatalogueFormations",
  demandes:  "DemandesFormation",
  employes:  "Employes",
};

// ── Classe principale ─────────────────────────────────────────────────────────

export class ChatbotSharePointService {
  private cache: SkillFlowData | null = null;
  private cacheExpiry: Date | null = null;
  private CACHE_TTL_MS = 5 * 60 * 1000; // 5 minutes

  constructor(context: WebPartContext) {
    // Constructeur conservé pour la compatibilité de signature
  }

  // ── Mapping des statuts SharePoint → label lisible ─────────────────────────

  private mapStatutLabel(raw: string): string {
    if (!raw) return "En attente";
    const s = raw.toLowerCase().trim();
    if (/annul[eé]e|cancelled/i.test(s)) return "Annulée";
    if (/refus[eé]e|rejet[eé]e|rejected/i.test(s)) return "Refusée";
    if (/valid[eé]e\s*rh|accept[eé]e|approved/i.test(s)) return "Validée";
    if (/en\s*attente\s*rh|approuv[eé]e\s*manager/i.test(s)) return "En attente RH";
    if (/soumis|submitted|en\s*attente/i.test(s)) return "En attente";
    return raw;
  }

  // Les helpers Graph API ont été retirés car la classe utilise désormais PnPService de manière résiliente.

  // ── Formations / Catalogue ────────────────────────────────────────────────

  private async fetchFormations(): Promise<Formation[]> {
    try {
      const items = await PnPService.queryList<any>(LISTS.catalogue, {});
      return items.map((f: any): Formation => ({
        id:          String(f.ID || f.Id || ""),
        titre:       f.Title || "",
        categorie:   f.Domaine || "", // Mapping Domaine -> Categorie
        format:      "Présentiel/Distanciel", 
        duree:       f.DureeJours ? `${f.DureeJours} jours` : "",
        description: f.Description || "",
        competences: [],
        dateSession: f.Created ? new Date(f.Created).toLocaleDateString("fr-FR") : undefined,
        capacite:    f.PlacesDisponibles ? Number(f.PlacesDisponibles) : undefined,
        formateur:   undefined,
        statut:      f.Actif !== false ? "Actif" : "Archivé",
      }));
    } catch (e) {
      console.error("❌ Erreur fetchFormations via PnP:", e);
      return [];
    }
  }

  // ── Demandes d'inscription ────────────────────────────────────────────────

  private async fetchDemandes(): Promise<DemandeFormation[]> {
    try {
      const items = await PnPService.queryList<any>(LISTS.demandes, {});
      return items.map((d: any): DemandeFormation => {
        // Résolution du statut avec fallbacks (même logique que DemandeService)
        const rawStatut = d.StatusApp || d.Statut || d.Status || "";
        const statut = this.mapStatutLabel(rawStatut);

        const rawBudget = d.BudgetDemande ?? d.BudgetDemande0 ?? d.CoutFormation ?? d.PrixFormation;

        return {
          id:                  String(d.ID || d.Id || d.id || d.idId || ""),
          employeNom:          d.EmployeNom || d.EmployeNom0 || (d.EmployeLookup && d.EmployeLookup.Title) || "",
          employeEmail:        d.EmployeEmail || d.EmployeEmail0 || (d.Author && d.Author.Email) || "",
          formationTitre:      d.FormationTitre || d.Formation || d.FormationTitle || d.Title || "",
          statut:              statut,
          dateCreation:        d.DateSoumission || d.Created || "",
          commentaire:         d.Justification || d.Commentaires || undefined,
          managerCommentaire:  d.CommentaireManager || d.ManagerComment || undefined,
          budget:              rawBudget ? Number(rawBudget) : undefined,
        };
      });
    } catch (e) {
      console.error("❌ Erreur fetchDemandes via PnP:", e);
      return [];
    }
  }

  // ── Employés ──────────────────────────────────────────────────────────────
  
  private async fetchEmployeeSkills(): Promise<Record<string, string[]>> {
    try {
      const masterSkillsItems = await PnPService.queryList<any>("Competences", {
        select: ["ID", "Title"]
      });
      const masterSkillsMap: Record<string, string> = {};
      masterSkillsItems.forEach(s => {
        const sid = s.ID || s.Id;
        if (sid && s.Title) masterSkillsMap[String(sid)] = s.Title;
      });

      // 2. Liaisons (EmployeeCompetencies)
      // On demande l'expansion de EmployeId pour avoir le Title en plus de l'ID
      const items = await PnPService.queryList<any>("EmployeeCompetencies", {});
      
      const skillsMap: Record<string, string[]> = {};
      items.forEach(item => {
        // --- RÉCUPÉRATION DE L'IDENTITÉ EMPLOYÉ ---
        let empId = "";
        let empName = "";
        
        if (item.EmployeId && typeof item.EmployeId === 'object') {
            empId = String(item.EmployeId.Id || "");
            empName = (item.EmployeId.Title || "").trim().toLowerCase();
        } else {
            empId = String(item.EmployeIdId || "");
        }
        
        if (!empId && !empName) return;
        
        // --- RÉCUPÉRATION DU NOM DE LA COMPÉTENCE ---
        let skillName = item.CompetenceNom || item.Nom;
        
        if (!skillName && item.CompetencyId && typeof item.CompetencyId === 'object') {
            skillName = item.CompetencyId.Title;
        }
        
        if (!skillName && item.Title) {
            const parts = item.Title.split(" - ");
            if (parts.length > 0) skillName = parts[0];
        }

        if (skillName) {
            skillName = skillName.trim();
            if (skillName === "Compétence inconnue") return;
            
            // Stockage par ID et par NOM (pour un matching ultra-résilient)
            const keys = [empId, empName].filter(k => k !== "");
            keys.forEach(key => {
                if (!skillsMap[key]) skillsMap[key] = [];
                if (!skillsMap[key].includes(skillName)) {
                    skillsMap[key].push(skillName);
                }
            });
        }
      });
      return skillsMap;
    } catch (error) {
      console.error("❌ Erreur fetchEmployeeSkills:", error);
      return {};
    }
  }

  private async fetchEmployes(skillsMap: Record<string, string[]>): Promise<Employe[]> {
    try {
      const items = await PnPService.queryList<any>(LISTS.employes, {
        select: ["ID", "Title", "Email", "Departement", "JobTitle", "Role", "Formations"]
      });

      return items.map((e: any): Employe => {
        const id = String(e.ID || e.Id || "");
        const nameKey = (e.Title || "").trim().toLowerCase();
        
        // On cherche par ID (priorité) puis par NOM
        const skillsArray = skillsMap[id] || skillsMap[nameKey] || [];
        const realSkills = skillsArray.join(", ");
        
        return {
          id:          id,
          nom:         (e.Title || "").trim(),
          email:       (e.Email || "").trim().toLowerCase(),
          departement: e.Departement || "",
          poste:       e.JobTitle || "Employé",
          role:        e.Role || "Employé",
          competences: realSkills || e.Formations || "", 
        };
      });
    } catch (error) {
      console.error("❌ Erreur fetchEmployes via PnP:", error);
      return [];
    }
  }

  // ── Point d'entrée principal : toutes les données ─────────────────────────

  public async getAllData(forceRefresh = false): Promise<SkillFlowData> {
    const now = new Date();

    // Retourne le cache si encore valide
    if (
      !forceRefresh &&
      this.cache &&
      this.cacheExpiry &&
      now < this.cacheExpiry
    ) {
      return this.cache;
    }

    console.log("🔄 Chargement des données SharePoint…");

    // On récupère les compétences en premier
    const skillsMap = await this.fetchEmployeeSkills();

    const [formations, demandes, employes] = await Promise.all([
      this.fetchFormations(),
      this.fetchDemandes(),
      this.fetchEmployes(skillsMap),
    ]);

    this.cache = { formations, demandes, employes, lastFetched: now };
    this.cacheExpiry = new Date(now.getTime() + this.CACHE_TTL_MS);

    console.log(
      `✅ ${formations.length} formations | ` +
      `${demandes.length} demandes | ` +
      `${employes.length} employés (avec compétences)`
    );

    return this.cache;
  }

  // ── Méthodes utilitaires pour le chatbot ──────────────────────────────────

  public async buildChatContext(userEmail: string): Promise<string> {
    const data = await this.getAllData();

    // Formations actives seulement
    const formationsActives = data.formations.filter(f => f.statut === "Actif");

    // Demandes de CET utilisateur uniquement (privacy)
    const mesDemandes = data.demandes.filter(
      d => d.employeEmail.toLowerCase() === userEmail.toLowerCase()
    );

    // Profil de l'utilisateur courant
    const monProfil = data.employes.find(
      e => e.email.toLowerCase() === userEmail.toLowerCase()
    );

    // Construction du contexte injecté dans le prompt
    const lines: string[] = [];

    lines.push("=== CATALOGUE DE FORMATIONS ===");
    formationsActives.forEach(f => {
      lines.push(
        `- ${f.titre} | ${f.categorie} | ${f.format} | ${f.duree}` +
        (f.dateSession ? ` | Prochaine session : ${f.dateSession}` : "") +
        (f.capacite    ? ` | Places : ${f.capacite}`              : "")
      );
    });

    lines.push("\n=== MES DEMANDES DE FORMATION ===");
    if (mesDemandes.length === 0) {
      lines.push("Aucune demande en cours.");
    } else {
      mesDemandes.forEach(d => {
        lines.push(
          `- ID ${d.id} | ${d.formationTitre} | Statut : ${d.statut}` +
          (d.managerCommentaire ? ` | Commentaire manager : ${d.managerCommentaire}` : "")
        );
      });
    }

    if (monProfil) {
      lines.push(`\n=== VOTRE PROFIL (UTILISATEUR ACTUEL) ===`);
      lines.push(`Nom : ${monProfil.nom}`);
      lines.push(`Poste : ${monProfil.poste}`);
      lines.push(`Département : ${monProfil.departement}`);
      lines.push(`Rôle : ${monProfil.role}`);
      lines.push(`Vos Compétences/Formations acquises : ${monProfil.competences || "Aucune mentionnée"}`);
    }

    return lines.join("\n");
  }
}
