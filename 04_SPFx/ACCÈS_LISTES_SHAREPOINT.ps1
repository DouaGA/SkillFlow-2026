# ============================================================================
# SKILLFLOW - SharePoint Lists & Columns Verification Script
# Compatible avec PowerShell 5.1+ via REST API ou PnP
# ============================================================================

# Tu peux exécuter ce script en ouvrant PowerShell 7 Terminal
# Ou tu peux utiliser les commandes ci-dessous directement dans ta console

Write-Host "🔍 SKILLFLOW - VÉRIFICATION COMPLÈTE DES LISTES" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host ""

# ============================================================================
# SCRIPT D'ACCÈS AUX LISTES - À EXÉCUTER
# ============================================================================

# Option 1: Si tu utilises VS Code avec PnP connecté
Write-Host "📌 Option 1: Si PnP est déjà connecté, exécute:" -ForegroundColor Yellow
Write-Host ""
Write-Host @"
# Importer et connecter
Import-Module PnP.PowerShell -Force
Connect-PnPOnline -Url 'https://ymi6b.sharepoint.com/sites/SkillFlow' -Interactive

# Lister TOUTES les listes
`$lists = Get-PnPList | Where-Object {-not `$_.Hidden}
`$lists | Select-Object Title, ItemCount | Format-Table -AutoSize

# Pour CHAQUE liste, lister les colonnes
foreach (`$list in `$lists) {
    Write-Host "📋 Colonnes de: `$($list.Title)" -ForegroundColor Green
    Get-PnPField -List `$list.Title | Select-Object Title, TypeDisplayName, Required | Format-Table -AutoSize
    Write-Host ""
}
"@

Write-Host ""
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host ""

# Option 2: Via REST API (fonctionne avec PowerShell 5.1)
Write-Host "📌 Option 2: Via REST API (PowerShell 5.1+):" -ForegroundColor Yellow
Write-Host ""
Write-Host @"
# Tu DOIS UPDATER ces valeurs:
`$siteUrl = 'https://ymi6b.sharepoint.com/sites/SkillFlow'
`$userName = 'ton.email@company.com'
`$password = 'TA_PASSWORD' # Ou utiliser (Get-Credential)
`$credentials = New-Object System.Management.Automation.PSCredential(`$userName, (ConvertTo-SecureString `$password -AsPlainText -Force))

# Récupérer toutes les listes via REST
`$headers = @{Authorization = 'Bearer ' + (MyGetToken `$siteUrl `$credentials)}
`$uri = "`$siteUrl/_api/web/lists"
`$response = Invoke-RestMethod -Uri `$uri -Headers `$headers -Method Get
`$response.value | Where-Object {-not `$_.Hidden} | Select-Object Title, ItemCount

# Pour chaque liste, récupérer les colonnes
foreach (`$list in `$response.value) {
    Write-Host "📋 Colonnes de: `$($list.Title)"
    `$fieldsUri = "`$siteUrl/_api/web/lists/GetByTitle('$($list.Title)')/fields"
    `$fieldsResponse = Invoke-RestMethod -Uri `$fieldsUri -Headers `$headers -Method Get
    `$fieldsResponse.value | Select-Object Title, TypeDisplayName
    Write-Host ""
}
"@

Write-Host ""
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host ""

# Option 3: LISTE MANUELLE À COMPLÉTER
Write-Host "📌 Option 3: Ou fournis juste cette info et je vais analyser:" -ForegroundColor Yellow
Write-Host ""
Write-Host @"
Pour CHAQUE liste que tu as créée, dis-moi:
1. ✅ Nom de la liste
2. ✅ Les colonnes (Name + Type)
3. ✅ Si c'est un Lookup, vers quelle liste elle pointe

EXEMPLE:
Département:
  ├─ Title (Text)
  ├─ Manager (Text)
  └─ Budget (Number)

Employes:
  ├─ Title (Text)
  ├─ Email (Text)
  ├─ DepartementId (Lookup → Departements.Title)
  └─ ManagerId (Lookup → Employes.Title)
"@

Write-Host ""
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host "✅ EXÉCUTE L'UNE DE CES OPTIONS ET PARTAGE LE RÉSULTAT" -ForegroundColor Green
