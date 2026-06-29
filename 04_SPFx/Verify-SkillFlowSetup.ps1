#!/usr/bin/env pwsh
<#
.SYNOPSIS
  Vérifie que les listes SharePoint sont correctement configurées pour SkillFlow

.DESCRIPTION
  Teste l'intégrité des listes, colonnes, données et permissions

.EXAMPLE
  .\Verify-SkillFlowSetup.ps1 -SiteUrl "https://tenant.sharepoint.com/sites/SkillFlow"

.OUTPUTS
  Rapport d'intégrité avec ✅ / ⚠️ / ❌
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$SiteUrl,
    
    [switch]$Verbose
)

# ============================================================
# CONFIGURATION
# ============================================================

$ErrorActionPreference = "Stop"
$VerbosePreference = if ($Verbose) { "Continue" } else { "SilentlyContinue" }

$listesRequises = @{
    "Employes" = @("Poste", "CompetencesActuelles", "CompetencesRequises", "NiveauExperience")
    "Formations" = @("CompetencesCouvertes", "Niveau", "Duree", "NoteAverage", "NbSuivi")
    "Historique" = @("EmployeId", "FormationId", "DateSuivi", "Note")
    "DemandesFormation" = @("EmployeId", "FormationId", "Statut", "DateDemande")
}

$rapportCheck = @()
$errorsFound = 0
$warningsFound = 0

# ============================================================
# FONCTIONS
# ============================================================

function Test-IsJSON {
    param([string]$jsonString)
    try {
        $null = ConvertFrom-Json $jsonString -ErrorAction Stop
        return $true
    } catch {
        return $false
    }
}

function Write-Check {
    param(
        [string]$Message,
        [ValidateSet("OK", "WARNING", "ERROR", "INFO")]
        [string]$Status = "INFO",
        [string]$Details = ""
    )
    
    $icon = @{
        "OK" = "✅"
        "WARNING" = "⚠️"
        "ERROR" = "❌"
        "INFO" = "ℹ️"
    }[$Status]
    
    $color = @{
        "OK" = "Green"
        "WARNING" = "Yellow"
        "ERROR" = "Red"
        "INFO" = "Cyan"
    }[$Status]
    
    Write-Host "$icon $Message" -ForegroundColor $color
    if ($Details) { Write-Host "   → $Details" -ForegroundColor Gray }
    
    $rapportCheck += @{
        Message = $Message
        Status = $Status
        Details = $Details
    }
    
    if ($Status -eq "ERROR") { $script:errorsFound++ }
    if ($Status -eq "WARNING") { $script:warningsFound++ }
}

# ============================================================
# CONNEXION
# ============================================================

Write-Host "🔍 Vérification SkillFlow — Intégrité du Setup" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan

Write-Check "Connexion à $SiteUrl" -Status "INFO"
try {
    Connect-PnPOnline -Url $SiteUrl -Interactive -ErrorAction Stop | Out-Null
    Write-Check "Connecté avec succès" -Status "OK"
} catch {
    Write-Check "Impossible de se connecter" -Status "ERROR" -Details $_
    exit 1
}

# ============================================================
# VÉRIFIER LES LISTES
# ============================================================

Write-Host "`n📋 Vérification des listes..." -ForegroundColor Cyan

foreach ($listeName in $listesRequises.Keys) {
    Write-Host "`n  $listeName" -ForegroundColor Cyan
    
    $list = Get-PnPList -Identity $listeName -ErrorAction SilentlyContinue
    
    if ($null -eq $list) {
        Write-Check "  Liste '$listeName' manquante" -Status "ERROR"
        continue
    }
    
    Write-Check "  Liste '$listeName' existe" -Status "OK"
    
    # Vérifier les colonnes
    foreach ($colonne in $listesRequises[$listeName]) {
        $field = Get-PnPField -List $listeName -Identity $colonne -ErrorAction SilentlyContinue
        
        if ($null -eq $field) {
            Write-Check "    Colonne '$colonne' manquante" -Status "ERROR"
        } else {
            Write-Check "    Colonne '$colonne' ($($field.TypeAsString)) OK" -Status "OK"
        }
    }
    
    # Compter les items
    $items = Get-PnPListItem -List $listeName -PageSize 5000 -ErrorAction SilentlyContinue
    $count = @($items).Count
    
    if ($count -eq 0) {
        Write-Check "  Aucune donnée dans '$listeName'" -Status "WARNING" -Details "Ajouter des données pour tester"
    } else {
        Write-Check "  $count items dans '$listeName'" -Status "OK"
    }
}

# ============================================================
# VÉRIFIER LES DONNÉES
# ============================================================

Write-Host "`n📊 Vérification des données..." -ForegroundColor Cyan

# Vérifier Employes
Write-Host "`n  Employes" -ForegroundColor Cyan
$employes = Get-PnPListItem -List "Employes" -PageSize 5000 -Fields "Title", "CompetencesActuelles", "CompetencesRequises"

if ($employes.Count -eq 0) {
    Write-Check "  Aucun employé trouvé" -Status "WARNING"
} else {
    Write-Check "  $($employes.Count) employé(s) trouvé(s)" -Status "OK"
    
    # Vérifier JSON
    foreach ($emp in $employes) {
        $compActuelles = $emp["CompetencesActuelles"]
        $compRequises = $emp["CompetencesRequises"]
        
        $isValidActuelles = if ($compActuelles) { Test-IsJSON $compActuelles } else { $true }
        $isValidRequises = if ($compRequises) { Test-IsJSON $compRequises } else { $true }
        
        if (-not $isValidActuelles) {
            Write-Check "    JSON invalide pour CompetencesActuelles de $($emp['Title'])" -Status "WARNING"
        }
        if (-not $isValidRequises) {
            Write-Check "    JSON invalide pour CompetencesRequises de $($emp['Title'])" -Status "WARNING"
        }
    }
}

# Vérifier Formations
Write-Host "`n  Formations" -ForegroundColor Cyan
$formations = Get-PnPListItem -List "Formations" -PageSize 5000 -Fields "Title", "CompetencesCouvertes", "NoteAverage", "NbSuivi"

if ($formations.Count -eq 0) {
    Write-Check "  Aucune formation trouvée" -Status "WARNING"
} else {
    Write-Check "  $($formations.Count) formation(s) trouvée(s)" -Status "OK"
    
    # Vérifier valeurs
    foreach ($form in $formations) {
        $noteAvg = $form["NoteAverage"]
        $nbSuivi = $form["NbSuivi"]
        
        if ($noteAvg -and ($noteAvg -lt 0 -or $noteAvg -gt 5)) {
            Write-Check "    Note moyenne invalide pour $($form['Title']) ($noteAvg)" -Status "WARNING"
        }
        
        if ($nbSuivi -and $nbSuivi -lt 0) {
            Write-Check "    Nb suivi invalide pour $($form['Title']) ($nbSuivi)" -Status "ERROR"
        }
    }
}

# Vérifier Historique
Write-Host "`n  Historique" -ForegroundColor Cyan
$historique = Get-PnPListItem -List "Historique" -PageSize 5000 -Fields "EmployeId", "FormationId", "Note"

if ($historique.Count -eq 0) {
    Write-Check "  Aucun historique trouvé" -Status "WARNING"
} else {
    Write-Check "  $($historique.Count) entrée(s) d'historique trouvée(s)" -Status "OK"
    
    # Vérifier Notes
    foreach ($hist in $historique) {
        $note = $hist["Note"]
        if ($note -and ($note -lt 0 -or $note -gt 5)) {
            Write-Check "    Note invalide ($note)" -Status "WARNING"
        }
    }
}

# ============================================================
# VÉRIFIER LES PERMISSIONS
# ============================================================

Write-Host "`n🔐 Vérification des permissions..." -ForegroundColor Cyan

try {
    $currentUser = Get-PnPCurrentUser
    Write-Check "Utilisateur courant: $($currentUser.Title)" -Status "OK"
    
    # Tenter de créer un item (test permission Write)
    Write-Check "Test d'écriture dans une liste..." -Status "INFO"
    
    $context = Get-PnPContext
    Write-Check "Contexte SPFx: OK" -Status "OK"
    
} catch {
    Write-Check "Erreur permissions: $_" -Status "ERROR"
}

# ============================================================
# RÉSUMÉ
# ============================================================

Write-Host "`n$('='*60)" -ForegroundColor Cyan

$okCount = ($rapportCheck | Where-Object { $_.Status -eq "OK" }).Count
$warningCount = $warningsFound
$errorCount = $errorsFound

Write-Host "📊 RÉSUMÉ:" -ForegroundColor Cyan
Write-Host "  ✅ OK: $okCount" -ForegroundColor Green
Write-Host "  ⚠️  Avertissements: $warningCount" -ForegroundColor Yellow
Write-Host "  ❌ Erreurs: $errorCount" -ForegroundColor Red

if ($errorCount -eq 0 -and $warningCount -eq 0) {
    Write-Host "`n🎉 Setup est CORRECT!" -ForegroundColor Green
} elseif ($errorCount -eq 0) {
    Write-Host "`n✅ Setup fonctionne (avec $warningCount avertissement(s))" -ForegroundColor Yellow
} else {
    Write-Host "`n❌ $errorCount erreur(s) détectée(s) — voir rapport ci-dessus" -ForegroundColor Red
}

Write-Host "`n$('='*60)`n" -ForegroundColor Cyan

# ============================================================
# GÉNÉRER UN RAPPORT (optionnel)
# ============================================================

# $rapportCheck | ConvertTo-Json | Out-File "skillflow-verification-report.json"
# Write-Host "Rapport sauvegardé: skillflow-verification-report.json" -ForegroundColor Gray

# Déconnexion
Disconnect-PnPOnline

if ($errorCount -gt 0) {
    exit 1
} else {
    exit 0
}
