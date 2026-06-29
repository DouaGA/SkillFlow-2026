# Script PowerShell - Synchronisation des Ressources avec SharePoint
# Enregistre automatiquement les modèles LLM dans la liste SharePoint "Ressources"

param(
    [Parameter(Mandatory=$false)]
    [string]$SiteUrl = "https://tenant.sharepoint.com/sites/SkillFlow",
    
    [Parameter(Mandatory=$false)]
    [string]$ModelsPath = "..\02_MODELES\skillflow_clean_v3\skillflow_clean\models",
    
    [Parameter(Mandatory=$false)]
    [switch]$AutoAuth,
    
    [Parameter(Mandatory=$false)]
    [switch]$DryRun
)

function Write-Header {
    param([string]$Title)
    Write-Host "`n" -NoNewline
    Write-Host "=" * 70
    Write-Host "🚀 $Title"
    Write-Host "=" * 70
}

function Write-Success {
    param([string]$Message)
    Write-Host "  ✅ $Message" -ForegroundColor Green
}

function Write-Error-Custom {
    param([string]$Message)
    Write-Host "  ❌ $Message" -ForegroundColor Red
}

function Write-Warning-Custom {
    param([string]$Message)
    Write-Host "  ⚠️  $Message" -ForegroundColor Yellow
}

function Get-ModelsInfo {
    param([string]$Path)
    
    $models = @()
    
    if (-not (Test-Path $Path)) {
        Write-Error-Custom "Chemin non trouvé: $Path"
        return $models
    }
    
    # Scanner les dossiers de modèles
    Get-ChildItem -Path $Path -Directory | ForEach-Object {
        $size = (Get-ChildItem -Path $_.FullName -Recurse -File | Measure-Object -Property Length -Sum).Sum
        $models += @{
            Name = $_.Name
            Type = 'LLM_Model'
            Path = $_.FullName
            Size = Format-Size $size
            Created = $_.CreationTime.ToString("o")
            Description = Get-ModelDescription $_.Name
        }
    }
    
    # Scanner les fichiers de configuration
    Get-ChildItem -Path $Path -File | Where-Object { $_.Extension -in '.py', '.json', '.txt', '.md' } | ForEach-Object {
        $models += @{
            Name = $_.Name
            Type = 'Configuration'
            Path = $_.FullName
            Size = Format-Size $_.Length
            Created = $_.CreationTime.ToString("o")
            Description = Get-ModelDescription $_.Name
        }
    }
    
    return $models
}

function Format-Size {
    param([long]$Size)
    
    if ($Size -eq $null -or $Size -eq 0) {
        return "0 B"
    }
    
    $units = @('B', 'KB', 'MB', 'GB', 'TB')
    $unitIndex = 0
    $displaySize = [double]$Size
    
    while ($displaySize -ge 1024 -and $unitIndex -lt $units.Length - 1) {
        $displaySize /= 1024
        $unitIndex++
    }
    
    return "{0:N2} {1}" -f $displaySize, $units[$unitIndex]
}

function Get-ModelDescription {
    param([string]$Name)
    
    $descriptions = @{
        'checkpoint-5' = 'Modèle PyTorch fine-tuné - Checkpoint 5'
        'vosk-model-small-fr-0.22' = 'Reconnaissance vocale français (Vosk)'
        'requirements.txt' = 'Dépendances Python requises'
        'setup.py' = 'Configuration d''installation du projet'
        'README.md' = 'Documentation des modèles'
    }
    
    if ($descriptions.ContainsKey($Name)) {
        return $descriptions[$Name]
    }
    
    return "Ressource du projet SkillFlow"
}

function Register-ResourceInSharePoint {
    param(
        [string]$SiteUrl,
        [PSCustomObject]$Resource,
        [object]$Context,
        [switch]$DryRun
    )
    
    try {
        $listName = "Ressources"
        
        # Préparer les données
        $item = @{
            Title = $Resource.Name
            ResourceType = $Resource.Type
            Description = $Resource.Description
            ResourcePath = $Resource.Path
            ResourceSize = $Resource.Size
            CreatedDate = $Resource.Created
        }
        
        if ($DryRun) {
            Write-Success "[$DryRun Mode] Prêt à enregistrer: $($Resource.Name)"
            Write-Host "    Type: $($Resource.Type)"
            Write-Host "    Description: $($Resource.Description)"
            return $true
        }
        
        # Enregistrer via REST API
        $headers = @{
            "Authorization" = "Bearer $($Context.AccessToken)"
            "Accept" = "application/json"
            "Content-Type" = "application/json"
        }
        
        $endpoint = "$SiteUrl/_api/web/lists/getbytitle('$listName')/items"
        $response = Invoke-RestMethod -Uri $endpoint -Method POST -Headers $headers -Body ($item | ConvertTo-Json)
        
        return $true
    }
    catch {
        Write-Error-Custom "Erreur lors de l'enregistrement: $($_.Exception.Message)"
        return $false
    }
}

function Authenticate-SharePoint {
    param([string]$SiteUrl)
    
    Write-Host "`n📝 Authentification SharePoint..."
    
    # Vérifier si le token est en variable d'environnement
    $token = $env:AZURE_ACCESS_TOKEN
    
    if ([string]::IsNullOrEmpty($token)) {
        Write-Warning-Custom "Token non trouvé dans AZURE_ACCESS_TOKEN"
        Write-Host "`n📌 Pour obtenir un token:"
        Write-Host "   1. Utilisez Azure CLI: az account get-access-token --resource https://graph.microsoft.com"
        Write-Host "   2. Ou définissez: `$env:AZURE_ACCESS_TOKEN = 'votre-token'"
        return $null
    }
    
    Write-Success "Token trouvé dans les variables d'environnement"
    return @{ AccessToken = $token }
}

# === EXÉCUTION PRINCIPALE ===

Write-Header "Synchronisation des Ressources SkillFlow avec SharePoint"

Write-Host "`n📋 Configuration:"
Write-Host "   Site URL: $SiteUrl"
Write-Host "   Chemin modèles: $ModelsPath"
Write-Host "   Mode DryRun: $DryRun"

# Charger les modèles
Write-Host "`n📦 Chargement des ressources..."
$models = Get-ModelsInfo -Path $ModelsPath

if ($models.Count -eq 0) {
    Write-Error-Custom "Aucune ressource trouvée!"
    exit 1
}

Write-Success "Total de ressources trouvées: $($models.Count)"

# Afficher les ressources
Write-Host "`n📊 Liste des ressources:"
$models | ForEach-Object {
    Write-Host "   • $($_.Name)"
    Write-Host "     Type: $($_.Type) | Taille: $($_.Size)"
    Write-Host "     Description: $($_.Description)"
}

# Authentification
if ($AutoAuth -or -not $DryRun) {
    $context = Authenticate-SharePoint -SiteUrl $SiteUrl
    
    if ($null -eq $context) {
        Write-Error-Custom "Authentification échouée"
        Write-Host "`nℹ️  Utilisez le mode DryRun pour tester sans authentification:"
        Write-Host "   .\Sync-Resources.ps1 -DryRun"
        exit 1
    }
}

# Enregistrer les ressources
Write-Host "`n📤 Enregistrement des ressources..."
$registered = 0
$failed = 0

$models | ForEach-Object {
    $success = Register-ResourceInSharePoint -SiteUrl $SiteUrl -Resource $_ -Context $context -DryRun:$DryRun
    if ($success) {
        $registered++
    } else {
        $failed++
    }
}

# Résultat
Write-Header "Résultat Final"
Write-Host "`n📊 Statistiques:"
Write-Host "   Enregistrées: $registered"
Write-Host "   Échouées: $failed"
Write-Host "   Total: $($models.Count)"

if ($DryRun) {
    Write-Warning-Custom "Mode DryRun activé - Aucune modification apportée"
}

Write-Host "`n" -NoNewline
Write-Host "=" * 70
Write-Host "✅ Opération terminée avec succès!"
Write-Host "=" * 70
