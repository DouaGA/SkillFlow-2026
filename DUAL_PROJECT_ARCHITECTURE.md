 * 🏗️ SKILLFLOW DUO-PROJECT ARCHITECTURE (EXPERT EDITION)
 * ================================================================================================
 * Two separate SPFx projects at same hierarchy level + Cloud IA Microservices
 * Date: May 21, 2026 | Production Ready
 * ================================================================================================
 */

# SkillFlow Dual Project Architecture

## 📁 FOLDER STRUCTURE (FINAL)

```
SKILLFLOW_IA_2026/
├── 02_MODELES/                 ← Microservices IA (OCR, Sentinel, LLM v3)
│   ├── skillflow_clean_v3/     ✅ New LLM Engine (Clean Architecture)
│   ├── M4_SECURITE/            ✅ SkillGuard Sentinel (Security Layer)
│   └── M3_ANALYSE/             ✅ OCR Analysis Service
├── 04_SPFx/                    ← Project 1: WebParts + Shared Services
│   ├── src/
│   │   ├── webparts/           ✅ Employee, Manager, Formateur, RH, Admin portals
│   │   ├── shared/             ✅ 56 Services, hooks, context, UI Components
│   │   └── index.ts
├── 05_VECTOR_SERVICE/          ← RAG Engine (FAISS)
├── navbar/                     ← Project 2: Extensions (separate)
└── Rapport_LaTeX/              ← PFE Documentation (v3)
```

---

## ✅ PROJECT SEPARATION

### **Project 1: 04_SPFx** (Web Parts + Backend)
```json
{
  "name": "skillflow-employes-client-side-solution",
  "scope": "WebParts and Shared Services",
  "components": [
    "EmployeePortal",
    "ManagerPortal",
    "FormateurPortal",
    "RhPortal",
    "AdminFormationPortal"
  ],
  "services": 56,
  "ai_integration": "Direct Cloud (Sentinel/HuggingFace)",
}
```

**Purpose**:
- ✅ Web part deployment (portals)
- ✅ Shared service layer
- ✅ React components & hooks
- ✅ SharePoint context management

**Output**: `solution/skillflow-employes.sppkg`

---

### **Project 2: navbar** (Extensions)
```json
{
  "name": "skillflow-navbar",
  "scope": "Global Navigation Extensions",
  "components": [
    "SkillFlowNavApplicationCustomizer (global header)"
  ],
  "build": "npm run build",
  "serve": "npm run serve",
  "package": "npm run package"
}
```

**Purpose**:
- ✅ Global extension deployment
- ✅ Application customization
- ✅ Site-wide navigation
- ✅ Independent version control

**Output**: `sharepoint/solution/skillflow-navbar.sppkg`

---

## 🚀 BUILD & DEPLOYMENT

### Build 04_SPFx (WebParts)

```bash
cd C:\...\SKILLFLOW_IA_2026\04_SPFx

# Install dependencies
npm install

# Build and test
npm run build           # Compile TypeScript + WebParts
npm run serve          # Local test server

# Package for deployment
npm run package -- --ship

# Output: solution/skillflow-employes.sppkg
```

### Build navbar (Extensions)

```bash
cd C:\...\SKILLFLOW_IA_2026\navbar

# Install dependencies
npm install

# Build and test
npm run build          # Compile TypeScript + Extensions
npm run serve         # Local test server

# Package for deployment
npm run package -- --ship

# Output: sharepoint/solution/skillflow-navbar.sppkg
```

### Deploy Both Projects

**Step 1: Deploy WebParts (04_SPFx)**
```
1. Upload skillflow-employes.sppkg to App Catalog
2. Click "Deploy"
3. Wait for deployment (5-10 min)
4. Add app to site collection
5. Activate Web Parts
```

**Step 2: Deploy Extensions (navbar)**
```
1. Upload skillflow-navbar.sppkg to App Catalog
2. Click "Deploy"
3. Wait for deployment (5-10 min)
4. Add app to site collection
5. Extension auto-activates on all pages
6. Orange navigation bar appears at top
```

**Result**: Both solutions active, extensions + webparts working together

---

## 🔗 INTER-PROJECT INTEGRATION

### How They Work Together

```
User Opens SharePoint Site
    ↓
navbar Extension (Global Header) Loads First
    - Renders orange navigation bar at PlaceholderName.Top
    - Shows portal links (Employee, Manager, RH, Trainer, Admin)
    ↓
User Clicks Portal Link
    ↓
04_SPFx WebPart (Portal Page) Loads
    - Renders portal-specific content
    - Initializes services (PnPService, DemandeService, etc.)
    - Communicates with SharePoint Lists
    ↓
Both Working Together ✅
- Global navigation always visible
- Portal content functional
- Services initialized in webpart context
```

### Data Flow
```
navbar Extension → PlaceholderName.Top (header)
     + 
04_SPFx WebPart → PlaceholderName.ContentArea (portal)
     =
Complete Portal Experience ✅
```

---

## 🛡️ Microservice Sécurité & IA (Cloud)

> **Sentinel (SkillGuard)** : Hébergé sur **Render**
> **OCR / Vector / LLM v3** : Hébergé sur **Hugging Face**

Les services SPFx communiquent directement avec ces endpoints de production sans passer par un backend local.

### 🛡️ Sentinel SkillGuard
- **Rôle** : Pare-feu IA, filtrage de contenu, détection d'injections.
- **Service** : `shared/services/AIService.ts`
- **URL** : `https://skillflow-sentinel-1.onrender.com/api/secure-chat`

### 👁️ OCR Microservice
- **Rôle** : Analyse intelligente de certificats et extraction de compétences.
- **Service** : `shared/services/OcrService.ts`
- **URL** : `https://dgalai-skillflow-ocr.hf.space/api/analyser`

### 🧠 LLM Generation Engine (v3)
- **Rôle** : Génération de cours, exercices et supports pédagogiques.
- **Localisation** : `02_MODELES/skillflow_clean_v3/skillflow_clean`
- **Iframe URL** : `https://dgalai-skillflow.hf.space`

---

## 🤖 Microservice IA & Modèles — `02_MODELES/`

### 📂 Structure v3 Clean Architecture
```
02_MODELES/
├── skillflow_clean_v3/           ← PRODUCTION (app.py Streamlit)
│   └── skillflow_clean/          ← Moteur de génération pédagogique LLM
│       ├── app.py                ← Point d'entrée Streamlit
│       ├── core/                 ← Logique métier (LLM, Voice, PDF, PPTX)
│       └── data/                 ← Datasets et cours réels
├── M4_SECURITE/                  ← Sentinel Layer Logic
└── M3_ANALYSE/                   ← OCR Patterns & Logic
```

---

## 📋 CONFIGURATION FILES

### 04_SPFx/config/config.json
```json
{
  "bundles": {
    "employee-portal-web-part": {...},
    "manager-portal-web-part": {...},
    "formateur-portal-web-part": {...},
    "rh-portal-web-part": {...},
    "admin-formation-portal-web-part": {...}
  }
}
```
**Note**: NO extensions bundle (webparts only)

### navbar/config/config.json
```json
{
  "bundles": {
    "skillflow-nav-bundle": {
      "components": [{
        "entrypoint": "./lib/extensions/skillFlowNav/SkillFlowNavApplicationCustomizer.js",
        "manifest": "./extensions/skillFlowNav/skillFlowNavApplicationCustomizer.manifest.json"
      }]
    }
  }
}
```
**Note**: Extensions bundle ONLY

---

## 🔄 VERSION MANAGEMENT

### Independent Versioning

```
04_SPFx Version        navbar Version
v1.0.0.0   -------     v1.0.0.0
v1.0.0.1   ───────     v1.0.0.0  (WebPart update)
v1.0.0.1   ───────     v1.0.1.0  (Extension update)
v1.1.0.0   ───────     v1.0.1.0  (Major webpart update)
```

**Benefits**:
- ✅ Deploy webparts without affecting extensions
- ✅ Update navigation independently
- ✅ Different release cycles
- ✅ Easier rollback if needed

---

## 🛠️ TROUBLESHOOTING

### 04_SPFx Build Fails
```bash
cd 04_SPFx
npm run clean
npm install
npm run build
```

### navbar Build Fails
```bash
cd navbar
npm run clean
npm install
npm run build
```

### Extensions Not Showing
1. Verify navbar solution deployed
2. Go to Site Settings → Manage Site Packages
3. Check if SkillFlow Navbar is in list
4. If not, add it from App Catalog
5. Clear browser cache (F12 → Storage)
6. Hard refresh (Ctrl+Shift+R)

### WebParts Not Loading
1. Verify 04_SPFx solution deployed
2. Go to Site Settings → Manage Site Packages
3. Add SkillFlow app if missing
4. Add webpart to page from "+" menu
5. Check console (F12) for errors

---

## 📊 PROJECT COMPARISON

| Aspect | 04_SPFx | navbar |
|--------|---------|--------|
| **Type** | WebParts + Services | Extensions |
| **Components** | 5 portals | 1 customizer |
| **Purpose** | Business logic | Navigation |
| **Deployment** | Per site | Global |
| **Config** | WebParts only | Extensions only |
| **Version** | Independent | Independent |
| **Folder** | `src/webparts/` | `extensions/` |
| **Output** | .sppkg | .sppkg |

---

## ✨ BENEFITS OF DUAL-PROJECT ARCHITECTURE

1. ✅ **Separation of Concerns**
   - WebParts handle business logic
   - Extensions handle UI chrome

2. ✅ **Independent Deployment**
   - Update nav without redeploying portals
   - Deploy portals without affecting nav

3. ✅ **Cleaner Builds**
   - 04_SPFx only compiles webparts (faster)
   - navbar only compiles extensions (focused)

4. ✅ **Easier Maintenance**
   - Less dependencies in each project
   - Clearer responsibility areas

5. ✅ **Scalability**
   - Add more extensions to navbar project
   - Add more webparts to 04_SPFx project

6. ✅ **Version Control**
   - Each project can have own git branch
   - Independent release management

---

## 📦 DEPLOYMENT CHECKLIST

Before deploying to production:

### 04_SPFx
- [ ] `npm run build` succeeds
- [ ] `npm run serve` shows all 5 portals
- [ ] Services initialize without errors
- [ ] CRUD operations work (F12 console test)
- [ ] List data loads correctly
- [ ] No 404 errors in console

### navbar
- [ ] `npm run build` succeeds
- [ ] `npm run serve` shows orange nav bar
- [ ] All 5 portal links work
- [ ] Responsive on mobile
- [ ] User profile button visible
- [ ] No extension errors in console

### Both Together
- [ ] Both .sppkg files created
- [ ] Deployed to dev App Catalog first
- [ ] Tested on dev site
- [ ] No conflicts between solutions
- [ ] Both active simultaneously
- [ ] All features functional

---

## 🎯 SUMMARY

**Final Architecture**:
```
SKILLFLOW_IA_2026/
├── 04_SPFx/     ← Portals + Cloud Services (5 webparts, 56 services)
├── navbar/      ← Navigation Extension (Global)
├── 02_MODELES/  ← IA Engine (Clean v3) + Sentinel + OCR
└── 05_VECTOR/   ← Vector Engine (RAG)
```

**Separate but Integrated**:
- Both deploy to same SharePoint site
- navbar extension loads first (top placeholder)
- 04_SPFx webparts load in content area
- Services initialize from webpart context
- Data flows seamlessly

**Independent Deployment**:
- Update navbar without redeploying portals
- Deploy new portal without affecting nav
- Different version numbers possible
- Rollback one without affecting other

---

**Status**: ✅ ARCHITECTURE READY
**Next Step**: Run builds for both projects to verify

