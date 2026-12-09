# Install the video-edit skill on Windows. -Check verifies only, -Uninstall removes.
param([switch]$Check, [switch]$Uninstall, [switch]$Project)

$Repo = Split-Path -Parent $MyInvocation.MyCommand.Path
$Dest = if ($Project) { Join-Path (Get-Location) ".claude\skills" }
        else { Join-Path $env:USERPROFILE ".claude\skills" }
$Check8 = Join-Path $Repo "skills\video-edit\scripts\setup_check.py"

if ($Check)     { python $Check8; exit $LASTEXITCODE }
if ($Uninstall) { Remove-Item -Recurse -Force (Join-Path $Dest "video-edit") -EA SilentlyContinue
                  Write-Host "removed"; exit 0 }

New-Item -ItemType Directory -Force -Path $Dest | Out-Null
$Target = Join-Path $Dest "video-edit"
Remove-Item -Recurse -Force $Target -ErrorAction SilentlyContinue
Copy-Item -Recurse (Join-Path $Repo "skills\video-edit") $Target
Write-Host "installed to $Target`n"
python $Check8
