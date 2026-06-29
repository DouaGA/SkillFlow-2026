# ================================================================
# SeedSharePointData.ps1 — Peuplement complet des listes SkillFlow
# Portail Formateur + Manager + Employes
# ================================================================

$SiteUrl = "https://yml6b.sharepoint.com/sites/SkillFlow"

Write-Host "Connexion a SharePoint Online..." -ForegroundColor Cyan
Connect-PnPOnline -Url $SiteUrl -Interactive
Write-Host "Connexion reussie !" -ForegroundColor Green

# ================================================================
# 1. EMPLOYES — Membres de l'equipe
# ================================================================
Write-Host "`n[1/7] Verification des Employes..." -ForegroundColor Yellow
$empCount = (Get-PnPListItem -List "Employes").Count
Write-Host "   Employes existants: $empCount"

if ($empCount -lt 3) {
    Write-Host "   Ajout des membres d'equipe..."

    $alice = Add-PnPListItem -List "Employes" -Values @{
        "Title"          = "Alice Developer"
        "Email"          = "alice.dev@yml6b.onmicrosoft.com"
        "Departement"    = "IT"
        "JobTitle"       = "Developpeur Frontend"
        "ManagerId"      = 1
        "BudgetAnnuel"   = 3000
        "BudgetConsomme" = 1500
        "Actif"          = $true
    }
    $bob = Add-PnPListItem -List "Employes" -Values @{
        "Title"          = "Bob Analyst"
        "Email"          = "bob.qa@yml6b.onmicrosoft.com"
        "Departement"    = "IT"
        "JobTitle"       = "Analyste Qualite"
        "ManagerId"      = 1
        "BudgetAnnuel"   = 3500
        "BudgetConsomme" = 500
        "Actif"          = $true
    }
    Write-Host "   Employes Alice (ID:$($alice.Id)) et Bob (ID:$($bob.Id)) crees." -ForegroundColor Green
} else {
    Write-Host "   Deja suffisamment d'employes. Passage..." -ForegroundColor Gray
    $alice = (Get-PnPListItem -List "Employes" -Query "<View><Query><Where><Eq><FieldRef Name='Title'/><Value Type='Text'>Alice Developer</Value></Eq></Where></Query></View>")[0]
    $bob   = (Get-PnPListItem -List "Employes" -Query "<View><Query><Where><Eq><FieldRef Name='Title'/><Value Type='Text'>Bob Analyst</Value></Eq></Where></Query></View>")[0]
}

# ================================================================
# 2. EQUIPES — Budget de l'equipe manager
# ================================================================
Write-Host "`n[2/7] Verification des Equipes..." -ForegroundColor Yellow
$equipeItems = Get-PnPListItem -List "Equipes" -Query "<View><Query><Where><Eq><FieldRef Name='EquipeManagerId'/><Value Type='Number'>1</Value></Eq></Where></Query></View>"

if ($equipeItems.Count -gt 0) {
    Write-Host "   Mise a jour du budget de l'equipe existante..."
    Set-PnPListItem -List "Equipes" -Identity $equipeItems[0].Id -Values @{
        "BudgetEquipe"   = 10000
        "BudgetConsomme" = 5500
    }
} else {
    Write-Host "   Creation d'une nouvelle equipe..."
    Add-PnPListItem -List "Equipes" -Values @{
        "Title"           = "Equipe Innovation & Digitale"
        "EquipeDeptId"    = 1
        "EquipeManagerId" = 1
        "BudgetEquipe"    = 10000
        "BudgetConsomme"  = 5500
        "Actif"           = $true
    } | Out-Null
}
Write-Host "   Equipe OK." -ForegroundColor Green

# ================================================================
# 3. POSTES DE TRAVAIL
# ================================================================
Write-Host "`n[3/7] Verification des PostesTravail..." -ForegroundColor Yellow
$postesCount = (Get-PnPListItem -List "PostesTravail").Count
Write-Host "   Postes existants: $postesCount"

if ($postesCount -eq 0) {
    $postes = @(
        @{ Title="Architecte Cloud"; Description="Responsable de la conception de l'infrastructure cloud Azure."; DepartmentId=1; Niveau="Expert"; SkillsRequis="Azure, Architecture, DevOps"; Salaire="70k-90k"; statut="Valide"; Actif=$true },
        @{ Title="Developpeur FullStack Senior"; Description="Developpement complet des interfaces et backend."; DepartmentId=1; Niveau="Senior"; SkillsRequis="React, Node.js, TypeScript"; Salaire="50k-70k"; statut="Valide"; Actif=$true },
        @{ Title="Product Owner Junior"; Description="Gestion des backlogs et interface avec les equipes metiers."; DepartmentId=2; Niveau="Junior"; SkillsRequis="Agile, Scrum, Communication"; Salaire="40k-50k"; statut="Propose"; Actif=$false }
    )
    foreach ($p in $postes) {
        Add-PnPListItem -List "PostesTravail" -Values $p | Out-Null
    }
    Write-Host "   3 postes crees." -ForegroundColor Green
} else {
    Write-Host "   Postes deja presents. Passage..." -ForegroundColor Gray
}

# ================================================================
# 4. SESSIONS — Listes des sessions de formation (Portail Formateur)
# ================================================================
Write-Host "`n[4/7] Verification des Sessions..." -ForegroundColor Yellow
$sessCount = (Get-PnPListItem -List "Sessions").Count
Write-Host "   Sessions existantes: $sessCount"

if ($sessCount -lt 2) {
    Write-Host "   Ajout des sessions de formation..."

    $s1 = Add-PnPListItem -List "Sessions" -Values @{
        "Title"           = "S-REACT-2026-001"
        "FormationId"     = 1
        "FormationTitre"  = "React Expert 2024"
        "FormateurId"     = 1
        "TrainerId"       = 1
        "DateDebut"       = "2026-05-05T08:00:00Z"
        "DateFin"         = "2026-05-07T17:00:00Z"
        "HeureDebut"      = "09:00"
        "HeureFin"        = "17:00"
        "Salle"           = "Salle Innovation A"
        "PlacesMax"       = 15
        "PlacesOccupees"  = 8
        "Statut"          = "Confirmee"
        "Status"          = "Scheduled"
    }

    Add-PnPListItem -List "Sessions" -Values @{
        "Title"           = "S-MGMT-2026-002"
        "FormationId"     = 2
        "FormationTitre"  = "Management Agile"
        "FormateurId"     = 1
        "TrainerId"       = 1
        "DateDebut"       = "2026-06-10T08:00:00Z"
        "DateFin"         = "2026-06-12T17:00:00Z"
        "HeureDebut"      = "09:00"
        "HeureFin"        = "17:00"
        "Salle"           = "Salle Conference B"
        "PlacesMax"       = 12
        "PlacesOccupees"  = 5
        "Statut"          = "Programmee"
        "Status"          = "Scheduled"
    } | Out-Null

    Write-Host "   2 sessions creees. Session principale ID: $($s1.Id)" -ForegroundColor Green
    $sessionId = $s1.Id
} else {
    $sessions = Get-PnPListItem -List "Sessions"
    $sessionId = $sessions[0].Id
    Write-Host "   Sessions deja presentes. ID de reference: $sessionId" -ForegroundColor Gray
}

# ================================================================
# 5. SESSION PARTICIPANTS
# ================================================================
Write-Host "`n[5/7] Verification des SessionParticipants..." -ForegroundColor Yellow
$partCount = (Get-PnPListItem -List "SessionParticipants").Count
Write-Host "   Participants existants: $partCount"

if ($partCount -lt 2) {
    $aliceId = if ($alice) { $alice.Id } else { 3 }
    $bobId   = if ($bob)   { $bob.Id }   else { 4 }

    Add-PnPListItem -List "SessionParticipants" -Values @{
        "Title"            = "Participant - Jean Manager"
        "SessionId"        = $sessionId
        "EmployeId"        = 2
        "EmployeNom"       = "Jean Manager"
        "EmployeEmail"     = "j.manager@yml6b.onmicrosoft.com"
        "EnrollmentDate"   = [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ")
        "DateInscription"  = [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ")
        "Status"           = "Attended"
        "Present"          = $true
        "EvaluationScore"  = 17
    } | Out-Null

    Add-PnPListItem -List "SessionParticipants" -Values @{
        "Title"            = "Participant - Alice Developer"
        "SessionId"        = $sessionId
        "EmployeId"        = $aliceId
        "EmployeNom"       = "Alice Developer"
        "EmployeEmail"     = "alice.dev@yml6b.onmicrosoft.com"
        "EnrollmentDate"   = [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ")
        "DateInscription"  = [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ")
        "Status"           = "Enrolled"
        "Present"          = $false
        "EvaluationScore"  = 0
    } | Out-Null

    Write-Host "   2 participants ajoutes." -ForegroundColor Green
} else {
    Write-Host "   Participants deja presents." -ForegroundColor Gray
}

# ================================================================
# 6. EVALUATIONS
# ================================================================
Write-Host "`n[6/7] Verification des Evaluations..." -ForegroundColor Yellow
$evalCount = (Get-PnPListItem -List "Evaluations").Count
Write-Host "   Evaluations existantes: $evalCount"

if ($evalCount -lt 2) {
    Add-PnPListItem -List "Evaluations" -Values @{
        "Title"                  = "Eval-S1-Jean"
        "SessionId"              = $sessionId
        "EmployeId"              = 2
        "FormateurId"            = 1
        "ComprehensionScore"     = 16
        "SkillAcquisitionScore"  = 18
        "ParticipationScore"     = 17
        "OverallScore"           = 17
        "Feedback"               = "Tres bonne assimilation. Excellent engagement pendant les TP."
    } | Out-Null

    $aliceId = if ($alice) { $alice.Id } else { 3 }
    Add-PnPListItem -List "Evaluations" -Values @{
        "Title"                  = "Eval-S1-Alice"
        "SessionId"              = $sessionId
        "EmployeId"              = $aliceId
        "FormateurId"            = 1
        "ComprehensionScore"     = 14
        "SkillAcquisitionScore"  = 15
        "ParticipationScore"     = 16
        "OverallScore"           = 15
        "Feedback"               = "Bon niveau mais besoin de plus de pratique sur les hooks avances."
    } | Out-Null

    Write-Host "   2 evaluations creees." -ForegroundColor Green
} else {
    Write-Host "   Evaluations deja presentes." -ForegroundColor Gray
}

# ================================================================
# 7. RESSOURCES + CERTIFICATS
# ================================================================
Write-Host "`n[7/7] Ressources et Certificats..." -ForegroundColor Yellow

$resCount = (Get-PnPListItem -List "Ressources").Count
if ($resCount -lt 2) {
    Add-PnPListItem -List "Ressources" -Values @{
        "Title"       = "Module_React_Hooks.pdf"
        "FormationId" = 1
        "Category"    = "PDF"
        "FileUrl"     = "https://example.com/react-hooks.pdf"
        "Description" = "Support complet sur les Hooks React - Module 2"
        "Status"      = "Valide"
    } | Out-Null
    Add-PnPListItem -List "Ressources" -Values @{
        "Title"       = "Intro_React_v2.mp4"
        "FormationId" = 1
        "Category"    = "Video"
        "FileUrl"     = "https://example.com/intro-react.mp4"
        "Description" = "Video d'introduction - Duree 45 min"
        "Status"      = "Valide"
    } | Out-Null
    Write-Host "   2 ressources creees." -ForegroundColor Green
} else {
    Write-Host "   Ressources deja presentes." -ForegroundColor Gray
}

$certCount = (Get-PnPListItem -List "Certificats").Count
if ($certCount -lt 1) {
    Add-PnPListItem -List "Certificats" -Values @{
        "Title"             = "CERT-REACT-2026-001"
        "EmployeId"         = 2
        "FormationId"       = 1
        "FormationTitle"    = "React Expert 2024"
        "EmployeNom"        = "Jean Manager"
        "EmployeEmail"      = "j.manager@yml6b.onmicrosoft.com"
        "IssueDate"         = "2026-05-08T00:00:00Z"
        "ExpiryDate"        = "2027-05-08T00:00:00Z"
        "DateObtention"     = "2026-05-08T00:00:00Z"
        "CertificateNumber" = "CERT-2026-REACT-001"
        "NumeroCertificat"  = "CERT-2026-REACT-001"
        "Statut"            = "Approuve"
        "Verifie"           = $true
        "ConfianceIA"       = 98
    } | Out-Null
    Write-Host "   1 certificat cree." -ForegroundColor Green
} else {
    Write-Host "   Certificats deja presents." -ForegroundColor Gray
}

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host " TERMINÉ ! Toutes les listes SharePoint sont peuplees." -ForegroundColor Green
Write-Host " Rafraichissez vos portails dans le navigateur." -ForegroundColor Green
Write-Host "============================================================`n" -ForegroundColor Cyan
