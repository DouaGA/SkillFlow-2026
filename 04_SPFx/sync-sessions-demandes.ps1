# ================================================================
# sync-sessions-demandes.ps1
# 
# Synchronise les DemandesFormation "Valide RH" vers Sessions list
# Cree automatiquement les sessions proposees aux formateurs
# 
# Usage: .\sync-sessions-demandes.ps1
# ================================================================

$siteUrl = "https://yml6b.sharepoint.com/sites/SkillFlow"

Write-Host "===== SYNC: Demandes Formation > Sessions =====" -ForegroundColor Cyan
Write-Host ""

if (-not (Get-Module -ListAvailable -Name "PnP.PowerShell")) {
    Write-Host "Installation de PnP.PowerShell..." -ForegroundColor Yellow
    Install-Module -Name "PnP.PowerShell" -Force -AllowClobber -Scope CurrentUser
}
Import-Module "PnP.PowerShell"

Write-Host "Connexion a SharePoint..." -ForegroundColor Cyan
Connect-PnPOnline -Url $siteUrl -UseWebLogin -ErrorAction Stop
Write-Host "Connecte a $siteUrl" -ForegroundColor Green
Write-Host ""

Write-Host "Etape 1: Lecture des demandes Valides RH..." -ForegroundColor Yellow

$demandesQuery = "<View><Query><Where><Eq><FieldRef Name='Statut'/><Value Type='Text'>Validee RH</Value></Eq></Where></Query></View>"
$demandes = @(Get-PnPListItem -List "DemandesFormation" -Query $demandesQuery -ErrorAction SilentlyContinue)

if ($demandes.Count -eq 0) {
    Write-Host "Aucune demande 'Valide RH' trouvee." -ForegroundColor Yellow
    exit
}

Write-Host "Trouve: $($demandes.Count) demande(s)" -ForegroundColor Green
Write-Host ""

Write-Host "Etape 2: Creation des sessions..." -ForegroundColor Yellow

$createdCount = 0
$skippedCount = 0

foreach ($demande in $demandes) {
    $demandeId = $demande.Id
    $formation = $demande["Title"]
    $formation_id = $demande["FormationId"]
    $formateur = $demande["ManagerNom"]
    $formateur_id = $demande["ManagerId"]
    
    $dateNow = Get-Date -Format "yyyyMMdd"
    $formPrefix = if ($formation.Length -gt 3) { $formation.Substring(0, 3).ToUpper() } else { $formation.ToUpper() }
    $sessionCode = "S-$formPrefix-$dateNow-$demandeId"
    
    $existingQuery = "<View><Query><Where><Eq><FieldRef Name='Title'/><Value Type='Text'>$sessionCode</Value></Eq></Where></Query></View>"
    $existingSession = @(Get-PnPListItem -List "Sessions" -Query $existingQuery -ErrorAction SilentlyContinue)
    
    if ($existingSession.Count -gt 0) {
        Write-Host "   Session existe deja: $sessionCode" -ForegroundColor Yellow
        $skippedCount++
        continue
    }
    
    $formateurIdNum = [int]$formateur_id
    if ($formateurIdNum -lt 1) {
        Write-Host "   Erreur: Formation $formation (ID formateur invalide)" -ForegroundColor Red
        $skippedCount++
        continue
    }
    
    try {
        $sessionData = @{
            "Title" = $sessionCode
            "FormationId" = [int]$formation_id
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
            "AdminNotes" = "Auto: Demande #$demandeId"
            "DateProposed" = (Get-Date -Format "yyyy-MM-ddT00:00:00Z")
            "RequestStatus" = "pending"
        }
        
        Add-PnPListItem -List "Sessions" -Values $sessionData | Out-Null
        Write-Host "   OK Session: $sessionCode (Formation: $formation, Formateur: $formateur)" -ForegroundColor Green
        $createdCount++
        
    } catch {
        Write-Host "   ERREUR: $_" -ForegroundColor Red
        $skippedCount++
    }
}

Write-Host ""
Write-Host "RESUME:" -ForegroundColor Cyan
Write-Host "   Sessions creees: $createdCount" -ForegroundColor Green
Write-Host "   Sessions ignorees: $skippedCount" -ForegroundColor Yellow
Write-Host "   Total traite: $($demandes.Count)" -ForegroundColor White
Write-Host ""

Write-Host "Verification finale..." -ForegroundColor Yellow
$allSessions = @(Get-PnPListItem -List "Sessions" -ErrorAction SilentlyContinue)
$proposedSessions = @($allSessions | Where-Object { $_["Statut"] -eq "Proposee" })

Write-Host "   Total sessions: $($allSessions.Count)" -ForegroundColor White
Write-Host "   Sessions proposees: $($proposedSessions.Count)" -ForegroundColor Cyan

Write-Host ""
Write-Host "SYNC COMPLETE! Rechargez l'application." -ForegroundColor Green
Write-Host ""

Disconnect-PnPOnline
