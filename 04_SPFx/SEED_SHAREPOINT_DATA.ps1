# ============================================================================
# SKILLFLOW - Seeding Script (Données de Test)
# Requis : Module PnP.PowerShell
# ============================================================================

$siteUrl = "https://yml6b.sharepoint.com/sites/SkillFlow"

Write-Host "🚀 Connexion à SharePoint..." -ForegroundColor Cyan
Connect-PnPOnline -Url $siteUrl -Interactive

function Add-SampleData {
    # 1. CatalogueFormations
    Write-Host "📚 Remplissage du Catalogue de Formations..." -ForegroundColor Yellow
    $formations = @(
        @{ Title="React Avancé & SPFx"; Description="Maîtriser le développement SharePoint Framework avec React et PnP JS."; Categorie="IT"; Duree="3 jours"; Niveau="Avancé" },
        @{ Title="Intelligence Artificielle Générative"; Description="Initiation aux LLMs et à l'ingénierie de prompt pour l'entreprise."; Categorie="Innovation"; Duree="2 jours"; Niveau="Intermédiaire" },
        @{ Title="Gestion de Projet Agile"; Description="Principes Scrum et Kanban pour optimiser le travail d'équipe."; Categorie="Management"; Duree="4 jours"; Niveau="Tous niveaux" },
        @{ Title="Communication & Leadership"; Description="Développer son influence et sa communication interpersonnelle."; Categorie="Soft Skills"; Duree="2 jours"; Niveau="Manager" },
        @{ Title="Cybersécurité : Les Fondamentaux"; Description="Protéger ses données et comprendre les menaces modernes."; Categorie="Sécurité"; Duree="1 jour"; Niveau="Débutant" }
    )

    foreach ($f in $formations) {
        try {
            Add-PnPListItem -List "CatalogueFormations" -Values $f -ErrorAction Stop
        } catch {
            Write-Host "⚠️ Erreur ou déjà existant: $($f.Title)" -ForegroundColor Gray
        }
    }

    # 2. Employes
    Write-Host "👥 Remplissage des Employés..." -ForegroundColor Yellow
    $employes = @(
        @{ Title="Doua Galai"; Email="d.galai@yml6b.onmicrosoft.com"; Role="Admin"; Departement="IT"; ManagerNom="Directeur Général" },
        @{ Title="Jean Dupont"; Email="j.dupont@yml6b.onmicrosoft.com"; Role="Manager"; Departement="Marketing"; ManagerNom="Doua Galai" },
        @{ Title="Sophie Martin"; Email="s.martin@yml6b.onmicrosoft.com"; Role="Employé"; Departement="RH"; ManagerNom="Doua Galai" }
    )

    foreach ($e in $employes) {
        try {
            Add-PnPListItem -List "Employes" -Values $e -ErrorAction Stop
        } catch {
            Write-Host "⚠️ Erreur ou déjà existant: $($e.Title)" -ForegroundColor Gray
        }
    }

    # 3. Sessions
    Write-Host "📅 Création de Sessions..." -ForegroundColor Yellow
    try {
        $fItem = Get-PnPListItem -List "CatalogueFormations" -Query "<View><RowLimit>1</RowLimit></View>"
        if ($fItem) {
            $fId = $fItem.Id
            $sessions = @(
                @{ Title="Session React - Mai 2026"; FormationId=$fId; DateDebut=(Get-Date -Year 2026 -Month 5 -Day 10); DateFin=(Get-Date -Year 2026 -Month 5 -Day 12); Formateur="Expert React"; Statut="Planifiée"; PlacesMax=15 },
                @{ Title="Session IA - Juin 2026"; FormationId=$fId; DateDebut=(Get-Date -Year 2026 -Month 6 -Day 15); DateFin=(Get-Date -Year 2026 -Month 6 -Day 16); Formateur="AI Specialist"; Statut="Planifiée"; PlacesMax=10 }
            )

            foreach ($s in $sessions) {
                Add-PnPListItem -List "Sessions" -Values $s
            }
        }
    } catch {
        Write-Host "⚠️ Erreur lors du lien Session/Formation" -ForegroundColor Gray
    }

    # 4. Demandes de Formation
    Write-Host "✍️ Création de Demandes de test..." -ForegroundColor Yellow
    $demandes = @(
        @{ Title="Demande React - Doua"; FormationTitre="React Avancé & SPFx"; EmployeId=1; Statut="Approuvé_Manager"; Justification="Nécessaire pour le projet SkillFlow"; DateSouhaitee=(Get-Date).AddMonths(1) },
        @{ Title="Demande IA - Jean"; FormationTitre="Intelligence Artificielle Générative"; EmployeId=2; Statut="En_Attente_Manager"; Justification="Veille technologique"; DateSouhaitee=(Get-Date).AddMonths(2) }
    )

    foreach ($d in $demandes) {
        try {
            Add-PnPListItem -List "DemandesFormation" -Values $d
        } catch {
            Write-Host "⚠️ Erreur sur demande: $($d.Title)" -ForegroundColor Gray
        }
    }

    Write-Host "✅ Données insérées avec succès !" -ForegroundColor Green
}

Add-SampleData
