#!/usr/bin/env pwsh
<#
.SYNOPSIS
  Initialise les listes SharePoint pour SkillFlow - Système de recommandations

.DESCRIPTION
  Crée automatiquement les 6 listes SharePoint avec leurs colonnes
  et pré-remplir avec des données exemple

.EXAMPLE
  .\Initialize-SkillFlowLists.ps1 -SiteUrl "https://tenant.sharepoint.com/sites/SkillFlow"

.NOTES
  Nécessite : PnP.PowerShell module
  Installation : Install-Module PnP.PowerShell -Force
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$SiteUrl,
    
    [Parameter(Mandatory=$false)]
    [string]$AdminEmail,
    
    [switch]$AddSampleData
)

# ============================================================
# CONFIGURATION
# ============================================================

$ErrorActionPreference = "Stop"

Write-Host "🚀 SkillFlow Recommandation System — Initialisation SharePoint" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan

# ============================================================
# FONCTION : Créer une liste
# ============================================================

function New-SPFxList {
    param(
        [string]$Title,
        [string]$Description
    )
    
    try {
        $list = New-PnPList -Title $Title -Template GenericList -EnableVersioning -ErrorAction SilentlyContinue
        Write-Host "✅ Liste '$Title' créée" -ForegroundColor Green
        return $list
    } catch {
        $existingList = Get-PnPList -Identity $Title -ErrorAction SilentlyContinue
        if ($existingList) {
            Write-Host "⏭️  Liste '$Title' existe déjà" -ForegroundColor Yellow
            return $existingList
        } else {
            Write-Host "❌ Erreur création liste '$Title': $_" -ForegroundColor Red
            throw $_
        }
    }
}

# ============================================================
# FONCTION : Ajouter une colonne
# ============================================================

function Add-SPFxColumn {
    param(
        [string]$ListTitle,
        [string]$ColumnName,
        [string]$ColumnType,
        [bool]$Required = $false
    )
    
    try {
        $column = Get-PnPField -List $ListTitle -Identity $ColumnName -ErrorAction SilentlyContinue
        if ($column) {
            Write-Host "  ⏭️  Colonne '$ColumnName' existe déjà"
            return
        }
        
        switch ($ColumnType) {
            "Text" {
                Add-PnPField -List $ListTitle -DisplayName $ColumnName -InternalName $ColumnName -Type Text -Required $Required | Out-Null
            }
            "MultilineText" {
                Add-PnPField -List $ListTitle -DisplayName $ColumnName -InternalName $ColumnName -Type Note -Required $Required | Out-Null
            }
            "Number" {
                Add-PnPField -List $ListTitle -DisplayName $ColumnName -InternalName $ColumnName -Type Number -Required $Required | Out-Null
            }
            "Date" {
                Add-PnPField -List $ListTitle -DisplayName $ColumnName -InternalName $ColumnName -Type DateTime -Required $Required | Out-Null
            }
            "Choice" {
                # Les choices seront définies ailleurs avec des paramètres
                Write-Host "  ℹ️  Colonne Choice '$ColumnName' — à configurer manuellement"
                return
            }
        }
        
        Write-Host "  ✅ Colonne '$ColumnName' ($ColumnType) ajoutée"
    } catch {
        Write-Host "  ⚠️  Erreur ajout colonne '$ColumnName': $_" -ForegroundColor Yellow
    }
}

# ============================================================
# CONNEXION À SHAREPOINT
# ============================================================

Write-Host "`n📍 Connexion à SharePoint..." -ForegroundColor Cyan
try {
    Connect-PnPOnline -Url $SiteUrl -Interactive -ErrorAction Stop
    Write-Host "✅ Connecté à $SiteUrl" -ForegroundColor Green
} catch {
    Write-Host "❌ Erreur connexion: $_" -ForegroundColor Red
    exit 1
}

# ============================================================
# CRÉER LES LISTES
# ============================================================

Write-Host "`n📋 Création des listes..." -ForegroundColor Cyan

# 1. Liste Employes
New-SPFxList -Title "Employes" -Description "Profils des employés"
Add-SPFxColumn -ListTitle "Employes" -ColumnName "Poste" -ColumnType "Text"
Add-SPFxColumn -ListTitle "Employes" -ColumnName "Departement" -ColumnType "Text"
Add-SPFxColumn -ListTitle "Employes" -ColumnName "Email" -ColumnType "Text"
Add-SPFxColumn -ListTitle "Employes" -ColumnName "CompetencesActuelles" -ColumnType "MultilineText"
Add-SPFxColumn -ListTitle "Employes" -ColumnName "CompetencesRequises" -ColumnType "MultilineText"
Add-SPFxColumn -ListTitle "Employes" -ColumnName "NiveauExperience" -ColumnType "Choice"

# 2. Liste Formations
New-SPFxList -Title "Formations" -Description "Catalogue des formations"
Add-SPFxColumn -ListTitle "Formations" -ColumnName "Description" -ColumnType "MultilineText"
Add-SPFxColumn -ListTitle "Formations" -ColumnName "CompetencesCouvertes" -ColumnType "MultilineText"
Add-SPFxColumn -ListTitle "Formations" -ColumnName "Niveau" -ColumnType "Choice"
Add-SPFxColumn -ListTitle "Formations" -ColumnName "Duree" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Formations" -ColumnName "Organisme" -ColumnType "Text"
Add-SPFxColumn -ListTitle "Formations" -ColumnName "Categorie" -ColumnType "Text"
Add-SPFxColumn -ListTitle "Formations" -ColumnName "NoteAverage" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Formations" -ColumnName "NbSuivi" -ColumnType "Number"

# 3. Liste Historique
New-SPFxList -Title "Historique" -Description "Formations suivies par les employés"
Add-SPFxColumn -ListTitle "Historique" -ColumnName "EmployeId" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Historique" -ColumnName "FormationId" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Historique" -ColumnName "FormationTitre" -ColumnType "Text"
Add-SPFxColumn -ListTitle "Historique" -ColumnName "DateSuivi" -ColumnType "Date"
Add-SPFxColumn -ListTitle "Historique" -ColumnName "Note" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Historique" -ColumnName "Commentaire" -ColumnType "MultilineText"

# 4. Liste DemandesFormation
New-SPFxList -Title "DemandesFormation" -Description "Demandes de formations"
Add-SPFxColumn -ListTitle "DemandesFormation" -ColumnName "EmployeId" -ColumnType "Number"
Add-SPFxColumn -ListTitle "DemandesFormation" -ColumnName "FormationId" -ColumnType "Number"
Add-SPFxColumn -ListTitle "DemandesFormation" -ColumnName "FormationTitre" -ColumnType "Text"
Add-SPFxColumn -ListTitle "DemandesFormation" -ColumnName "Statut" -ColumnType "Choice"
Add-SPFxColumn -ListTitle "DemandesFormation" -ColumnName "DateDemande" -ColumnType "Date"
Add-SPFxColumn -ListTitle "DemandesFormation" -ColumnName "Commentaire" -ColumnType "MultilineText"

# 5. Liste Certificats
New-SPFxList -Title "Certificats" -Description "Certificats obtenus"
Add-SPFxColumn -ListTitle "Certificats" -ColumnName "EmployeeId" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Certificats" -ColumnName "FormationId" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Certificats" -ColumnName "DateObtention" -ColumnType "Date"

# 6. Liste Recommandations (optionnelle)
New-SPFxList -Title "Recommandations" -Description "Recommandations générées (historique)"
Add-SPFxColumn -ListTitle "Recommandations" -ColumnName "EmployeId" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Recommandations" -ColumnName "FormationId" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Recommandations" -ColumnName "ScoreTotal" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Recommandations" -ColumnName "ScoreGap" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Recommandations" -ColumnName "ScorePopularite" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Recommandations" -ColumnName "ScoreCollaboratif" -ColumnType "Number"
Add-SPFxColumn -ListTitle "Recommandations" -ColumnName "GapsCombls" -ColumnType "MultilineText"
Add-SPFxColumn -ListTitle "Recommandations" -ColumnName "Raison" -ColumnType "MultilineText"
Add-SPFxColumn -ListTitle "Recommandations" -ColumnName "Priorite" -ColumnType "Choice"
Add-SPFxColumn -ListTitle "Recommandations" -ColumnName "DateGeneration" -ColumnType "Date"

Write-Host "`n✅ Listes créées avec succès!" -ForegroundColor Green

# ============================================================
# AJOUTER DES DONNÉES EXEMPLE (optionnel)
# ============================================================

if ($AddSampleData) {
    Write-Host "`n📊 Ajout de données exemple..." -ForegroundColor Cyan
    
    try {
        # Employés
        $employe1 = Add-PnPListItem -List "Employes" -Values @{
            Title = "Jean Dupont"
            Poste = "Développeur Senior"
            Departement = "Engineering"
            Email = "jean.dupont@company.com"
            CompetencesActuelles = '["Python","React","SQL"]'
            CompetencesRequises = '["Python","Machine Learning","TensorFlow"]'
            NiveauExperience = "Senior"
        }
        Write-Host "  ✅ Employé 'Jean Dupont' ajouté"
        
        # Formations
        $formation1 = Add-PnPListItem -List "Formations" -Values @{
            Title = "Machine Learning Avancé"
            Description = "Cours avancé ML avec Scikit-learn et TensorFlow"
            CompetencesCouvertes = '["Machine Learning","Python","TensorFlow","Scikit-learn"]'
            Niveau = "Avancé"
            Duree = 30
            Organisme = "DataCamp"
            Categorie = "Data Science"
            NoteAverage = 4.7
            NbSuivi = 45
        }
        Write-Host "  ✅ Formation 'Machine Learning Avancé' ajoutée"
        
        Write-Host "`n✅ Données exemple ajoutées!" -ForegroundColor Green
    } catch {
        Write-Host "⚠️  Erreur ajout données exemple: $_" -ForegroundColor Yellow
    }
}

# ============================================================
# RÉSUMÉ
# ============================================================

Write-Host "`n$('='*60)" -ForegroundColor Cyan
Write-Host "🎉 INITIALISATION COMPLÈTE!" -ForegroundColor Green
Write-Host "`n📋 Listes créées:" -ForegroundColor Cyan
Write-Host "  1. Employes"
Write-Host "  2. Formations"
Write-Host "  3. Historique"
Write-Host "  4. DemandesFormation"
Write-Host "  5. Certificats"
Write-Host "  6. Recommandations"

Write-Host "`n📚 Prochaines étapes:" -ForegroundColor Cyan
Write-Host "  1. Configurer les colonnes 'Choice' manuellement dans SharePoint"
Write-Host "     ├─ NiveauExperience: Junior / Confirmé / Senior"
Write-Host "     ├─ Niveau (Formations): Débutant / Intermédiaire / Avancé"
Write-Host "     ├─ Statut (DemandesFormation): En attente / Approuvé / Refusé"
Write-Host "     └─ Priorite (Recommandations): haute / moyenne / basse"
Write-Host "  2. Pré-remplir le catalogue de formations"
Write-Host "  3. Intégrer le widget React dans EmployeeWebPart"
Write-Host "`n🔗 Site: $SiteUrl"
Write-Host "$('='*60)`n" -ForegroundColor Cyan

# Déconnexion
Disconnect-PnPOnline

Write-Host "✅ Script terminé avec succès!" -ForegroundColor Green
