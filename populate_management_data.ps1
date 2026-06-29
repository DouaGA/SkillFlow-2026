# ================================================================
# populate_management_data.ps1 - Synchronisation Live & BI
# Peuple la liste SharePoint 'DemandesFormation' à partir du dataset ETL
# ================================================================

$siteUrl = "https://yml6b.sharepoint.com/sites/SkillFlow"
$csvPath = ".\04_SPFx\src\shared\data\bi\management_analytics_dataset.csv"

# --- Vérification du fichier CSV
if (-not (Test-Path $csvPath)) {
    Write-Host "❌ Erreur: Le fichier CSV est introuvable à l'adresse $csvPath" -ForegroundColor Red
    exit
}

# --- Importation des données
$data = Import-Csv -Path $csvPath -Delimiter ";" -Encoding utf8

# --- Connexion SharePoint
Write-Host "🌐 Connexion à SharePoint ($siteUrl)..." -ForegroundColor Cyan
Connect-PnPOnline -Url $siteUrl -UseWebLogin

Write-Host "`n📊 Début de l'injection de $($data.Count) demandes..." -ForegroundColor Magenta

foreach ($row in $data) {
    # Mapping du statut pour SharePoint
    $spStatut = switch ($row.Statut_Final) {
        "Approuvee" { "Validée RH" }
        "Rejetee"   { "Refusée" }
        "En Attente Manager" { "En attente Manager" }
        "En Attente RH" { "En attente RH" }
        Default { "Soumise" }
    }

    $itemValues = @{
        "Title"             = $row.ID_Demande;
        "FormationTitre"    = "Formation " + $row.Domaine; # Simulation du titre
        "Departement"       = $row.Departement;
        "BudgetDemande"     = [int]$row.Budget_Demande;
        "Statut"            = $spStatut;
        "DateSoumission"    = [DateTime]::Parse($row.Date_Soumission);
        "EmployeNom"        = "Collaborateur " + $row.Departement;
        "ManagerNom"        = "Manager " + $row.Departement;
    }

    try {
        Add-PnPListItem -List "DemandesFormation" -Values $itemValues | Out-Null
        Write-Host "  ✅ Ajouté: $($row.ID_Demande) ($($row.Departement))" -ForegroundColor Green
    } catch {
        Write-Host "  ❌ Erreur sur $($row.ID_Demande): $_" -ForegroundColor Red
    }
}

Write-Host "`n🎉 SYNCHRONISATION TERMINÉE!" -ForegroundColor Cyan
Write-Host "► Vos 200 demandes sont maintenant visibles dans le Portail Admin SPFx et dans Power BI." -ForegroundColor Yellow
