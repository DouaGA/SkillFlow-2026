/**
 * 🚀 QUICK START - DUAL PROJECT BUILD & DEPLOYMENT
 * ================================================================================================
 * Build both 04_SPFx and navbar projects
 * ================================================================================================
 */

# Dual Project Build & Deployment Guide

## 📍 FOLDER STRUCTURE

```
SKILLFLOW_IA_2026/
├── 04_SPFx/              ← Project 1: WebParts
├── navbar/               ← Project 2: Extensions
└── [other folders]
```

---

## 🔨 BUILD PROJECT 1: 04_SPFx (WebParts)

### Step 1: Navigate to 04_SPFx
```powershell
cd C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx
```

### Step 2: Install Dependencies
```powershell
npm install
```

**Expected**: Downloads packages (takes 2-5 min)

### Step 3: Clean Build
```powershell
npm run build
```

**Expected Output**:
```
✅ build completed successfully
✅ bundles created
✅ Employee, Manager, Formateur, RH, Admin portals compiled
```

### Step 4: Test Locally (Optional)
```powershell
npm run serve
```

**Expected**:
- Dev server starts on localhost:4321
- Can access webparts in test page
- F12 console shows no errors
- Services initialize: ✅ PnPService initialized

### Step 5: Package for Deployment
```powershell
npm run package -- --ship
```

**Expected**:
- Creates `solution/skillflow-employes.sppkg`
- File ready for App Catalog upload

**Result**: ✅ 04_SPFx.sppkg created

---

## 🔨 BUILD PROJECT 2: navbar (Extensions)

### Step 1: Navigate to navbar
```powershell
cd C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\navbar
```

### Step 2: Install Dependencies
```powershell
npm install
```

**Expected**: Downloads packages (takes 2-5 min)

### Step 3: Clean Build
```powershell
npm run build
```

**Expected Output**:
```
✅ build completed successfully
✅ SkillFlowNav extension compiled
✅ NavHeader component processed
✅ Localization files processed (EN, FR)
```

### Step 4: Test Locally (Optional)
```powershell
npm run serve
```

**Expected**:
- Dev server starts on localhost:4322 (or auto-assigned port)
- Orange navigation bar appears at top
- 5 portal links visible: Employé, Manager, RH, Formateur, Admin
- User profile & logout buttons visible
- F12 console shows: ✅ SkillFlowNav initialized successfully

### Step 5: Package for Deployment
```powershell
npm run package -- --ship
```

**Expected**:
- Creates `sharepoint/solution/skillflow-navbar.sppkg`
- File ready for App Catalog upload

**Result**: ✅ navbar.sppkg created

---

## 📦 DEPLOYMENT TO SHAREPOINT

### Upload to App Catalog

**For 04_SPFx.sppkg**:
1. Go to: https://[tenant]-admin.sharepoint.com/sites/appcatalog
2. Click "New" → Upload
3. Select `solution/skillflow-employes.sppkg` from 04_SPFx folder
4. Click "Deploy"
5. Wait 5-10 minutes for deployment

**For navbar.sppkg**:
1. Go to: https://[tenant]-admin.sharepoint.com/sites/appcatalog
2. Click "New" → Upload
3. Select `sharepoint/solution/skillflow-navbar.sppkg` from navbar folder
4. Click "Deploy"
5. Wait 5-10 minutes for deployment

### Activate on Site Collection

**For SkillFlow WebParts**:
1. Go to your site collection
2. Site Settings → Apps
3. Click "Add an app"
4. Find "SkillFlow"
5. Click to install
6. Wait for installation
7. Add webparts to pages (from "+" menu)

**For SkillFlow NavBar**:
1. Go to your site collection
2. Site Settings → Apps
3. Click "Add an app"
4. Find "SkillFlow Navigation Extensions"
5. Click to install
6. Wait for installation
7. Extension auto-activates
8. **Orange navigation bar should appear at top of all pages** ✅

---

## ✅ VERIFICATION

### Verify 04_SPFx WebParts
1. Open site page with webpart
2. Should see portal content (Employee, Manager, etc.)
3. F12 Console:
   ```javascript
   import { BackendVerification } from '@/shared/services';
   await BackendVerification.runFullDiagnostics();
   // Should show all services PASS ✅
   ```
4. Try creating a demande
5. Verify it appears in SharePoint list

### Verify navbar Extension
1. Open any SharePoint page in site
2. Look at TOP of page
3. Should see: **Orange gradient bar** with:
   - Logo: "SF SkillFlow" (left)
   - Links: Employé, Manager, RH, Formateur, Admin (center)
   - User profile & Logout buttons (right)
4. Click each link - should navigate to respective portal
5. Mobile check: Links hide on mobile (responsive) ✅

### Both Together
1. Open Employee Portal page
2. Navigation bar at top (from navbar extension)
3. Portal content in middle (from 04_SPFx webpart)
4. Both working simultaneously ✅

---

## 🔍 TROUBLESHOOTING

### 04_SPFx Build Error
```powershell
# Problem: npm run build fails

# Solution:
npm run clean
npm install
npm run build

# If still failing:
# Check tsconfig.json has correct paths
# Verify no extensions references remain
```

### navbar Build Error
```powershell
# Problem: npm run build fails

# Solution:
npm run clean  
npm install
npm run build

# If still failing:
# Check config/config.json references extensions/
# Verify manifest files exist
```

### Extensions Not Showing in SharePoint
```
1. Check deployment completed (App Catalog status)
2. Go to Site Settings → Manage Site Packages
3. Verify "SkillFlow Navigation Extensions" is listed
4. Hard refresh browser: Ctrl+Shift+R
5. Clear cache: F12 → Storage → Clear All
6. Reload page
7. Check F12 Console for errors
```

### WebParts Not Loading
```
1. Check deployment completed (App Catalog status)
2. Go to Site Settings → Manage Site Packages  
3. Verify "SkillFlow" app is in list
4. Go to page, click "+" to add webpart
5. Search for "Employee", "Manager", etc.
6. Select and add to page
7. Check F12 Console for errors
```

---

## 📊 BUILD SUMMARY

### 04_SPFx WebParts

| Step | Command | Output |
|------|---------|--------|
| 1 | cd 04_SPFx | Navigate |
| 2 | npm install | Dependencies |
| 3 | npm run build | Compile webparts |
| 4 | npm run serve | Test locally (optional) |
| 5 | npm run package -- --ship | Create skillflow-employes.sppkg |

### navbar Extensions

| Step | Command | Output |
|------|---------|--------|
| 1 | cd ../navbar | Navigate |
| 2 | npm install | Dependencies |
| 3 | npm run build | Compile extensions |
| 4 | npm run serve | Test locally (optional) |
| 5 | npm run package -- --ship | Create skillflow-navbar.sppkg |

---

## ⏱️ TIME ESTIMATES

| Task | Duration |
|------|----------|
| 04_SPFx npm install | 3-5 min |
| 04_SPFx npm build | 2-3 min |
| 04_SPFx npm package | 1-2 min |
| navbar npm install | 3-5 min |
| navbar npm build | 2-3 min |
| navbar npm package | 1-2 min |
| Upload both to App Catalog | 2 min |
| Deployment (2 × 5-10 min) | 10-20 min |
| Activation on site | 5 min |
| Verification | 10 min |
| **TOTAL** | **45-70 min** |

---

## 🎯 SUCCESS CHECKLIST

Before considering deployment complete:

- [ ] 04_SPFx `npm run build` succeeded
- [ ] 04_SPFx `npm run serve` shows all portals ✅
- [ ] 04_SPFx backend diagnostics all PASS ✅
- [ ] skillflow-employes.sppkg created ✅
- [ ] navbar `npm run build` succeeded
- [ ] navbar `npm run serve` shows orange nav bar ✅
- [ ] navbar all 5 portal links work ✅
- [ ] skillflow-navbar.sppkg created ✅
- [ ] Both .sppkg files uploaded to App Catalog
- [ ] Deployme completed (status = "Deployed")
- [ ] Both apps installed on site collection
- [ ] Orange nav bar visible on all pages ✅
- [ ] WebParts load without errors ✅
- [ ] Backend services initialize ✅
- [ ] Both solutions active simultaneously ✅

---

## 📝 NEXT STEPS

1. **Build 04_SPFx**: `cd 04_SPFx && npm install && npm run build`
2. **Build navbar**: `cd ../navbar && npm install && npm run build`
3. **Package both**: `npm run package -- --ship` (in each)
4. **Get .sppkg files**: 
   - 04_SPFx: `04_SPFx/solution/skillflow-employes.sppkg`
   - navbar: `navbar/sharepoint/solution/skillflow-navbar.sppkg`
5. **Upload both to App Catalog**
6. **Install on site collection**
7. **Verify both active**

---

**Status**: Ready for deployment
**Architecture**: ✅ Dual project (clean separation)
**Next**: Run builds!

