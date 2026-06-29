# ===================================================================
# populate-competences-rest.ps1
# Alternative compatible PowerShell 5.1 - Utilise REST API SharePoint
# ===================================================================

$SiteUrl = "https://yml6b.sharepoint.com/sites/SkillFlow"
$ListName = "Competences"

Write-Host "🔐 SkillFlow - Remplissage Competences (REST API)" -ForegroundColor Cyan
Write-Host "=================================================="

# Récupérer les credentials
$credentials = Get-Credential -Message "Entrez vos credentials SharePoint"
$authHeader = @{
    Authorization = "Basic " + [System.Convert]::ToBase64String([System.Text.Encoding]::ASCII.GetBytes("$($credentials.UserName):$($credentials.GetNetworkCredential().Password)"))
}

# Compétences à ajouter
$competences = @(
    @{ Title = "Excel Avance"; Description = "Maitrise Excel avec fonctions avancees"; Categorie = "Informatique"; Niveau = "Expert"; Status = "Active" },
    @{ Title = "Power BI"; Description = "Creation de dashboards et rapports BI"; Categorie = "Data Analytics"; Niveau = "Intermediaire"; Status = "Active" },
    @{ Title = "Python"; Description = "Programmation Python et scripting"; Categorie = "Programmation"; Niveau = "Intermediaire"; Status = "Active" },
    @{ Title = "Leadership"; Description = "Competences de management et leadership"; Categorie = "Management"; Niveau = "Expert"; Status = "Active" },
    @{ Title = "Gestion de Projet"; Description = "Methodes Agile et Waterfall"; Categorie = "Gestion"; Niveau = "Expert"; Status = "Active" },
    @{ Title = "Communication"; Description = "Communication orale et ecrite"; Categorie = "Soft Skills"; Niveau = "Intermediaire"; Status = "Active" },
    @{ Title = "Cybersecurite"; Description = "Principes et pratiques de cybersecurite"; Categorie = "Securite"; Niveau = "Intermediaire"; Status = "Active" },
    @{ Title = "Azure Cloud"; Description = "Infrastructure et services cloud Azure"; Categorie = "Cloud"; Niveau = "Intermediaire"; Status = "Active" },
    @{ Title = "SQL Server"; Description = "Bases de donnees et requetes SQL"; Categorie = "Base de Donnees"; Niveau = "Expert"; Status = "Active" },
    @{ Title = "Negociation"; Description = "Techniques de negociation commerciale"; Categorie = "Soft Skills"; Niveau = "Intermediaire"; Status = "Active" },
    @{ Title = "Creativite"; Description = "Pensee creative et innovation"; Categorie = "Soft Skills"; Niveau = "Intermediaire"; Status = "Active" },
    @{ Title = "Travail en Equipe"; Description = "Collaboration et esprit d'equipe"; Categorie = "Soft Skills"; Niveau = "Intermediaire"; Status = "Active" }
)

# Trouver le GUID de la liste
$listUri = "$SiteUrl/_api/web/lists/getByTitle('$ListName')"
try {
    $listResponse = Invoke-RestMethod -Uri $listUri -Headers $authHeader -Method Get -ContentType "application/json"
    $listId = $listResponse.Id
    Write-Host "✅ Liste trouvée: $ListName (ID: $listId)" -ForegroundColor Green
} catch {
    Write-Host "❌ Erreur: Impossible de trouver la liste '$ListName'" -ForegroundColor Red
    Write-Host $_.Exception.Message
    exit
}

# Ajouter les compétences
Write-Host ""
Write-Host "Ajout de $($competences.Count) compétences..." -ForegroundColor Yellow

$addedCount = 0
$errorCount = 0

foreach ($comp in $competences) {
    try {
        $body = @{
            Title = $comp.Title
            Description = $comp.Description
            Categorie = $comp.Categorie
            Niveau = $comp.Niveau
            Status = $comp.Status
        } | ConvertTo-Json

        $itemUri = "$SiteUrl/_api/web/lists/getByTitle('$ListName')/items"
        $response = Invoke-RestMethod -Uri $itemUri -Headers $authHeader -Method Post -ContentType "application/json" -Body $body
        
        Write-Host "  ✅ $($comp.Title)" -ForegroundColor Green
        $addedCount++
    } catch {
        Write-Host "  ❌ $($comp.Title) - Erreur: $($_.Exception.Message)" -ForegroundColor Red
        $errorCount++
    }
}

Write-Host ""
Write-Host "=================================================="
Write-Host "📊 RÉSUMÉ"
Write-Host "=================================================="
Write-Host "✅ Compétences ajoutées: $addedCount/$($competences.Count)" -ForegroundColor Green
if ($errorCount -gt 0) {
    Write-Host "❌ Erreurs: $errorCount" -ForegroundColor Red
}
Write-Host ""
Write-Host "Script terminé!" -ForegroundColor Green
