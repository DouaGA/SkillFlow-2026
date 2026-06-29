# ================================================================
# sync_sessions_from_demandes.ps1
# 
# Synchronise les DemandesFormation "Validée RH" vers Sessions list
# Crée automatiquement les sessions proposées aux formateurs
# 
# Usage: .\sync_sessions_from_demandes.ps1
# ================================================================

$siteUrl = "https://yml6b.sharepoint.com/sites/SkillFlow"

# ── SETUP ───────────────────────────────────────────────────────
Write-Host "`n===== SYNC: DemandesFormation (Validee RH) > Sessions (Proposee) =====" -ForegroundColor Cyan

# Installer PnP.PowerShell si manquant
if (-not (Get-Module -ListAvailable -Name "PnP.PowerShell")) {
    Write-Host "📦 Installation de PnP.PowerShell..." -ForegroundColor Yellow
    Install-Module -Name "PnP.PowerShell" -Force -AllowClobber -Scope CurrentUser
}
Import-Module "PnP.PowerShell"

# Connexion interactive
Write-Host "🔐 Connexion à SharePoint via le navigateur..." -ForegroundColor Cyan
Connect-PnPOnline -Url $siteUrl -UseWebLogin -ErrorAction Stop
Write-Host "✅ Connecté à $siteUrl`n" -ForegroundColor Green

# ────────────────────────────────────────────────────────────────
# STEP 1: Récupérer toutes les demandes "Validée RH"
# ────────────────────────────────────────────────────────────────

Write-Host "📋 STEP 1: Récupération des demandes validées RH..." -ForegroundColor Yellow

$demandesQuery = "<View><Query><Where><Eq><FieldRef Name='Statut'/><Value Type='Text'>Validée RH</Value></Eq></Where></Query></View>"
$demandes = Get-PnPListItem -List "DemandesFormation" -Query $demandesQuery -ErrorAction SilentlyContinue

if (-not $demandes) {
    Write-Host "   ⚠️  Aucune demande 'Validée RH' trouvée." -ForegroundColor Yellow
    Write-Host "   → Créez d'abord une demande et validez-la par RH." -ForegroundColor White
    exit
}

Write-Host "   ✅ Trouvé: $($demandes.Count) demande(s) validée(s) RH`n" -ForegroundColor Green

# ────────────────────────────────────────────────────────────────
# STEP 2: Pour chaque demande, créer une Session
# ────────────────────────────────────────────────────────────────

Write-Host "🔄 STEP 2: Création des sessions..." -ForegroundColor Yellow

$sessionCreatedCount = 0
$sessionSkippedCount = 0

foreach ($demande in $demandes) {
    $demandeId = $demande.Id
    $formation = $demande["Title"]
    $formation_id = $demande["FormationId"]
    $formateur = $demande["ManagerNom"]
    $formateur_email = $demande["ManagerEmail"]
    $formateur_id = $demande["ManagerId"]
    $department = $demande["Department"]
    
    $dateNow = Get-Date -Format "yyyyMMdd"
    $formPrefix = $formation.ToUpper().Substring(0, [Math]::Min(3, $formation.Length))
    $sessionCode = "S-$formPrefix-$dateNow-$demandeId"
    
    # Vérifier si la session existe déjà pour cette demande
    $existingQuery = "<View><Query><Where><Eq><FieldRef Name='Title'/><Value Type='Text'>$sessionCode</Value></Eq></Where></Query></View>"
    $existingSession = Get-PnPListItem -List "Sessions" -Query $existingQuery -ErrorAction SilentlyContinue
    
    if ($existingSession) {
        Write-Host "   ⏭️  Session existe déjà: $sessionCode" -ForegroundColor Yellow
        $sessionSkippedCount++
        continue
    }
    
    # ── Récupérer les IDs numériques des formateurs
    $formateurIdNum = $formateur_id -as [int]
    if (-not $formateurIdNum) {
        Write-Host "   ⚠️  Formation: $formation | Formateur: $formateur (ID invalide)" -ForegroundColor Yellow
        $sessionSkippedCount++
        continue
    }
    
    # ── Créer la session
    try {
        $sessionData = @{
            "Title" = $sessionCode
            "FormationId" = $formation_id -as [int]
            "FormationTitre" = $formation
            "FormateurIdId" = $formateurIdNum  # Lookup field (suffixe Id)
            "FormateurNom" = $formateur
            "Statut" = "Proposée"                # ← Statut initial: en attente d'acceptation
            "DateDebut" = (Get-Date -Format "yyyy-MM-ddT00:00:00Z")
            "DateFin" = (Get-Date -Format "yyyy-MM-ddT00:00:00Z")
            "HeureDebut" = "09:00"
            "HeureFin" = "17:00"
            "PlacesMax" = 15
            "PlacesOccupees" = 0
            "Salle" = "À définir"
            "AdminNotes" = "Créée automatiquement depuis Demande #$demandeId"
            "DateProposed" = (Get-Date -Format "yyyy-MM-ddT00:00:00Z")
            "RequestStatus" = "pending"
        }
        
        Add-PnPListItem -List "Sessions" -Values $sessionData | Out-Null
        Write-Host "   OK Session created: $sessionCode" -ForegroundColor Green
        Write-Host "      Formation: $formation | Formateur: $formateur | Statut: Proposee" -ForegroundColor White
        $sessionCreatedCount++
        
    } catch {
        Write-Host "   ❌ ERREUR création session: $_" -ForegroundColor Red
        $sessionSkippedCount++
    }
}

# ────────────────────────────────────────────────────────────────
# STEP 3: Résumé
# ────────────────────────────────────────────────────────────────

Write-Host "`n📊 RÉSUMÉ:" -ForegroundColor Cyan
Write-Host "   ✅ Sessions créées: $sessionCreatedCount" -ForegroundColor Green
Write-Host "   ⏭️  Sessions ignorées (existantes): $sessionSkippedCount" -ForegroundColor Yellow
Write-Host "   📋 Total demandes traitées: $($demandes.Count)`n" -ForegroundColor White

# ────────────────────────────────────────────────────────────────
# STEP 4: Vérification finale
# ────────────────────────────────────────────────────────────────

Write-Host "🔍 STEP 3: Vérification..." -ForegroundColor Yellow

$allSessions = Get-PnPListItem -List "Sessions" -ErrorAction SilentlyContinue
$proposedSessions = @($allSessions | Where-Object { $_["Statut"] -eq "Proposée" })

Write-Host "   📊 Total sessions dans la liste: $($allSessions.Count)" -ForegroundColor White
Write-Host "   📋 Sessions proposées (attente formateur): $($proposedSessions.Count)" -ForegroundColor Cyan

if ($proposedSessions.Count -gt 0) {
    Write-Host "`n   📝 Sessions proposées:" -ForegroundColor Cyan
    $proposedSessions | ForEach-Object {
        Write-Host "      • $($_['Title']) - Formateur: $($_['FormateurNom']) - Statut: Proposée" -ForegroundColor White
    }
}

# ────────────────────────────────────────────────────────────────
# STEP 5: Instructions pour le formateur
# ────────────────────────────────────────────────────────────────

Write-Host "`n📢 INSTRUCTIONS FORMATEUR:" -ForegroundColor Magenta
Write-Host "   1. Les formations sont maintenant disponibles dans Présence > Sessions" -ForegroundColor White
Write-Host "   2. Elles ont le statut 'Proposée' (en attente d'acceptation)" -ForegroundColor White
Write-Host "   3. Le formateur doit accepter ou refuser chaque session" -ForegroundColor White
Write-Host "   4. Une fois acceptée → statut devient 'Acceptée' et visible aux participants" -ForegroundColor White

Write-Host "`nOK SYNC FINISHED! Reload the application to see changes.`n" -ForegroundColor Green

Disconnect-PnPOnline
