# ===================================================================
# populate-formateur-data.ps1
# Verifie les colonnes et peuple les listes SharePoint pour le Formateur Portal
# ===================================================================

$SiteUrl = "https://yml6b.sharepoint.com/sites/SkillFlow"

Write-Host "Connexion a SharePoint..." -ForegroundColor Cyan
Connect-PnPOnline -Url $SiteUrl -UseWebLogin
Write-Host "Connecte a $SiteUrl" -ForegroundColor Green

# -----------------------------------------------------------------
# ETAPE 1 - Peupler la liste Ressources
# -----------------------------------------------------------------
Write-Host ""
Write-Host "Ajout des ressources dans 'Ressources'..." -ForegroundColor Cyan

$existingFieldsRessources = Get-PnPField -List "Ressources" | Select-Object -ExpandProperty InternalName

$ressources = @(
    [PSCustomObject]@{ Title = "Support_cours_M1.pdf"; Type = "PDF"; Description = "Support PDF complet du module 1"; Status = "Validé"; Categorie = "Document" },
    [PSCustomObject]@{ Title = "Intro_Cybersecurity.mp4"; Type = "Vidéo"; Description = "Vidéo d'introduction à la cybersécurité"; Status = "Validé"; Categorie = "Media" },
    [PSCustomObject]@{ Title = "Quiz_Module1.json"; Type = "Quiz"; Description = "Quiz 20 questions pour le module 1"; Status = "En révision"; Categorie = "Evaluation" },
    [PSCustomObject]@{ Title = "Guide_Pratique.pdf"; Type = "PDF"; Description = "Ateliers pratiques et exercices"; Status = "Validé"; Categorie = "Document" }
)

foreach ($r in $ressources) {
    try {
        $itemData = @{ Title = $r.Title }
        if ($existingFieldsRessources -contains "Type") { $itemData["Type"] = $r.Type }
        if ($existingFieldsRessources -contains "Categorie") { $itemData["Categorie"] = $r.Categorie }
        if ($existingFieldsRessources -contains "Description") { $itemData["Description"] = $r.Description }
        if ($existingFieldsRessources -contains "Status") { $itemData["Status"] = $r.Status }
        
        Add-PnPListItem -List "Ressources" -Values $itemData | Out-Null
        Write-Host "  OK: $($r.Title)" -ForegroundColor Green
    } catch {
        Write-Host "  ERREUR pour $($r.Title) (La liste Ressources n'existe peut-être pas): $_" -ForegroundColor Red
    }
}

# -----------------------------------------------------------------
# ETAPE 2 - Peupler la liste SessionParticipants
# -----------------------------------------------------------------
Write-Host ""
Write-Host "Ajout des inscriptions dans 'SessionParticipants'..." -ForegroundColor Cyan

$existingFieldsParts = Get-PnPField -List "SessionParticipants" | Select-Object -ExpandProperty InternalName

$participants = @(
    [PSCustomObject]@{ SessionId = 1; EmployeId = 1; EmployeNom = "Elenor Rodrigez"; EmployeEmail = "elenor@test.com"; Status = "Present"; Score = 18; HoursAttended = 14 },
    [PSCustomObject]@{ SessionId = 1; EmployeId = 2; EmployeNom = "Malek Ben Youssef"; EmployeEmail = "malek@test.com"; Status = "Present"; Score = 12; HoursAttended = 14 },
    [PSCustomObject]@{ SessionId = 1; EmployeId = 3; EmployeNom = "Adem Chenni"; EmployeEmail = "adem@test.com"; Status = "Present"; Score = 16; HoursAttended = 14 },
    [PSCustomObject]@{ SessionId = 2; EmployeId = 4; EmployeNom = "Leila Bouaziz"; EmployeEmail = "leila@test.com"; Status = "Absent"; Score = 0; HoursAttended = 0 }
)

foreach ($p in $participants) {
    try {
        $itemData = @{ Title = "Inscription de $($p.EmployeNom)" }
        if ($existingFieldsParts -contains "SessionId") { $itemData["SessionId"] = $p.SessionId }
        if ($existingFieldsParts -contains "EmployeId") { $itemData["EmployeId"] = $p.EmployeId }
        if ($existingFieldsParts -contains "EmployeNom") { $itemData["EmployeNom"] = $p.EmployeNom }
        if ($existingFieldsParts -contains "EmployeEmail") { $itemData["EmployeEmail"] = $p.EmployeEmail }
        if ($existingFieldsParts -contains "Status") { $itemData["Status"] = $p.Status }
        if ($existingFieldsParts -contains "Score") { $itemData["Score"] = $p.Score }
        if ($existingFieldsParts -contains "HoursAttended") { $itemData["HoursAttended"] = $p.HoursAttended }
        
        Add-PnPListItem -List "SessionParticipants" -Values $itemData | Out-Null
        Write-Host "  OK: Participant $($p.EmployeNom) pour Session $($p.SessionId)" -ForegroundColor Green
    } catch {
        Write-Host "  ERREUR pour $($p.EmployeNom) (La liste SessionParticipants n'existe peut-être pas): $_" -ForegroundColor Red
    }
}

# -----------------------------------------------------------------
# ETAPE 3 - Peupler la liste Evaluations
# -----------------------------------------------------------------
Write-Host ""
Write-Host "Ajout des évaluations dans 'Evaluations'..." -ForegroundColor Cyan

$existingFieldsEvals = Get-PnPField -List "Evaluations" | Select-Object -ExpandProperty InternalName

$evaluations = @(
    [PSCustomObject]@{ SessionId = 1; EmployeId = 1; ComprehensionScore = 17; SkillAcquisitionScore = 19; ParticipationScore = 18; OverallScore = 18; Feedback = "Excellent" },
    [PSCustomObject]@{ SessionId = 1; EmployeId = 2; ComprehensionScore = 11; SkillAcquisitionScore = 13; ParticipationScore = 12; OverallScore = 12; Feedback = "Doit s'améliorer" },
    [PSCustomObject]@{ SessionId = 1; EmployeId = 3; ComprehensionScore = 15; SkillAcquisitionScore = 17; ParticipationScore = 16; OverallScore = 16; Feedback = "Très bien" }
)

foreach ($e in $evaluations) {
    try {
        $itemData = @{ Title = "Evaluation Employe $($e.EmployeId)" }
        if ($existingFieldsEvals -contains "SessionId") { $itemData["SessionId"] = $e.SessionId }
        if ($existingFieldsEvals -contains "EmployeId") { $itemData["EmployeId"] = $e.EmployeId }
        if ($existingFieldsEvals -contains "ComprehensionScore") { $itemData["ComprehensionScore"] = $e.ComprehensionScore }
        if ($existingFieldsEvals -contains "SkillAcquisitionScore") { $itemData["SkillAcquisitionScore"] = $e.SkillAcquisitionScore }
        if ($existingFieldsEvals -contains "ParticipationScore") { $itemData["ParticipationScore"] = $e.ParticipationScore }
        if ($existingFieldsEvals -contains "OverallScore") { $itemData["OverallScore"] = $e.OverallScore }
        if ($existingFieldsEvals -contains "Feedback") { $itemData["Feedback"] = $e.Feedback }
        
        Add-PnPListItem -List "Evaluations" -Values $itemData | Out-Null
        Write-Host "  OK: Evaluation pour Employe $($e.EmployeId) (Score: $($e.OverallScore))" -ForegroundColor Green
    } catch {
        Write-Host "  ERREUR pour Employe $($e.EmployeId) (La liste Evaluations n'existe peut-être pas): $_" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "========================================"
Write-Host " PEUPLEMENT TERMINE"
Write-Host " Si des erreurs sont apparues, il faut créer les listes manquantes dans SharePoint."
Write-Host " Liste des listes nécessaires au Formateur: Ressources, SessionParticipants, Evaluations, Certificats"
Write-Host "========================================"

Disconnect-PnPOnline
Write-Host "Deconnecte." -ForegroundColor Gray
