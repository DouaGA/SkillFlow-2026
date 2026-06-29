
# ===================================================================
# populate-rh-data.ps1
# Verifie les colonnes et peuple les listes SharePoint pour le RH Portal
# ===================================================================

$SiteUrl = "https://yml6b.sharepoint.com/sites/SkillFlow"

Write-Host "Connexion a SharePoint..." -ForegroundColor Cyan
Connect-PnPOnline -Url $SiteUrl -UseWebLogin
Write-Host "Connecte a $SiteUrl" -ForegroundColor Green

# -----------------------------------------------------------------
# FONCTION: Afficher les colonnes d une liste
# -----------------------------------------------------------------
function Show-ListColumns {
    param([string]$ListName)
    Write-Host ""
    Write-Host "Colonnes de la liste '$ListName':" -ForegroundColor Yellow
    try {
        $skipFields = @("ContentType","Attachments","ContentTypeId","_UIVersionString","Edit","LinkTitleNoMenu","LinkTitle","DocIcon","_HasCopyDestinations","_CopySource","owshiddenversion","WorkflowVersion","_UIVersion","Created_x0020_Date","File_x0020_Type","ItemChildCount","FolderChildCount","AppAuthor","AppEditor")
        $fields = Get-PnPField -List $ListName | Where-Object { $_.Hidden -eq $false -and $skipFields -notcontains $_.InternalName }
        foreach ($f in $fields) {
            Write-Host "  InternalName='$($f.InternalName)' | DisplayName='$($f.Title)' | Type='$($f.TypeDisplayName)'"
        }
    } catch {
        Write-Host "  ERREUR - Liste '$ListName' introuvable: $_" -ForegroundColor Red
    }
}

# -----------------------------------------------------------------
# ETAPE 1 - Verifier les colonnes de chaque liste
# -----------------------------------------------------------------
Write-Host ""
Write-Host "========================================"
Write-Host " VERIFICATION DES COLONNES"
Write-Host "========================================"

Show-ListColumns "Employes"
Show-ListColumns "Sessions"
Show-ListColumns "DemandesFormation"
Show-ListColumns "BudgetsFormation"

Write-Host ""
Write-Host "----------------------------------------"
Write-Host ""

# -----------------------------------------------------------------
# ETAPE 2 - Peupler la liste Employes
# -----------------------------------------------------------------
Write-Host "Ajout des employes dans la liste 'Employes'..." -ForegroundColor Cyan

$existingFieldsEmployes = Get-PnPField -List "Employes" | Select-Object -ExpandProperty InternalName

$employees = @(
    [PSCustomObject]@{ Title = "Ahmed Ben Ali";   Email = "ahmed.benali@yml6b.onmicrosoft.com";   Departement = "Informatique"; Actif = $true  },
    [PSCustomObject]@{ Title = "Fatma Trabelsi";  Email = "fatma.trabelsi@yml6b.onmicrosoft.com"; Departement = "RH";           Actif = $true  },
    [PSCustomObject]@{ Title = "Mohamed Gharbi";  Email = "mohamed.gharbi@yml6b.onmicrosoft.com"; Departement = "Finance";      Actif = $true  },
    [PSCustomObject]@{ Title = "Leila Bouaziz";   Email = "leila.bouaziz@yml6b.onmicrosoft.com";  Departement = "Marketing";   Actif = $true  },
    [PSCustomObject]@{ Title = "Karim Mansour";   Email = "karim.mansour@yml6b.onmicrosoft.com";  Departement = "Informatique"; Actif = $true  }
)

foreach ($emp in $employees) {
    try {
        $itemData = @{ Title = $emp.Title }
        if ($existingFieldsEmployes -contains "Email")        { $itemData["Email"]        = $emp.Email }
        if ($existingFieldsEmployes -contains "Departement")  { $itemData["Departement"]  = $emp.Departement }
        if ($existingFieldsEmployes -contains "Actif")        { $itemData["Actif"]        = $emp.Actif }
        if ($existingFieldsEmployes -contains "BudgetAnnuel") { $itemData["BudgetAnnuel"] = 5000 }

        Add-PnPListItem -List "Employes" -Values $itemData | Out-Null
        Write-Host "  OK: $($emp.Title) ($($emp.Departement))" -ForegroundColor Green
    } catch {
        Write-Host "  ERREUR pour $($emp.Title): $_" -ForegroundColor Red
    }
}

# -----------------------------------------------------------------
# ETAPE 3 - Peupler la liste Sessions
# -----------------------------------------------------------------
Write-Host ""
Write-Host "Ajout des sessions dans la liste 'Sessions'..." -ForegroundColor Cyan

$existingFieldsSessions = Get-PnPField -List "Sessions" | Select-Object -ExpandProperty InternalName

$sessions = @(
    [PSCustomObject]@{ Title = "Session Excel Avance";        FormationTitre = "Excel Avance";                 PlacesMax = 20; PlacesOccupees = 15; Statut = "Confirmee" },
    [PSCustomObject]@{ Title = "Session Leadership";           FormationTitre = "Leadership Management";        PlacesMax = 15; PlacesOccupees = 12; Statut = "Confirmee" },
    [PSCustomObject]@{ Title = "Session PowerBI";              FormationTitre = "Power BI Dashboard";           PlacesMax = 10; PlacesOccupees = 8;  Statut = "Programmee" },
    [PSCustomObject]@{ Title = "Session Python Debutant";     FormationTitre = "Python pour les Debutants";    PlacesMax = 12; PlacesOccupees = 10; Statut = "Confirmee" },
    [PSCustomObject]@{ Title = "Session Gestion de Projet";   FormationTitre = "Gestion de Projet Agile";      PlacesMax = 20; PlacesOccupees = 18; Statut = "Terminee" }
)

foreach ($session in $sessions) {
    try {
        $itemData = @{ Title = $session.Title }
        if ($existingFieldsSessions -contains "FormationTitre")  { $itemData["FormationTitre"]  = $session.FormationTitre }
        if ($existingFieldsSessions -contains "PlacesMax")        { $itemData["PlacesMax"]        = $session.PlacesMax }
        if ($existingFieldsSessions -contains "PlacesOccupees")   { $itemData["PlacesOccupees"]   = $session.PlacesOccupees }
        if ($existingFieldsSessions -contains "Statut")           { $itemData["Statut"]           = $session.Statut }
        if ($existingFieldsSessions -contains "Status")           { $itemData["Status"]           = $session.Statut }
        if ($existingFieldsSessions -contains "FormateurNom")     { $itemData["FormateurNom"]     = "Dr. Ahmed Ben Ali" }
        if ($existingFieldsSessions -contains "FormationId")      { $itemData["FormationId"]      = 1 }
        if ($existingFieldsSessions -contains "FormateurId")      { $itemData["FormateurId"]      = 1 }

        Add-PnPListItem -List "Sessions" -Values $itemData | Out-Null
        Write-Host "  OK: $($session.Title) ($($session.PlacesOccupees)/$($session.PlacesMax) places)" -ForegroundColor Green
    } catch {
        Write-Host "  ERREUR pour $($session.Title): $_" -ForegroundColor Red
    }
}

# -----------------------------------------------------------------
# ETAPE 4 - Peupler la liste DemandesFormation
# -----------------------------------------------------------------
Write-Host ""
Write-Host "Ajout des demandes dans 'DemandesFormation'..." -ForegroundColor Cyan

$existingFieldsDemandes = Get-PnPField -List "DemandesFormation" | Select-Object -ExpandProperty InternalName

$demandes = @(
    [PSCustomObject]@{ Title = "Demande Formation Excel";      FormationTitre = "Excel Avance";           Status = "Pending RH";  ManagerNom = "Ahmed Ben Ali";   Justification = "Amelioration des competences bureautiques"; EmployeId = 1; Departement = "Informatique"; BudgetDemande = 1200; Priorite = "Haute"   },
    [PSCustomObject]@{ Title = "Demande Formation Leadership"; FormationTitre = "Leadership Management";  Status = "Submitted";    ManagerNom = "Fatma Trabelsi";  Justification = "Developpement du management intermediaire"; EmployeId = 2; Departement = "RH";           BudgetDemande = 2500; Priorite = "Normale" },
    [PSCustomObject]@{ Title = "Demande Formation PowerBI";    FormationTitre = "Power BI Dashboard";     Status = "Approved";     ManagerNom = "Ahmed Ben Ali";   Justification = "Analyse et reporting des donnees RH";       EmployeId = 3; Departement = "Finance";       BudgetDemande = 1800; Priorite = "Haute"   },
    [PSCustomObject]@{ Title = "Demande Formation Python";     FormationTitre = "Python pour Debutants";  Status = "Pending RH";   ManagerNom = "Mohamed Gharbi";  Justification = "Automatisation des taches comptables";      EmployeId = 3; Departement = "Finance";       BudgetDemande = 900;  Priorite = "Normale" },
    [PSCustomObject]@{ Title = "Demande Gestion Projet";       FormationTitre = "Gestion de Projet Agile";Status = "Submitted";    ManagerNom = "Leila Bouaziz";   Justification = "Mise en place des methodes Agile";          EmployeId = 4; Departement = "Marketing";     BudgetDemande = 3000; Priorite = "Basse"   }
)

foreach ($d in $demandes) {
    try {
        $itemData = @{ Title = $d.Title }
        if ($existingFieldsDemandes -contains "FormationTitre") { $itemData["FormationTitre"] = $d.FormationTitre }
        if ($existingFieldsDemandes -contains "Status")         { $itemData["Status"]         = $d.Status }
        if ($existingFieldsDemandes -contains "ManagerNom")     { $itemData["ManagerNom"]     = $d.ManagerNom }
        if ($existingFieldsDemandes -contains "Justification")  { $itemData["Justification"]  = $d.Justification }
        if ($existingFieldsDemandes -contains "EmployeId")      { $itemData["EmployeId"]      = $d.EmployeId }
        if ($existingFieldsDemandes -contains "Departement")    { $itemData["Departement"]    = $d.Departement }
        if ($existingFieldsDemandes -contains "BudgetDemande")  { $itemData["BudgetDemande"]  = $d.BudgetDemande }
        if ($existingFieldsDemandes -contains "Priorite")       { $itemData["Priorite"]       = $d.Priorite }

        Add-PnPListItem -List "DemandesFormation" -Values $itemData | Out-Null
        Write-Host "  OK: $($d.Title) [Status: $($d.Status)]" -ForegroundColor Green
    } catch {
        Write-Host "  ERREUR pour $($d.Title): $_" -ForegroundColor Red
    }
}

# -----------------------------------------------------------------
# ETAPE 5 - Peupler la liste BudgetsFormation
# -----------------------------------------------------------------
Write-Host ""
Write-Host "Ajout des budgets dans 'BudgetsFormation'..." -ForegroundColor Cyan

$existingFieldsBudgets = Get-PnPField -List "BudgetsFormation" | Select-Object -ExpandProperty InternalName

$budgets = @(
    [PSCustomObject]@{ Title = "Informatique"; AnnualBudget = 50000; Spent = 22000; FiscalYear = 2026 },
    [PSCustomObject]@{ Title = "RH";           AnnualBudget = 30000; Spent = 12000; FiscalYear = 2026 },
    [PSCustomObject]@{ Title = "Finance";      AnnualBudget = 25000; Spent = 8000;  FiscalYear = 2026 },
    [PSCustomObject]@{ Title = "Marketing";    AnnualBudget = 20000; Spent = 5000;  FiscalYear = 2026 }
)

foreach ($b in $budgets) {
    try {
        $itemData = @{ Title = $b.Title }
        if ($existingFieldsBudgets -contains "AnnualBudget")  { $itemData["AnnualBudget"]  = $b.AnnualBudget }
        if ($existingFieldsBudgets -contains "BudgetAnnuel")  { $itemData["BudgetAnnuel"]  = $b.AnnualBudget }
        if ($existingFieldsBudgets -contains "Spent")          { $itemData["Spent"]          = $b.Spent }
        if ($existingFieldsBudgets -contains "BudgetConsomme") { $itemData["BudgetConsomme"] = $b.Spent }
        if ($existingFieldsBudgets -contains "FiscalYear")     { $itemData["FiscalYear"]     = $b.FiscalYear }

        Add-PnPListItem -List "BudgetsFormation" -Values $itemData | Out-Null
        Write-Host "  OK: $($b.Title) - Budget: $($b.AnnualBudget) DT / Consomme: $($b.Spent) DT" -ForegroundColor Green
    } catch {
        Write-Host "  ERREUR pour $($b.Title): $_" -ForegroundColor Red
    }
}

# -----------------------------------------------------------------
# RESUME FINAL
# -----------------------------------------------------------------
Write-Host ""
Write-Host "========================================"
Write-Host " PEUPLEMENT TERMINE"
Write-Host "========================================"

Write-Host ""
Write-Host "Nombre d items dans chaque liste:" -ForegroundColor Yellow
foreach ($list in @("Employes", "Sessions", "DemandesFormation", "BudgetsFormation")) {
    try {
        $count = (Get-PnPListItem -List $list).Count
        Write-Host "  $list : $count item(s)" -ForegroundColor White
    } catch {
        Write-Host "  $list : ERREUR - Inaccessible" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "Verifie maintenant le portail RH dans SharePoint Workbench."

Disconnect-PnPOnline
Write-Host "Deconnecte." -ForegroundColor Gray
