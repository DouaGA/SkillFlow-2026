# ========================================
# SKILLFLOW NAVBAR DEPLOYMENT SCRIPT
# SPFx Application Customizer
# ========================================

# Import PnP Module
Write-Host "Importing PnP.PowerShell module..." -ForegroundColor Yellow
try {
    Import-Module -Name PnP.PowerShell -ErrorAction Stop
    Write-Host "SUCCESS: PnP.PowerShell module loaded" -ForegroundColor Green
} catch {
    Write-Host "WARNING: Module not installed. Installing..." -ForegroundColor Yellow
    Install-Module -Name PnP.PowerShell -Repository PSGallery -Force -AllowClobber -Scope CurrentUser
    Import-Module -Name PnP.PowerShell
    Write-Host "SUCCESS: PnP.PowerShell module installed and loaded" -ForegroundColor Green
}

# Configuration
$TenantUrl = "https://yml6b.sharepoint.com"
$SiteUrl = "$TenantUrl/sites/skillflow"
$PackagePath = "C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\navbar\sharepoint\solution\skillflow-navbar.sppkg"
$ComponentId = "618e472d-872f-4a9c-a1d2-763459c01f82"
$AppCatalogUri = "$TenantUrl/sites/appcatalog"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "SKILLFLOW NAVBAR DEPLOYMENT" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Upload to App Catalog
Write-Host "Step 1: Uploading package to App Catalog..." -ForegroundColor Yellow
try {
    Connect-PnPOnline -Url $AppCatalogUri -Interactive
    Add-PnPApp -Path $PackagePath -Scope Tenant -Publish
    Write-Host "SUCCESS: Package uploaded and published!" -ForegroundColor Green
    Write-Host "File: $PackagePath" -ForegroundColor Gray
} catch {
    Write-Host "ERROR uploading to App Catalog: $_" -ForegroundColor Red
    exit 1
}

# Step 2: Connect to SkillFlow site
Write-Host ""
Write-Host "Step 2: Connecting to SkillFlow site..." -ForegroundColor Yellow
try {
    Connect-PnPOnline -Url $SiteUrl -Interactive
    Write-Host "SUCCESS: Connected to $SiteUrl" -ForegroundColor Green
} catch {
    Write-Host "ERROR connecting to SkillFlow site: $_" -ForegroundColor Red
    exit 1
}

# Step 3: Check if extension is already installed
Write-Host ""
Write-Host "Step 3: Checking extension status..." -ForegroundColor Yellow
$existingAction = Get-PnPCustomAction -Scope Site | Where-Object { $_.ClientSideComponentId -eq $ComponentId }

if ($existingAction) {
    Write-Host "WARNING: Extension already exists. Removing old version..." -ForegroundColor Yellow
    Remove-PnPCustomAction -Identity $existingAction.Id -Scope Site -Force
    Write-Host "SUCCESS: Old version removed" -ForegroundColor Green
}

# Step 4: Install Application Customizer
Write-Host ""
Write-Host "Step 4: Installing Application Customizer..." -ForegroundColor Yellow
try {
    $customAction = Add-PnPCustomAction -Scope Site `
        -Name "SkillFlowNav" `
        -Title "SkillFlow Navigation" `
        -Location "ClientSideExtension.ApplicationCustomizer" `
        -ClientSideComponentId $ComponentId `
        -ClientSideComponentProperties '{}'
    
    Write-Host "SUCCESS: Application Customizer installed!" -ForegroundColor Green
    Write-Host "ID: $($customAction.Id)" -ForegroundColor Gray
} catch {
    Write-Host "ERROR installing Application Customizer: $_" -ForegroundColor Red
    exit 1
}

# Step 5: Verification
Write-Host ""
Write-Host "Step 5: Verifying installation..." -ForegroundColor Yellow
$verifyAction = Get-PnPCustomAction -Scope Site | Where-Object { $_.Name -eq "SkillFlowNav" }
if ($verifyAction) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "DEPLOYMENT COMPLETED SUCCESSFULLY!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next Steps:" -ForegroundColor Cyan
    Write-Host "1. Go to: $SiteUrl" -ForegroundColor Gray
    Write-Host "2. Press Ctrl+F5 to clear browser cache" -ForegroundColor Gray
    Write-Host "3. The navbar should appear with 5 portals and sub-tabs" -ForegroundColor Gray
} else {
    Write-Host "ERROR: Verification failed - Extension not found!" -ForegroundColor Red
    exit 1
}
