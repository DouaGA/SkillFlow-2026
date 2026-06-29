$dirs = @('models\checkpoint-5', 'hf_deploy', 'core', 'data')
foreach ($d in $dirs) {
    if (Test-Path $d) {
        $files = Get-ChildItem -Path $d -Recurse -File
        $totalMB = [math]::Round(($files | Measure-Object -Property Length -Sum).Sum / 1MB, 2)
        Write-Output "$d : $totalMB MB ($($files.Count) files)"
    } else {
        Write-Output "$d : NOT FOUND"
    }
}

# Also check hf_deploy .git size if it exists
if (Test-Path 'hf_deploy\.git') {
    $gitFiles = Get-ChildItem -Path 'hf_deploy\.git' -Recurse -File
    $gitMB = [math]::Round(($gitFiles | Measure-Object -Property Length -Sum).Sum / 1MB, 2)
    Write-Output "hf_deploy\.git : $gitMB MB ($($gitFiles.Count) files)"
}
