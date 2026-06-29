#!/usr/bin/env powershell
# -*- coding: utf-8 -*-
# Generate-ModelResources.ps1
# Script pour générer et uploader les ressources du modèle SkillFlow

param(
    [Parameter(Mandatory=$false)]
    [ValidateSet("generate", "upload", "both", "clean")]
    [string]$Action = "both",

    [Parameter(Mandatory=$false)]
    [string]$ModelPath = "C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models",

    [Parameter(Mandatory=$false)]
    [string]$OutputPath = "C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx",

    [Parameter(Mandatory=$false)]
    [switch]$Silent = $false
)

# Configuration
$ScriptName = "Generate-ModelResources"
$Version = "1.0"
$LogFile = "$OutputPath\logs\generation_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"

# Créer le dossier logs
New-Item -ItemType Directory -Path "$OutputPath\logs" -Force | Out-Null

function Write-Log {
    param(
        [string]$Message,
        [ValidateSet("Info", "Warning", "Error", "Success")]
        [string]$Level = "Info"
    )

    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] [$Level] $Message"

    if (-not $Silent) {
        switch ($Level) {
            "Info" { Write-Host $logMessage -ForegroundColor White }
            "Warning" { Write-Host $logMessage -ForegroundColor Yellow }
            "Error" { Write-Host $logMessage -ForegroundColor Red }
            "Success" { Write-Host $logMessage -ForegroundColor Green }
        }
    }

    Add-Content -Path $LogFile -Value $logMessage
}

function Test-Python {
    try {
        $pythonVersion = python --version 2>&1
        Write-Log "Python détecté: $pythonVersion" "Success"
        return $true
    }
    catch {
        Write-Log "Python non détecté! Installez Python 3.8+" "Error"
        return $false
    }
}

function Test-Dependencies {
    Write-Log "Vérification des dépendances Python..." "Info"

    $requiredPackages = @("pptx", "requests", "pathlib")
    $missingPackages = @()

    foreach ($package in $requiredPackages) {
        try {
            $result = python -c "import $package" 2>&1
            Write-Log "  ✓ $package détecté" "Success"
        }
        catch {
            Write-Log "  ✗ $package manquant" "Warning"
            $missingPackages += $package
        }
    }

    if ($missingPackages.Count -gt 0) {
        Write-Log "Installation des packages manquants..." "Info"
        pip install python-pptx requests --quiet
        Write-Log "Packages installés" "Success"
    }

    return $true
}

function Invoke-GenerateResources {
    Write-Log "========================================" "Info"
    Write-Log "Lancement de la génération" "Info"
    Write-Log "========================================" "Info"
    Write-Log "Modèle: $ModelPath" "Info"
    Write-Log "Sortie: $OutputPath" "Info"

    # Appel du script Python
    $pythonScript = "$OutputPath\generate_and_upload_model_resources.py"

    if (-not (Test-Path $pythonScript)) {
        Write-Log "Script Python non trouvé: $pythonScript" "Error"
        return $false
    }

    try {
        Write-Log "Exécution du script Python..." "Info"
        & python $pythonScript

        if ($LASTEXITCODE -eq 0) {
            Write-Log "Génération réussie" "Success"
            return $true
        }
        else {
            Write-Log "Échec de la génération (code: $LASTEXITCODE)" "Error"
            return $false
        }
    }
    catch {
        Write-Log "Erreur lors de l'exécution: $_" "Error"
        return $false
    }
}

function Invoke-UploadResources {
    Write-Log "========================================" "Info"
    Write-Log "Upload des ressources" "Info"
    Write-Log "========================================" "Info"

    $tempResourcesPath = "$OutputPath\temp_resources"
    $manifestPath = "$tempResourcesPath\manifest.json"

    if (-not (Test-Path $manifestPath)) {
        Write-Log "Manifest non trouvé: $manifestPath" "Error"
        return $false
    }

    try {
        $manifest = Get-Content $manifestPath | ConvertFrom-Json
        Write-Log "Manifest chargé" "Success"
        Write-Log "PPTX: $($manifest.pptx_path)" "Info"

        if ($manifest.pdf_path) {
            Write-Log "PDF: $($manifest.pdf_path)" "Info"
        }

        # Note: L'upload réel se fera via SPFx/TypeScript
        Write-Log "Les fichiers sont prêts pour upload à SharePoint" "Success"
        return $true
    }
    catch {
        Write-Log "Erreur chargement manifest: $_" "Error"
        return $false
    }
}

function Invoke-CleanResources {
    Write-Log "========================================" "Info"
    Write-Log "Nettoyage des ressources" "Info"
    Write-Log "========================================" "Info"

    $tempResourcesPath = "$OutputPath\temp_resources"

    if (Test-Path $tempResourcesPath) {
        try {
            Remove-Item -Path $tempResourcesPath -Recurse -Force
            Write-Log "Dossier temporaire supprimé: $tempResourcesPath" "Success"
        }
        catch {
            Write-Log "Erreur suppression dossier: $_" "Error"
            return $false
        }
    }

    return $true
}

function Show-Usage {
    Write-Host @"
╔════════════════════════════════════════════════════════════════╗
║  $ScriptName v$Version - Générateur de Ressources Modèle SkillFlow  ║
╚════════════════════════════════════════════════════════════════╝

USAGE:
    .\Generate-ModelResources.ps1 [OPTIONS]

OPTIONS:
    -Action <action>      Action à exécuter (default: "both")
                         • generate : Génère PPTX et PDF
                         • upload   : Upload les fichiers
                         • both     : Génère et upload
                         • clean    : Supprime les fichiers temporaires

    -ModelPath <path>    Chemin du modèle (default: skillflow_clean_v3)
    -OutputPath <path>   Chemin de sortie (default: 04_SPFx)
    -Silent              Mode silencieux (pas de logs écran)

EXAMPLES:
    # Génération + upload complet
    .\Generate-ModelResources.ps1 -Action both

    # Génération uniquement
    .\Generate-ModelResources.ps1 -Action generate

    # Nettoyage
    .\Generate-ModelResources.ps1 -Action clean

    # Mode silencieux
    .\Generate-ModelResources.ps1 -Silent

LOGS:
    Les logs sont sauvegardés dans: $OutputPath\logs\

"@
}

# ============================================================================
# MAIN
# ============================================================================

Write-Host @"
╔════════════════════════════════════════════════════════════════╗
║  $ScriptName - Générateur de Ressources  ║
╚════════════════════════════════════════════════════════════════╝
" -ForegroundColor Cyan

$startTime = Get-Date

# Validation
if (-not (Test-Path $OutputPath)) {
    Write-Log "Chemin de sortie invalide: $OutputPath" "Error"
    Show-Usage
    exit 1
}

if (-not (Test-Path $ModelPath)) {
    Write-Log "Chemin du modèle invalide: $ModelPath" "Warning"
}

# Vérification Python
if (-not (Test-Python)) {
    Show-Usage
    exit 1
}

# Vérification dépendances
if (-not (Test-Dependencies)) {
    Write-Log "Échec de l'installation des dépendances" "Warning"
}

# Exécution selon l'action
$success = $true

switch ($Action) {
    "generate" {
        $success = Invoke-GenerateResources
    }
    "upload" {
        $success = Invoke-UploadResources
    }
    "both" {
        $success = Invoke-GenerateResources
        if ($success) {
            $success = Invoke-UploadResources
        }
    }
    "clean" {
        $success = Invoke-CleanResources
    }
}

# Résumé
$endTime = Get-Date
$duration = ($endTime - $startTime).TotalSeconds

Write-Log "========================================" "Info"
if ($success) {
    Write-Log "✓ SUCCÈS - Opération complétée ($($duration)s)" "Success"
}
else {
    Write-Log "✗ ÉCHEC - Opération terminée avec erreurs" "Error"
}
Write-Log "Logs: $LogFile" "Info"
Write-Log "========================================" "Info"

exit ($success ? 0 : 1)
