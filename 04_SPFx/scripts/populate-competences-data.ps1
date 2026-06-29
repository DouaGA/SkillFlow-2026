# ===================================================================
# populate-competences-data.ps1
# Peuple la liste Competences pour SkillFlow
# ===================================================================

$SiteUrl = "https://yml6b.sharepoint.com/sites/SkillFlow"

Write-Host "Connexion a SharePoint..." -ForegroundColor Cyan
Connect-PnPOnline -Url $SiteUrl -UseWebLogin
Write-Host "Connecte a $SiteUrl" -ForegroundColor Green

# -----------------------------------------------------------------
# PEUPLER LA LISTE COMPETENCES
# -----------------------------------------------------------------
Write-Host ""
Write-Host "========================================"
Write-Host " AJOUT DES COMPETENCES"
Write-Host "========================================"

$existingFieldsCompetences = Get-PnPField -List "Competences" | Select-Object -ExpandProperty InternalName

$competences = @(
    [PSCustomObject]@{ Title = "Excel Avance"; Description = "Maitrise Excel avec fonctions avancees"; Categorie = "Informatique"; Niveau = "Expert"; Status = "Active" },
    [PSCustomObject]@{ Title = "Power BI"; Description = "Creation de dashboards et rapports BI"; Categorie = "Data Analytics"; Niveau = "Intermediaire"; Status = "Active" },
    [PSCustomObject]@{ Title = "Python"; Description = "Programmation Python et scripting"; Categorie = "Programmation"; Niveau = "Intermediaire"; Status = "Active" },
    [PSCustomObject]@{ Title = "Leadership"; Description = "Competences de management et leadership"; Categorie = "Management"; Niveau = "Expert"; Status = "Active" },
    [PSCustomObject]@{ Title = "Gestion de Projet"; Description = "Methodes Agile et Waterfall"; Categorie = "Gestion"; Niveau = "Expert"; Status = "Active" },
    [PSCustomObject]@{ Title = "Communication"; Description = "Communication orale et ecrite"; Categorie = "Soft Skills"; Niveau = "Intermediaire"; Status = "Active" },
    [PSCustomObject]@{ Title = "Cybersecurite"; Description = "Principes et pratiques de cybersecurite"; Categorie = "Securite"; Niveau = "Intermediaire"; Status = "Active" },
    [PSCustomObject]@{ Title = "Azure Cloud"; Description = "Infrastructure et services cloud Azure"; Categorie = "Cloud"; Niveau = "Intermediaire"; Status = "Active" },
    [PSCustomObject]@{ Title = "SQL Server"; Description = "Bases de donnees et requetes SQL"; Categorie = "Base de Donnees"; Niveau = "Expert"; Status = "Active" },
    [PSCustomObject]@{ Title = "Negociation"; Description = "Techniques de negociation commerciale"; Categorie = "Soft Skills"; Niveau = "Intermediaire"; Status = "Active" },
    [PSCustomObject]@{ Title = "Creativite"; Description = "Pensee creative et innovation"; Categorie = "Soft Skills"; Niveau = "Intermediaire"; Status = "Active" },
    [PSCustomObject]@{ Title = "Travail en Equipe"; Description = "Collaboration et esprit d'equipe"; Categorie = "Soft Skills"; Niveau = "Intermediaire"; Status = "Active" }
)

Write-Host ""
Write-Host "Ajout de $($competences.Count) competences..." -ForegroundColor Yellow

$addedCount = 0
foreach ($comp in $competences) {
    try {
        $itemData = @{ Title = $comp.Title }
        if ($existingFieldsCompetences -contains "Description") { $itemData["Description"] = $comp.Description }
        if ($existingFieldsCompetences -contains "Categorie") { $itemData["Categorie"] = $comp.Categorie }
        if ($existingFieldsCompetences -contains "Niveau") { $itemData["Niveau"] = $comp.Niveau }
        if ($existingFieldsCompetences -contains "Status") { $itemData["Status"] = $comp.Status }
        
        Add-PnPListItem -List "Competences" -Values $itemData | Out-Null
        Write-Host "  ✅ $($comp.Title) ($($comp.Categorie))" -ForegroundColor Green
        $addedCount++
    } catch {
        Write-Host "  ❌ ERREUR pour $($comp.Title): $_" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "========================================"
Write-Host " RÉSUMÉ"
Write-Host "========================================"
Write-Host "Competences ajoutees: $addedCount/$($competences.Count)" -ForegroundColor Green
Write-Host ""
Write-Host "✅ Script termine!" -ForegroundColor Green
