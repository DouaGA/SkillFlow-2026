# test_api.ps1 - Script de test automatique
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "SkillFlow API - Tests Automatiques" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Configuration
$API_URL = "http://localhost:8000"

# Test 1: Health
Write-Host "1. Test Health..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$API_URL/health" -ErrorAction Stop
    Write-Host "   ✅ Health OK: $($response.status)" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Health FAILED: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 2: Formations
Write-Host "`n2. Test GET Formations..." -ForegroundColor Yellow
try {
    $formations = Invoke-RestMethod -Uri "$API_URL/formations" -ErrorAction Stop
    Write-Host "   ✅ $($formations.Count) formations trouvées" -ForegroundColor Green
    foreach ($f in $formations | Select-Object -First 3) {
        Write-Host "      - $($f.title) ($($f.level))" -ForegroundColor Gray
    }
} catch {
    Write-Host "   ❌ Formations FAILED: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 3: Employés
Write-Host "`n3. Test GET Employés..." -ForegroundColor Yellow
try {
    $employes = Invoke-RestMethod -Uri "$API_URL/employes" -ErrorAction Stop
    Write-Host "   ✅ $($employes.Count) employés trouvés" -ForegroundColor Green
    foreach ($e in $employes | Select-Object -First 3) {
        Write-Host "      - $($e.name) ($($e.email))" -ForegroundColor Gray
    }
} catch {
    Write-Host "   ❌ Employés FAILED: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 4: Demandes
Write-Host "`n4. Test GET Demandes..." -ForegroundColor Yellow
try {
    $demandes = Invoke-RestMethod -Uri "$API_URL/demandes" -ErrorAction Stop
    Write-Host "   ✅ $($demandes.Count) demandes trouvées" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Demandes FAILED: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 5: Créer une formation de test
Write-Host "`n5. Test POST Formation..." -ForegroundColor Yellow
$newFormation = @{
    title = "Formation Test API"
    description = "Formation créée par script de test"
    duration = 20
    level = "beginner"
    provider = "SkillFlow"
    cost = 500
    skills = @("Test", "API")
} | ConvertTo-Json

try {
    $created = Invoke-RestMethod -Uri "$API_URL/formations" -Method Post -Body $newFormation -ContentType "application/json" -ErrorAction Stop
    Write-Host "   ✅ Formation créée: $($created.id) - $($created.title)" -ForegroundColor Green
    
    # Test 6: Supprimer la formation créée
    Write-Host "`n6. Test DELETE Formation..." -ForegroundColor Yellow
    Invoke-RestMethod -Uri "$API_URL/formations/$($created.id)" -Method Delete -ErrorAction Stop
    Write-Host "   ✅ Formation supprimée" -ForegroundColor Green
} catch {
    Write-Host "   ❌ POST/DELETE FAILED: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Tests terminés!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan