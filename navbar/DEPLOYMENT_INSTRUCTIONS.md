# SKILLFLOW NAVBAR - DEPLOYMENT GUIDE

## Package Ready for Deployment

**Status**: ✅ Production package created successfully!

**File Location**: 
```
sharepoint/solution/skillflow-navbar.sppkg
```

**Package Details**:
- Component ID: `618e472d-872f-4a9c-a1d2-763459c01f82`
- Type: SPFx Application Customizer
- Scope: Site-level (SkillFlow site only)
- Version: 1.0.0

---

## Deployment Option 1: Automated PowerShell Script (Recommended)

### Prerequisites
- PowerShell 5.0+ 
- PnP.PowerShell module (auto-installed if missing)
- Microsoft 365 tenant admin access

### Steps

1. **Run the deployment script**:
   ```powershell
   cd "c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\navbar"
   .\DEPLOY.ps1
   ```

2. **When prompted**:
   - Click "Sign in" to authenticate with Microsoft 365
   - Use your admin account credentials
   - Grant consent to PnP PowerShell

3. **Monitor the output**:
   - Step 1: Uploads package to App Catalog
   - Step 2: Connects to SkillFlow site
   - Step 3: Removes any existing version
   - Step 4: Installs Application Customizer
   - Step 5: Verifies successful deployment

4. **Success indicator**:
   ```
   SUCCESS: Extension verified and active!
   Next Steps:
   1. Go to: https://yml6b.sharepoint.com/sites/skillflow
   2. Press Ctrl+F5 to clear browser cache
   3. The navbar should appear with 5 portals and sub-tabs
   ```

---

## Deployment Option 2: Manual SharePoint Admin Center

### Step 1: Upload Package to App Catalog

1. Go to: **https://yml6b.sharepoint.com/sites/appcatalog**
   (If this URL doesn't work, ask your tenant admin for the App Catalog site)

2. Click **"Distribute apps for SharePoint"**

3. Click **"New"** or **"Upload"**

4. Select file: `sharepoint/solution/skillflow-navbar.sppkg`

5. When prompted, check ✅ **"Trust Client-Side Solution"**

6. Click **"Deploy"**

### Step 2: Deploy to SkillFlow Site

1. Go to: **SharePoint Admin Center** → **Apps** → **My apps**

2. Find **"SkillFlow Navigation Extensions"** in the list

3. Click the **"..."** menu → **"Manage App"**

4. Under **"Deploy to Sites"**, select **"SkillFlow Site Only"**

5. Click **"Deploy"**

6. Wait for deployment to complete (1-2 minutes)

### Step 3: Verify Installation

1. Go to: **https://yml6b.sharepoint.com/sites/skillflow**

2. Press **Ctrl+F5** to clear cache

3. Look for the navy blue navigation bar at the top with:
   - Logo and "BEEXPERT" branding
   - 5 main portal buttons
   - Sub-tabs appearing underneath

4. If not visible:
   - Try different browser (Edge, Chrome)
   - Check browser console (F12) for errors
   - Clear all browser cache and cookies

---

## Deployment Option 3: PowerShell Commands (Manual)

If you prefer to run commands step-by-step:

```powershell
# Import PnP module
Import-Module PnP.PowerShell

# Configuration
$AppCatalogUrl = "https://yml6b.sharepoint.com/sites/appcatalog"
$SiteUrl = "https://yml6b.sharepoint.com/sites/skillflow"
$PackagePath = "C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\navbar\sharepoint\solution\skillflow-navbar.sppkg"
$ComponentId = "618e472d-872f-4a9c-a1d2-763459c01f82"

# Step 1: Connect and upload to App Catalog
Connect-PnPOnline -Url $AppCatalogUrl -Interactive
Add-PnPApp -Path $PackagePath -Scope Tenant -Publish
Write-Host "Package uploaded to App Catalog"

# Step 2: Connect to SkillFlow site
Connect-PnPOnline -Url $SiteUrl -Interactive

# Step 3: Install Application Customizer
Add-PnPCustomAction -Scope Site `
    -Name "SkillFlowNav" `
    -Title "SkillFlow Navigation" `
    -Location "ClientSideExtension.ApplicationCustomizer" `
    -ClientSideComponentId $ComponentId `
    -ClientSideComponentProperties '{}'

Write-Host "Application Customizer installed. Go to SkillFlow site and press Ctrl+F5"
```

---

## Troubleshooting

### Issue: "Extension not appearing after deployment"

**Solution**:
1. Press **Ctrl+F5** to fully clear cache (not just F5)
2. Try incognito/private browsing mode
3. Wait 2-3 minutes for CDN propagation
4. Check browser console (F12) for errors

### Issue: "Cannot connect to SharePoint"

**Solution**:
1. Verify your tenant URL: `https://yml6b.sharepoint.com`
2. Make sure you're using a Microsoft 365 admin account
3. Check your internet connection
4. Try a different browser

### Issue: "Target site does not exist"

**Solution**:
- Verify the SkillFlow site exists: https://yml6b.sharepoint.com/sites/skillflow
- Check that your account has site collection admin rights
- Ask your tenant admin to verify the site URL

### Issue: Deploy script says "Module not found"

**Solution**:
1. PowerShell may need restart. Close and reopen PowerShell
2. Manually run: `Install-Module -Name PnP.PowerShell -Scope CurrentUser`
3. Then run the deployment script again

---

## Post-Deployment Verification

### Check 1: Verify Extension is Active

```powershell
Connect-PnPOnline -Url "https://yml6b.sharepoint.com/sites/skillflow" -Interactive
Get-PnPCustomAction -Scope Site | Where-Object { $_.Name -eq "SkillFlowNav" }
```

Expected output should show the custom action details.

### Check 2: Visual Inspection

Navigate to: https://yml6b.sharepoint.com/sites/skillflow

You should see:
```
┌────────────────────────────────────────────────────┐
│ B BEEXPERT  [Employee] [Manager] [RH] [Trainer] [Admin] │
├────────────────────────────────────────────────────┤
│ [Accueil] [Demandes] [Profile] [Validateur]        │
└────────────────────────────────────────────────────┘
```

---

## Rollback / Uninstall

If you need to remove the navbar:

```powershell
Connect-PnPOnline -Url "https://yml6b.sharepoint.com/sites/skillflow" -Interactive

# Remove the custom action
Remove-PnPCustomAction -Identity "SkillFlowNav" -Scope Site -Force

Write-Host "Navbar has been removed from SkillFlow site"
```

---

## Support Information

**Package Details**:
- Built on: SPFx 1.20.0
- React: 16.13.1
- Component ID: 618e472d-872f-4a9c-a1d2-763459c01f82

**Navigation Structure**:
- 5 Main Portals with sub-tabs each
- Hierarchical navigation system
- Responsive design

For more help, check the BUILD_SUCCESS.md and README.md files.
