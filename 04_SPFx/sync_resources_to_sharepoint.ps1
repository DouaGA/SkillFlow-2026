# Script PowerShell - Enregistrement automatique des ressources dans SharePoint
# Sync des modèles LLM détectés vers la liste SharePoint "Ressources"

param(
    [Parameter(Mandatory=$false)]
    [string]$ConfigFile = "$PSScriptRoot\resources_catalog.json",
    
    [Parameter(Mandatory=$false)]
    [string]$SharePointSiteUrl = "https://yml6.sharepoint.com/sites/SkillFlow",
    
    [Parameter(Mandatory=$false)]
    [string]$ListName = "Ressources"
)

# Variables globales
$ErrorActionPreference = "Stop"
$VerbosePreference = "Continue"

class SharePointResourcesSync {
    [string]$SiteUrl
    [string]$ListName
    [object]$PnPConnection
    [hashtable]$Catalog
    
    SharePointResourcesSync([string]$url, [string]$list) {
        $this.SiteUrl = $url
        $this.ListName = $list
    }
    
    [bool]Connect() {
        Write-Host "🔗 Connexion à SharePoint..." -ForegroundColor Cyan
        
        try {
            # Vérifier si PnP PowerShell est installé
            if (-not (Get-Module -ListAvailable -Name "PnP.PowerShell")) {
                Write-Host "📦 Installation de PnP.PowerShell..." -ForegroundColor Yellow
                Install-Module -Name "PnP.PowerShell" -AllowClobber -Force
            }
            
            # Connexion interactive
            $this.PnPConnection = Connect-PnPOnline -Url $this.SiteUrl -Interactive -ReturnConnection
            Write-Host "✅ Connexion établie" -ForegroundColor Green
            return $true
        }
        catch {
            Write-Host "❌ Erreur connexion: $_" -ForegroundColor Red
            return $false
        }
    }
    
    [bool]LoadCatalog([string]$configFile) {
        Write-Host "📂 Chargement du catalogue..." -ForegroundColor Cyan
        
        try {
            if (-not (Test-Path $configFile)) {
                Write-Host "❌ Fichier catalogue non trouvé: $configFile" -ForegroundColor Red
                return $false
            }
            
            $content = Get-Content -Path $configFile -Raw | ConvertFrom-Json
            $this.Catalog = @{
                timestamp = $content.timestamp
                models = $content.models
                total = $content.total_models
            }
            
            Write-Host "✅ Catalogue chargé ($($this.Catalog.total) modèles)" -ForegroundColor Green
            return $true
        }
        catch {
            Write-Host "❌ Erreur chargement: $_" -ForegroundColor Red
            return $false
        }
    }
    
    [bool]EnsureListExists() {
        Write-Host "📋 Vérification de la liste SharePoint..." -ForegroundColor Cyan
        
        try {
            $list = Get-PnPList -Identity $this.ListName -Connection $this.PnPConnection -ErrorAction SilentlyContinue
            
            if ($null -eq $list) {
                Write-Host "➕ Création de la liste '$($this.ListName)'..." -ForegroundColor Yellow
                
                $list = New-PnPList -Title $this.ListName `
                    -Template GenericList `
                    -Connection $this.PnPConnection
                
                # Ajouter les colonnes personnalisées
                Add-PnPField -List $this.ListName `
                    -DisplayName "Nom Ressource" `
                    -InternalName "NomRessource" `
                    -Type Text `
                    -Connection $this.PnPConnection
                
                Add-PnPField -List $this.ListName `
                    -DisplayName "Type Modèle" `
                    -InternalName "TypeModele" `
                    -Type Text `
                    -Connection $this.PnPConnection
                
                Add-PnPField -List $this.ListName `
                    -DisplayName "Taille" `
                    -InternalName "Taille" `
                    -Type Text `
                    -Connection $this.PnPConnection
                
                Add-PnPField -List $this.ListName `
                    -DisplayName "Chemin" `
                    -InternalName "Chemin" `
                    -Type Text `
                    -Connection $this.PnPConnection
                
                Add-PnPField -List $this.ListName `
                    -DisplayName "Date Création" `
                    -InternalName "DateCreation" `
                    -Type DateTime `
                    -Connection $this.PnPConnection
                
                Add-PnPField -List $this.ListName `
                    -DisplayName "Nombre Fichiers" `
                    -InternalName "NombreFichiers" `
                    -Type Number `
                    -Connection $this.PnPConnection
                
                Write-Host "✅ Liste créée avec colonnes" -ForegroundColor Green
            }
            else {
                Write-Host "✅ Liste existante trouvée" -ForegroundColor Green
            }
            
            return $true
        }
        catch {
            Write-Host "❌ Erreur vérification liste: $_" -ForegroundColor Red
            return $false
        }
    }
    
    [int]SyncResources() {
        Write-Host "`n📤 Synchronisation des ressources..." -ForegroundColor Cyan
        
        $syncedCount = 0
        $skippedCount = 0
        
        if ($null -eq $this.Catalog.models) {
            Write-Host "❌ Pas de modèles à synchroniser" -ForegroundColor Red
            return 0
        }
        
        foreach ($model in $this.Catalog.models) {
            try {
                # Vérifier si le modèle existe déjà
                $existingItem = Get-PnPListItem -List $this.ListName `
                    -Query "<View><Query><Where><Eq><FieldRef Name='Title'/><Value Type='Text'>$($model.name)</Value></Eq></Where></Query></View>" `
                    -Connection $this.PnPConnection -ErrorAction SilentlyContinue
                
                if ($null -eq $existingItem -or $existingItem.Count -eq 0) {
                    # Créer l'item
                    $values = @{
                        "Title" = $model.name
                        "NomRessource" = $model.name
                        "TypeModele" = $model.type
                        "Taille" = $model.size
                        "Chemin" = $model.path
                        "DateCreation" = [DateTime]$model.created
                        "NombreFichiers" = $model.files_count
                    }
                    
                    Add-PnPListItem -List $this.ListName `
                        -Values $values `
                        -Connection $this.PnPConnection | Out-Null
                    
                    Write-Host "✅ Ajouté: $($model.name)" -ForegroundColor Green
                    $syncedCount++
                }
                else {
                    Write-Host "⏭️ Déjà existant: $($model.name)" -ForegroundColor Yellow
                    $skippedCount++
                }
            }
            catch {
                Write-Host "⚠️ Erreur sync '$($model.name)': $_" -ForegroundColor Red
            }
        }
        
        Write-Host "`n📊 Résumé sync:" -ForegroundColor Cyan
        Write-Host "   ✅ Ajoutés: $syncedCount" -ForegroundColor Green
        Write-Host "   ⏭️ Ignorés: $skippedCount" -ForegroundColor Yellow
        
        return $syncedCount
    }
    
    [void]GenerateReport() {
        $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
        $reportPath = "$PSScriptRoot\sync_report_$(Get-Date -Format 'yyyyMMdd_HHmmss').txt"
        
        $report = @"
=============================================================
 RAPPORT DE SYNCHRONISATION - RESSOURCES SHAREPOINT
=============================================================
Date: $timestamp
Site: $($this.SiteUrl)
Liste: $($this.ListName)
Catalogue: $($this.Catalog.timestamp)

MODÈLES SYNCHRONISÉS ($($this.Catalog.total)):
"@
        
        foreach ($model in $this.Catalog.models) {
            $report += "`n  • $($model.name) ($($model.type))`n    Taille: $($model.size) | Fichiers: $($model.files_count)"
        }
        
        $report += "`n`n============================================================="
        
        Set-Content -Path $reportPath -Value $report
        Write-Host "`n📄 Rapport: $reportPath" -ForegroundColor Green
    }
}

function Main {
    Write-Host "`n" + "="*60 -ForegroundColor Cyan
    Write-Host " 🚀 SYNC RESSOURCES SHAREPOINT" -ForegroundColor Cyan
    Write-Host "="*60 -ForegroundColor Cyan
    
    # Initialisation
    $sync = [SharePointResourcesSync]::new($SharePointSiteUrl, $ListName)
    
    # Étapes
    if (-not $sync.Connect()) { exit 1 }
    if (-not $sync.LoadCatalog($ConfigFile)) { exit 1 }
    if (-not $sync.EnsureListExists()) { exit 1 }
    
    $syncedCount = $sync.SyncResources()
    $sync.GenerateReport()
    
    Write-Host "`n✅ SYNCHRONISATION COMPLÉTÉE" -ForegroundColor Green
    Write-Host "="*60 -ForegroundColor Cyan
}

# Exécution
try {
    Main
}
catch {
    Write-Host "`n❌ ERREUR CRITIQUE: $_" -ForegroundColor Red
    exit 1
}
