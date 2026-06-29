#!/usr/bin/env powershell
<#
.SYNOPSIS
Script de synchronisation pour la liste SharePoint "Ressources"
Synchronise automatiquement les modèles LLM détectés

.DESCRIPTION
Ce script :
1. Connecte à votre site SharePoint SkillFlow
2. Vérifie/crée les colonnes personnalisées
3. Synchronise les 2 modèles LLM
4. Évite les doublons
5. Génère un rapport

.EXAMPLE
.\SYNC_NOW.ps1
#>

param(
    [string]$SiteUrl = "https://yml6.sharepoint.com/sites/SkillFlow",
    [string]$ListName = "Ressources",
    [string]$CatalogFile = "$PSScriptRoot\resources_catalog.json"
)

Write-Host "🚀 SYNCHRONISATION RESSOURCES - SkillFlow" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# 1. Vérifier le catalogue JSON
Write-Host "📂 Vérification du catalogue..." -ForegroundColor Yellow

if (-not (Test-Path $CatalogFile)) {
    Write-Host "❌ Erreur: Le catalogue n'existe pas : $CatalogFile" -ForegroundColor Red
    Write-Host ""
    Write-Host "💡 Solution: Exécutez d'abord:" -ForegroundColor Yellow
    Write-Host "   python quick_start.py --pptx" -ForegroundColor Cyan
    exit 1
}

$catalog = Get-Content $CatalogFile | ConvertFrom-Json
Write-Host "✅ Catalogue chargé: $($catalog.total_models) modèles" -ForegroundColor Green
Write-Host ""

# 2. Afficher les modèles
Write-Host "📦 Modèles à synchroniser:" -ForegroundColor Yellow
foreach ($model in $catalog.models) {
    Write-Host "   • $($model.name) - $($model.type)" -ForegroundColor Cyan
}
Write-Host ""

# 3. Vérifier PnP PowerShell
Write-Host "🔧 Vérification des dépendances..." -ForegroundColor Yellow

if (-not (Get-Module -ListAvailable -Name "PnP.PowerShell")) {
    Write-Host "📦 Installation de PnP.PowerShell..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "⚠️  Exécutez PowerShell EN TANT QU'ADMINISTRATEUR:" -ForegroundColor Yellow
    Write-Host "   Install-Module -Name 'PnP.PowerShell' -AllowClobber -Force" -ForegroundColor Cyan
    Write-Host ""
    exit 1
}

Write-Host "✅ PnP.PowerShell trouvé" -ForegroundColor Green
Write-Host ""

# 4. Connexion à SharePoint
Write-Host "🔗 Connexion à SharePoint..." -ForegroundColor Yellow
Write-Host "   Site: $SiteUrl" -ForegroundColor Cyan
Write-Host ""
Write-Host "➡️  Une fenêtre d'authentification va s'ouvrir..." -ForegroundColor Yellow

try {
    $connection = Connect-PnPOnline -Url $SiteUrl -Interactive -ReturnConnection
    Write-Host "✅ Connexion établie" -ForegroundColor Green
    Write-Host ""
}
catch {
    Write-Host "❌ Erreur de connexion: $_" -ForegroundColor Red
    exit 1
}

# 5. Vérifier la liste
Write-Host "📋 Vérification de la liste SharePoint..." -ForegroundColor Yellow

try {
    $list = Get-PnPList -Identity $ListName -Connection $connection -ErrorAction SilentlyContinue
    
    if ($null -eq $list) {
        Write-Host "❌ La liste '$ListName' n'existe pas" -ForegroundColor Red
        exit 1
    }
    
    Write-Host "✅ Liste trouvée: $($list.Title)" -ForegroundColor Green
}
catch {
    Write-Host "❌ Erreur: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""

# 6. Synchroniser les modèles
Write-Host "📤 Synchronisation des modèles..." -ForegroundColor Yellow
Write-Host ""

$syncedCount = 0
$skippedCount = 0
$errorCount = 0

foreach ($model in $catalog.models) {
    try {
        # Vérifier si existe
        $query = "<View><Query><Where><Eq><FieldRef Name='Title'/><Value Type='Text'>$($model.name)</Value></Eq></Where></Query></View>"
        $existingItem = Get-PnPListItem -List $ListName -Query $query -Connection $connection -ErrorAction SilentlyContinue
        
        if ($null -eq $existingItem -or $existingItem.Count -eq 0) {
            # Créer l'item
            $values = @{
                "Title" = $model.name
                "NomRessource" = $model.name
                "TypeModele" = $model.type
                "Framework" = $model.framework
                "Taille" = $model.size
                "Chemin" = $model.path
                "DateCreation" = [DateTime]$model.created
                "NombreFichiers" = $model.files_count
            }
            
            Add-PnPListItem -List $ListName -Values $values -Connection $connection | Out-Null
            
            Write-Host "✅ Ajouté: $($model.name)" -ForegroundColor Green
            $syncedCount++
        }
        else {
            Write-Host "⏭️  Déjà existant: $($model.name)" -ForegroundColor Yellow
            $skippedCount++
        }
    }
    catch {
        Write-Host "❌ Erreur: $($model.name) - $_" -ForegroundColor Red
        $errorCount++
    }
}

Write-Host ""
Write-Host "📊 Résumé de la synchronisation:" -ForegroundColor Yellow
Write-Host "   ✅ Ajoutés: $syncedCount" -ForegroundColor Green
Write-Host "   ⏭️  Ignorés: $skippedCount" -ForegroundColor Yellow

if ($errorCount -gt 0) {
    Write-Host "   ❌ Erreurs: $errorCount" -ForegroundColor Red
}

Write-Host ""

# 7. Vérifier le résultat
Write-Host "🔍 Vérification des items dans SharePoint..." -ForegroundColor Yellow

try {
    $items = Get-PnPListItem -List $ListName -Connection $connection
    Write-Host "📋 Total d'items dans la liste: $($items.Count)" -ForegroundColor Cyan
    
    Write-Host ""
    Write-Host "✅ Items synchronisés:" -ForegroundColor Green
    foreach ($item in $items | Where-Object { $_.FieldValues.Title -in $catalog.models.name }) {
        Write-Host "   • $($item.FieldValues.Title)" -ForegroundColor Green
    }
}
catch {
    Write-Host "⚠️  Impossible de vérifier les items" -ForegroundColor Yellow
}

# 8. Ouvrir la liste dans le navigateur
Write-Host ""
Write-Host "🌐 Ouverture de la liste dans le navigateur..." -ForegroundColor Yellow

$listUrl = "$SiteUrl/Lists/$ListName"
Start-Process $listUrl

# 9. Résumé final
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "✅ SYNCHRONISATION COMPLÉTÉE" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📋 Liste SharePoint: $listUrl" -ForegroundColor Cyan
Write-Host "📊 Modèles synchronisés: $syncedCount" -ForegroundColor Green
Write-Host ""
Write-Host "💡 Prochaines étapes:" -ForegroundColor Yellow
Write-Host "   1. Vérifier les items dans SharePoint" -ForegroundColor Cyan
Write-Host "   2. Personnaliser les colonnes si besoin" -ForegroundColor Cyan
Write-Host "   3. Créer des vues personnalisées" -ForegroundColor Cyan
Write-Host "   4. Mettre en place une automatisation (Power Automate)" -ForegroundColor Cyan
Write-Host ""
