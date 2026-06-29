# ================================================================
# add_sharepoint_data.ps1
# Masse les données dans les listes SharePoint via REST API
# Usage: 
#   1. Lancer PowerShell en admin
#   2. .\add_sharepoint_data.ps1
# ================================================================

$siteUrl = "https://yml6b.sharepoint.com/sites/SkillFlow"

# --- Authentification interactive via navigateur
Write-Host "🔐 Connexion à SharePoint via le navigateur..." -ForegroundColor Cyan

# Installer PnP.PowerShell si manquant
if (-not (Get-Module -ListAvailable -Name "PnP.PowerShell")) {
    Write-Host "📦 Installation de PnP.PowerShell..." -ForegroundColor Yellow
    Install-Module -Name "PnP.PowerShell" -Force -AllowClobber -Scope CurrentUser
    Import-Module "PnP.PowerShell"
    Write-Host "✅ PnP.PowerShell installé!" -ForegroundColor Green
} else {
    Import-Module "PnP.PowerShell"
    Write-Host "✅ PnP.PowerShell déjà disponible!" -ForegroundColor Green
}

# Connexion interactive
Connect-PnPOnline -Url $siteUrl -UseWebLogin -ErrorAction Stop
Write-Host "✅ Connecté à $siteUrl`n" -ForegroundColor Green

# ── Helper ─────────────────────────────────────────────────────
function Add-IfNotExists {
    param($ListName, $TitleField, $TitleValue, $Values)
    try {
        $query = "<View><Query><Where><Eq><FieldRef Name='$TitleField'/><Value Type='Text'>$TitleValue</Value></Eq></Where></Query></View>"
        $existing = Get-PnPListItem -List $ListName -Query $query -ErrorAction SilentlyContinue
        if (-not $existing) {
            Add-PnPListItem -List $ListName -Values $Values | Out-Null
            Write-Host "  ✅ $ListName : '$TitleValue'" -ForegroundColor Green
        } else {
            Write-Host "  ⚠️  $ListName : '$TitleValue' (existe déjà)" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "  ❌ ERREUR $ListName / $TitleValue : $_" -ForegroundColor Red
    }
}

# ================================================================
# 1. BUDGETS FORMATION
# ================================================================
Write-Host "📊 Ajout des budgets formation..." -ForegroundColor Cyan

Add-IfNotExists "BudgetsFormation" "Title" "Budget Département IT" @{
    Title="Budget Département IT"; AnnualBudget=50000; Spent=18500; Forecast=25000; FiscalYear=2025
}
Add-IfNotExists "BudgetsFormation" "Title" "Budget Département RH" @{
    Title="Budget Département RH"; AnnualBudget=35000; Spent=12000; Forecast=18000; FiscalYear=2025
}
Add-IfNotExists "BudgetsFormation" "Title" "Budget Département Finance" @{
    Title="Budget Département Finance"; AnnualBudget=40000; Spent=9500; Forecast=20000; FiscalYear=2025
}
Add-IfNotExists "BudgetsFormation" "Title" "Budget Département Ventes" @{
    Title="Budget Département Ventes"; AnnualBudget=60000; Spent=32000; Forecast=45000; FiscalYear=2025
}

# ================================================================
# 2. SESSIONS
# ================================================================
Write-Host "`n📅 Ajout des sessions..." -ForegroundColor Cyan

Add-IfNotExists "Sessions" "Title" "S-REACT-2025-001" @{
    Title="S-REACT-2025-001"
    FormationId=1
    FormationTitre="React Expert 2025"
    FormateurId=1
    TrainerId=1
    FormateurNom="Ahmed Ben Ali"
    SessionStartDate=[DateTime]::Parse("2025-04-15T09:00:00")
    SessionEndDate=[DateTime]::Parse("2025-04-17T17:00:00")
    HeureDebut="09:00"
    HeureFin="17:00"
    MaxParticipants=15
    PlacesOccupees=8
    Location="Salle A-101"
    Status="In Progress"
    Statut="Confirmée"
}
Add-IfNotExists "Sessions" "Title" "S-MGT-2025-002" @{
    Title="S-MGT-2025-002"
    FormationId=2
    FormationTitre="Management Agile"
    FormateurId=1
    TrainerId=1
    FormateurNom="Ahmed Ben Ali"
    SessionStartDate=[DateTime]::Parse("2025-05-05T08:30:00")
    SessionEndDate=[DateTime]::Parse("2025-05-06T17:30:00")
    HeureDebut="08:30"
    HeureFin="17:30"
    MaxParticipants=20
    PlacesOccupees=12
    Location="Salle B-202"
    Status="Scheduled"
    Statut="Programmée"
}
Add-IfNotExists "Sessions" "Title" "S-CNV-2025-003" @{
    Title="S-CNV-2025-003"
    FormationId=3
    FormationTitre="Communication Non-Violente"
    FormateurId=1
    TrainerId=1
    FormateurNom="Ahmed Ben Ali"
    SessionStartDate=[DateTime]::Parse("2025-03-10T09:00:00")
    SessionEndDate=[DateTime]::Parse("2025-03-11T16:00:00")
    HeureDebut="09:00"
    HeureFin="16:00"
    MaxParticipants=12
    PlacesOccupees=12
    Location="En ligne"
    Status="Completed"
    Statut="Terminée"
}

# ================================================================
# 3. RESSOURCES
# ================================================================
Write-Host "`n📁 Ajout des ressources..." -ForegroundColor Cyan

Add-IfNotExists "Ressources" "Title" "Support_React_Module1.pdf" @{
    Title="Support_React_Module1.pdf"; Type="PDF"; Categorie="Document"
    Description="Module 1 - Introduction React - 45 slides"; Status="Validé"
}
Add-IfNotExists "Ressources" "Title" "Video_Hooks_React.mp4" @{
    Title="Video_Hooks_React.mp4"; Type="Vidéo"; Categorie="Media"
    Description="Tutoriel React Hooks - 35 min"; Status="Validé"
}
Add-IfNotExists "Ressources" "Title" "Quiz_ReactJS_Module2.json" @{
    Title="Quiz_ReactJS_Module2.json"; Type="PDF"; Categorie="Evaluation"
    Description="QCM 20 questions sur les composants"; Status="En révision"
}
Add-IfNotExists "Ressources" "Title" "Support_Agile_Complet.pdf" @{
    Title="Support_Agile_Complet.pdf"; Type="PDF"; Categorie="Document"
    Description="Support complet Scrum Kanban"; Status="Validé"
}
Add-IfNotExists "Ressources" "Title" "Archive_Exercices.zip" @{
    Title="Archive_Exercices.zip"; Type="Archive"; Categorie="Document"
    Description="Exercices pratiques avec solutions"; Status="Validé"
}

# ================================================================
# 4. SESSION PARTICIPANTS
# ================================================================
Write-Host "`n👥 Ajout des participants..." -ForegroundColor Cyan

# Récupérer l'ID de la premiere session
$sessionItems = Get-PnPListItem -List "Sessions" -Query "<View><Query><Where><Eq><FieldRef Name='Title'/><Value Type='Text'>S-REACT-2025-001</Value></Eq></Where></Query></View>"
$sid = if ($sessionItems) { $sessionItems[0].Id } else { 1 }

Add-IfNotExists "SessionParticipants" "Title" "Parti-React-Ali" @{
    Title="Parti-React-Ali"; SessionId=$sid; EmployeId=1
    EmployeNom="Ali Cherif"; EmployeEmail="ali.cherif@skillflow.com"
    EnrollmentDate=[DateTime]::Now; Status="Attended"
    EvaluationScore=16; EvaluationComments="Excellent travail"
}
Add-IfNotExists "SessionParticipants" "Title" "Parti-React-Sara" @{
    Title="Parti-React-Sara"; SessionId=$sid; EmployeId=2
    EmployeNom="Sara Mansour"; EmployeEmail="sara.mansour@skillflow.com"
    EnrollmentDate=[DateTime]::Now; Status="Attended"
    EvaluationScore=14; EvaluationComments="Très bon niveau"
}
Add-IfNotExists "SessionParticipants" "Title" "Parti-React-Mohamed" @{
    Title="Parti-React-Mohamed"; SessionId=$sid; EmployeId=3
    EmployeNom="Mohamed Karim"; EmployeEmail="m.karim@skillflow.com"
    EnrollmentDate=[DateTime]::Now; Status="NoShow"
    EvaluationScore=0; EvaluationComments=""
}

# ================================================================
# 5. EVALUATIONS
# ================================================================
Write-Host "`n⭐ Ajout des évaluations..." -ForegroundColor Cyan

Add-IfNotExists "Evaluations" "Title" "Eval-S1-Ali" @{
    Title="Eval-S1-Ali"; SessionId=$sid; EmployeId=1; InscriptionId=1
    ComprehensionScore=17; SkillAcquisitionScore=16; ParticipationScore=18; OverallScore=17
    Feedback="Très bonne maîtrise des concepts."
}
Add-IfNotExists "Evaluations" "Title" "Eval-S1-Sara" @{
    Title="Eval-S1-Sara"; SessionId=$sid; EmployeId=2; InscriptionId=2
    ComprehensionScore=15; SkillAcquisitionScore=14; ParticipationScore=13; OverallScore=14
    Feedback="Bon niveau général."
}

Write-Host "`n🎉 TERMINÉ! Données ajoutées dans SharePoint." -ForegroundColor Magenta
Write-Host "► Rechargez le Workbench SharePoint pour voir les données." -ForegroundColor White
