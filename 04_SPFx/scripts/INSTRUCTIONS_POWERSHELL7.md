# ========================================================
# SOLUTION 1: Utiliser PowerShell 7 (Recommandé!)
# ========================================================

# Ouvrez PowerShell 7 (Windows Terminal ou pwsh.exe)
# Copiez/collez ce code:

Write-Host "Installation de PnP.PowerShell pour PowerShell 7..." -ForegroundColor Cyan
Install-Module -Name PnP.PowerShell -Repository PSGallery -Force -AllowClobber

Write-Host "✅ Module installé! Vous pouvez maintenant exécuter les scripts." -ForegroundColor Green
Write-Host ""
Write-Host "Prochaine étape:" -ForegroundColor Yellow
Write-Host "  1. cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx\scripts"
Write-Host "  2. .\populate-competences-data.ps1"
Write-Host "  3. Authentifiez-vous avec votre compte SharePoint"
