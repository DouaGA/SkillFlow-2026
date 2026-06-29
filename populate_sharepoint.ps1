# ================================================================
# populate_sharepoint.ps1 - Peuple les listes SharePoint SkillFlow
# Exécuter: .\populate_sharepoint.ps1
# ================================================================

$siteUrl = "https://yml6b.sharepoint.com/sites/SkillFlow"

# --- Authentification via Device Login (s'ouvre dans le navigateur)
Connect-PnPOnline -Url $siteUrl -UseWebLogin

Write-Host "`n✅ Connecté à $siteUrl" -ForegroundColor Green

# ================================================================
# 1. BUDGETS FORMATION
# ================================================================
Write-Host "`n📊 Peuplement de BudgetsFormation..." -ForegroundColor Cyan

$budgets = @(
    @{ Title="Budget IT";      AnnualBudget=50000; Spent=18500; Forecast=25000; FiscalYear=2025 },
    @{ Title="Budget RH";      AnnualBudget=35000; Spent=12000; Forecast=18000; FiscalYear=2025 },
    @{ Title="Budget Finance";  AnnualBudget=40000; Spent=9500;  Forecast=20000; FiscalYear=2025 },
    @{ Title="Budget Ventes";  AnnualBudget=60000; Spent=32000; Forecast=45000; FiscalYear=2025 }
)

foreach ($b in $budgets) {
    try {
        $exists = Get-PnPListItem -List "BudgetsFormation" -Query "<View><Query><Where><Eq><FieldRef Name='Title'/><Value Type='Text'>$($b.Title)</Value></Eq></Where></Query></View>" -ErrorAction SilentlyContinue
        if (-not $exists) {
            Add-PnPListItem -List "BudgetsFormation" -Values $b | Out-Null
            Write-Host "  ✅ Ajouté: $($b.Title)" -ForegroundColor Green
        } else {
            Write-Host "  ⚠️  Existe déjà: $($b.Title)" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "  ❌ Erreur lors de l'ajout de $($b.Title): $_" -ForegroundColor Red
    }
}

# ================================================================
# 2. SESSIONS
# ================================================================
Write-Host "`n📅 Peuplement de Sessions..." -ForegroundColor Cyan

$sessions = @(
    @{
        Title="S-REACT-2025-001"; FormationId=1; FormationTitre="React Expert 2025";
        FormateurId=1; TrainerId=1; FormateurNom="Ahmed Ben Ali";
        DateDebut=[DateTime]::Parse("2025-04-15"); SessionStartDate=[DateTime]::Parse("2025-04-15");
        DateFin=[DateTime]::Parse("2025-04-17"); SessionEndDate=[DateTime]::Parse("2025-04-17");
        HeureDebut="09:00"; HeureFin="17:00";
        PlacesMax=15; MaxParticipants=15; PlacesOccupees=8;
        Salle="Salle A-101"; Location="Salle A-101";
        Statut="Confirmée"; Status="In Progress"
    },
    @{
        Title="S-MGT-2025-002"; FormationId=2; FormationTitre="Management Agile";
        FormateurId=1; TrainerId=1; FormateurNom="Ahmed Ben Ali";
        DateDebut=[DateTime]::Parse("2025-05-05"); SessionStartDate=[DateTime]::Parse("2025-05-05");
        DateFin=[DateTime]::Parse("2025-05-06"); SessionEndDate=[DateTime]::Parse("2025-05-06");
        HeureDebut="08:30"; HeureFin="17:30";
        PlacesMax=20; MaxParticipants=20; PlacesOccupees=12;
        Salle="Salle B-202"; Location="Salle B-202";
        Statut="Programmée"; Status="Scheduled"
    },
    @{
        Title="S-CNV-2025-003"; FormationId=3; FormationTitre="Communication Non-Violente";
        FormateurId=1; TrainerId=1; FormateurNom="Ahmed Ben Ali";
        DateDebut=[DateTime]::Parse("2025-03-10"); SessionStartDate=[DateTime]::Parse("2025-03-10");
        DateFin=[DateTime]::Parse("2025-03-11"); SessionEndDate=[DateTime]::Parse("2025-03-11");
        HeureDebut="09:00"; HeureFin="16:00";
        PlacesMax=12; MaxParticipants=12; PlacesOccupees=12;
        Salle="En ligne"; Location="En ligne";
        Statut="Terminée"; Status="Completed"
    }
)

foreach ($s in $sessions) {
    try {
        $exists = Get-PnPListItem -List "Sessions" -Query "<View><Query><Where><Eq><FieldRef Name='Title'/><Value Type='Text'>$($s.Title)</Value></Eq></Where></Query></View>" -ErrorAction SilentlyContinue
        if (-not $exists) {
            Add-PnPListItem -List "Sessions" -Values $s | Out-Null
            Write-Host "  ✅ Ajouté: $($s.Title)" -ForegroundColor Green
        } else {
            Write-Host "  ⚠️  Existe déjà: $($s.Title)" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "  ❌ Erreur lors de l'ajout de $($s.Title): $_" -ForegroundColor Red
    }
}

# ================================================================
# 3. RESSOURCES
# ================================================================
Write-Host "`n📁 Peuplement de Ressources..." -ForegroundColor Cyan

$ressources = @(
    @{ Title="Support_React_Module1.pdf"; Type="PDF";    Categorie="Document";  Description="Module 1 - Introduction à React - 45 slides";   Status="Validé" },
    @{ Title="Video_Hooks_React.mp4";     Type="Vidéo";  Categorie="Media";     Description="Tutoriel vidéo sur les React Hooks - 35 min";     Status="Validé" },
    @{ Title="Quiz_ReactJS_Module2.json"; Type="PDF";    Categorie="Evaluation"; Description="QCM 20 questions sur les composants React";       Status="En révision" },
    @{ Title="Support_Agile_Complet.pdf"; Type="PDF";    Categorie="Document";  Description="Support complet Management Agile - Scrum & Kanban"; Status="Validé" },
    @{ Title="Archive_Exercices.zip";     Type="Archive"; Categorie="Document"; Description="Exercices pratiques avec solutions corrigées";       Status="Validé" }
)

foreach ($r in $ressources) {
    try {
        $exists = Get-PnPListItem -List "Ressources" -Query "<View><Query><Where><Eq><FieldRef Name='Title'/><Value Type='Text'>$($r.Title)</Value></Eq></Where></Query></View>" -ErrorAction SilentlyContinue
        if (-not $exists) {
            Add-PnPListItem -List "Ressources" -Values $r | Out-Null
            Write-Host "  ✅ Ajouté: $($r.Title)" -ForegroundColor Green
        } else {
            Write-Host "  ⚠️  Existe déjà: $($r.Title)" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "  ❌ Erreur lors de l'ajout de $($r.Title): $_" -ForegroundColor Red
    }
}

# ================================================================
# 4. SESSION PARTICIPANTS
# ================================================================
Write-Host "`n👥 Peuplement de SessionParticipants..." -ForegroundColor Cyan

$participants = @(
    @{ Title="Participant-1"; SessionId=1; EmployeId=1; EmployeNom="Ali Cherif";    EmployeEmail="ali.cherif@skillflow.com";    EnrollmentDate=[DateTime]::Now; Status="Attended"; EvaluationScore=16; EvaluationComments="Excellent travail" },
    @{ Title="Participant-2"; SessionId=1; EmployeId=2; EmployeNom="Sara Mansour";  EmployeEmail="sara.mansour@skillflow.com";  EnrollmentDate=[DateTime]::Now; Status="Attended"; EvaluationScore=14; EvaluationComments="Très bon niveau" },
    @{ Title="Participant-3"; SessionId=1; EmployeId=3; EmployeNom="Mohamed Karim"; EmployeEmail="m.karim@skillflow.com";       EnrollmentDate=[DateTime]::Now; Status="Attended"; EvaluationScore=12; EvaluationComments="A besoin de pratique" },
    @{ Title="Participant-4"; SessionId=2; EmployeId=4; EmployeNom="Leila Bouchenak"; EmployeEmail="l.bouchenak@skillflow.com"; EnrollmentDate=[DateTime]::Now; Status="Enrolled"; EvaluationScore=0; EvaluationComments="" },
    @{ Title="Participant-5"; SessionId=2; EmployeId=5; EmployeNom="Youssef Bali";  EmployeEmail="y.bali@skillflow.com";        EnrollmentDate=[DateTime]::Now; Status="Enrolled"; EvaluationScore=0; EvaluationComments="" }
)

foreach ($p in $participants) {
    try {
        $exists = Get-PnPListItem -List "SessionParticipants" -Query "<View><Query><Where><And><Eq><FieldRef Name='SessionId'/><Value Type='Number'>$($p.SessionId)</Value></Eq><Eq><FieldRef Name='EmployeId'/><Value Type='Number'>$($p.EmployeId)</Value></Eq></And></Where></Query></View>" -ErrorAction SilentlyContinue
        if (-not $exists) {
            Add-PnPListItem -List "SessionParticipants" -Values $p | Out-Null
            Write-Host "  ✅ Ajouté: $($p.EmployeNom)" -ForegroundColor Green
        } else {
            Write-Host "  ⚠️  Existe déjà: $($p.EmployeNom)" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "  ❌ Erreur lors de l'ajout de $($p.EmployeNom): $_" -ForegroundColor Red
    }
}

# ================================================================
# 5. EVALUATIONS
# ================================================================
Write-Host "`n⭐ Peuplement de Evaluations..." -ForegroundColor Cyan

$evals = @(
    @{ Title="Eval-S1-E1"; SessionId=1; EmployeId=1; InscriptionId=1; ComprehensionScore=17; SkillAcquisitionScore=16; ParticipationScore=18; OverallScore=17; Feedback="Très bonne maîtrise des concepts React." },
    @{ Title="Eval-S1-E2"; SessionId=1; EmployeId=2; InscriptionId=2; ComprehensionScore=15; SkillAcquisitionScore=14; ParticipationScore=13; OverallScore=14; Feedback="Bon niveau général, quelques lacunes sur les hooks avancés." },
    @{ Title="Eval-S1-E3"; SessionId=1; EmployeId=3; InscriptionId=3; ComprehensionScore=11; SkillAcquisitionScore=13; ParticipationScore=12; OverallScore=12; Feedback="Besoin d'approfondir la pratique." }
)

foreach ($e in $evals) {
    try {
        $exists = Get-PnPListItem -List "Evaluations" -Query "<View><Query><Where><And><Eq><FieldRef Name='SessionId'/><Value Type='Number'>$($e.SessionId)</Value></Eq><Eq><FieldRef Name='EmployeId'/><Value Type='Number'>$($e.EmployeId)</Value></Eq></And></Where></Query></View>" -ErrorAction SilentlyContinue
        if (-not $exists) {
            Add-PnPListItem -List "Evaluations" -Values $e | Out-Null
            Write-Host "  ✅ Ajouté: $($e.Title)" -ForegroundColor Green
        } else {
            Write-Host "  ⚠️  Existe déjà: $($e.Title)" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "  ❌ Erreur lors de l'ajout de $($e.Title): $_" -ForegroundColor Red
    }
}

Write-Host "`n🎉 TERMINÉ! Toutes les listes ont été peuplées avec succès." -ForegroundColor Magenta
Write-Host "► Actualisez votre portal SharePoint pour voir les données." -ForegroundColor White
