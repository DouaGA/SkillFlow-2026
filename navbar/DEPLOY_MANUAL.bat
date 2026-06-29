@echo off
REM ========================================
REM SKILLFLOW NAVBAR - QUICK DEPLOYMENT
REM ========================================

setlocal enabledelayedexpansion

echo.
echo ========================================
echo SKILLFLOW NAVBAR DEPLOYMENT
echo ========================================
echo.
echo Package Status: READY
echo Location: sharepoint\solution\skillflow-navbar.sppkg
echo Component ID: 618e472d-872f-4a9c-a1d2-763459c01f82
echo.
echo Deployment Instructions:
echo.
echo 1. UPLOAD PACKAGE TO APP CATALOG
echo    - Go to: https://yml6b.sharepoint.com/sites/appcatalog
echo    - Click "Distribute apps for SharePoint"
echo    - Upload: sharepoint\solution\skillflow-navbar.sppkg
echo    - Check: "Trust Client-Side Solution"
echo.
echo 2. DEPLOY TO SKILLFLOW SITE
echo    - Go to: SharePoint Admin Center
echo    - Apps > My apps
echo    - Find "SkillFlow Navigation Extensions"
echo    - Click "..." > "Manage App"
echo    - Select "SkillFlow Site Only"
echo    - Click "Deploy"
echo.
echo 3. VERIFY INSTALLATION
echo    - Go to: https://yml6b.sharepoint.com/sites/skillflow
echo    - Press Ctrl+F5 to clear cache
echo    - Navbar should appear at the top
echo.
echo 4. EXPECTED RESULT
echo    - Navy blue header with BEEXPERT logo
echo    - 5 portal buttons: Employee, Manager, RH, Trainer, Admin
echo    - Sub-tabs below showing contextual menu items
echo.
echo For detailed PowerShell deployment, see DEPLOYMENT_INSTRUCTIONS.md
echo.
pause
