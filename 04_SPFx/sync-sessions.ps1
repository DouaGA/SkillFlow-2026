$siteUrl = "https://yml6b.sharepoint.com/sites/SkillFlow"

Write-Host "===== SYNC: Demandes Formation > Sessions =====" -ForegroundColor Cyan
Write-Host ""

if (-not (Get-Module -ListAvailable -Name "PnP.PowerShell")) {
    Write-Host "Installation de PnP.PowerShell..." -ForegroundColor Yellow
    Install-Module -Name "PnP.PowerShell" -Force -AllowClobber -Scope CurrentUser
}
Import-Module "PnP.PowerShell" -Force

Write-Host "Connexion a SharePoint..." -ForegroundColor Cyan
Connect-PnPOnline -Url $siteUrl -UseWebLogin -ErrorAction Stop
Write-Host "Connecte" -ForegroundColor Green
Write-Host ""

Write-Host "Etape 1: Lecture des demandes..." -ForegroundColor Yellow

$demandes = @(Get-PnPListItem -List "DemandesFormation" -PageSize 500 | Where-Object { $_["Statut"] -in @("Validée RH", "Approuvée RH", "Approuvee RH", "Validee RH") })

Write-Host "Trouve: $($demandes.Count) demande(s) approuvee/valide RH" -ForegroundColor Green
Write-Host ""

if ($demandes.Count -eq 0) {
    Write-Host "Aucune demande a traiter." -ForegroundColor Yellow
    Disconnect-PnPOnline
    exit
}

Write-Host "Etape 2: Creation des sessions..." -ForegroundColor Yellow

$createdCount = 0

foreach ($demande in $demandes) {
    $demandeId = $demande.Id
    $formation = $demande["Title"]
    $formateur = $demande["ManagerNom"]
    $formateur_id = $demande["ManagerId"]
    $statut_demande = $demande["Statut"]
    
    if (-not $formation -or -not $formateur_id) {
        continue
    }
    
    $dateNow = Get-Date -Format "yyyyMMdd"
    $formPrefix = if ($formation.Length -gt 3) { $formation.Substring(0, 3).ToUpper() } else { $formation.ToUpper() }
    $sessionCode = "S-$formPrefix-$dateNow-$demandeId"
    
    $existingSessions = @(Get-PnPListItem -List "Sessions" -PageSize 500 | Where-Object { $_["Title"] -eq $sessionCode })
    
    if ($existingSessions.Count -gt 0) {
        continue
    }
    
    $formateurIdNum = [int]$formateur_id
    if ($formateurIdNum -lt 1) {
        continue
    }
    
    try {
        $sessionData = @{
            "Title" = $sessionCode
            "FormationTitre" = $formation
            "FormateurIdId" = $formateurIdNum
            "FormateurNom" = $formateur
            "Statut" = "Proposee"
            "DateDebut" = (Get-Date -Format "yyyy-MM-ddT00:00:00Z")
            "DateFin" = (Get-Date -Format "yyyy-MM-ddT00:00:00Z")
            "HeureDebut" = "09:00"
            "HeureFin" = "17:00"
            "PlacesMax" = 15
            "PlacesOccupees" = 0
            "Salle" = "A definir"
        }
        
        Add-PnPListItem -List "Sessions" -Values $sessionData | Out-Null
        Write-Host "   OK: $sessionCode ($formation - $formateur)" -ForegroundColor Green
        $createdCount++
        
    } catch {
        Write-Host "   ERREUR: $_" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "Sessions creees: $createdCount" -ForegroundColor Cyan
Write-Host ""
Write-Host "SYNC COMPLETE!" -ForegroundColor Green
Disconnect-PnPOnline
