# Diagramme d'Architecture : SkillFlow AI 2026

Voici le schéma architectural représentant le flux de données entre SPFx, PnPjs et SharePoint.

```mermaid
graph TD
    %% Définition des styles (Couleurs Microsoft)
    classDef spfx fill:#4318FF,stroke:#2b0f9e,stroke-width:2px,color:white,font-weight:bold
    classDef pnp fill:#FFB547,stroke:#cc8d33,stroke-width:2px,color:black,font-weight:bold
    classDef spo fill:#01B574,stroke:#018a58,stroke-width:2px,color:white,font-weight:bold
    classDef action fill:#f4f7fe,stroke:#a3aed0,stroke-width:1px,color:#1b2559

    subgraph TIER1 [1. FRONTEND : Presentation Tier]
        SPFx[("SPFx (React.js + TypeScript)")]:::spfx
        UI["Interface Utilisateur (Navigateur)"]:::action
        UI -->|"Clic utilisateur"| SPFx
    end

    subgraph TIER2 [2. MIDDLEWARE : Data Access Layer]
        PNP["PnPjs Library"]:::pnp
        Service["Services Métier (Ex: EmployeService)"]:::action
        Cache["Optimisation (Batching & OData)"]:::action
        
        SPFx -->|"Appel de fonction"| Service
        Service --> PNP
        PNP --> Cache
    end

    subgraph TIER3 [3. BACKEND : Data & Security Tier]
        SPO[("SharePoint Online (M365)")]:::spo
        API["API REST SharePoint"]:::action
        DB[("Listes (Base de données)")]:::action
        PA["Workflows (Power Automate)"]:::action
        Sec["Sécurité (Entra ID)"]:::action

        Cache -->|"Requête HTTP Sécurisée"| API
        API --- Sec
        API --> DB
        DB -.->|"Déclencheur (Trigger)"| PA
    end

    %% Retour de la donnée
    API -->|"Réponse JSON (200 OK)"| PNP
    PNP -->|"Données formatées"| SPFx
```

### 🛠️ Comment l'importer dans Draw.io ?
Vous ne pouvez pas générer directement un fichier `.drawio` ou `.png` brut par texte, **mais Draw.io comprend parfaitement ce code !**

1. Ouvrez [Draw.io](https://app.diagrams.net/)
2. Dans le menu en haut, cliquez sur **Arrange** (Organiser) > **Insert** (Insérer) > **Advanced** (Avancé) > **Mermaid...**
3. **Copiez le bloc de code `mermaid` ci-dessus** (de `graph TD` jusqu'à la dernière flèche) et collez-le dans la fenêtre de Draw.io.
4. Cliquez sur **Insert** (Insérer).
5. Magie ✨ ! Draw.io va générer instantanément les boîtes et les flèches modifiables. Vous pourrez ensuite l'exporter en PNG !
