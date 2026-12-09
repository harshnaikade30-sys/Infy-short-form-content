# One-command setup for the video-edit skill on Windows.
#
#   powershell -ExecutionPolicy Bypass -File .\setup-windows.ps1
#
# This script is deliberately tiny and pure ASCII. Windows PowerShell 5.1
# reads .ps1 files as the system ANSI codepage unless the file has a UTF-8
# BOM, so a stray smart quote or em dash silently becomes a string delimiter
# and the whole file fails to parse. All real logic lives in setup.py, which
# is testable on any platform.

param(
    [string]$Brand = "infylearn",
    [string]$Project = ".\reels",
    [switch]$SkipNpm
)

$ErrorActionPreference = "Stop"
$Repo = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host ""
Write-Host "=== Toolchain ===" -ForegroundColor Cyan

if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    Write-Host "winget not found. Install 'App Installer' from the Microsoft Store." -ForegroundColor Red
    exit 1
}

$ids = @("Gyan.FFmpeg", "OpenJS.NodeJS.LTS", "Python.Python.3.12", "yt-dlp.yt-dlp", "Git.Git")
$cmds = @("ffmpeg", "node", "python", "yt-dlp", "git")

for ($i = 0; $i -lt $ids.Count; $i++) {
    $cmd = $cmds[$i]
    $id = $ids[$i]
    if (Get-Command $cmd -ErrorAction SilentlyContinue) {
        Write-Host ("  already present: " + $cmd)
    }
    else {
        Write-Host ("  installing " + $id + " ...")
        winget install --id $id --accept-source-agreements --accept-package-agreements --silent
    }
}

# winget updates PATH in the registry, not in this already-running process.
# Without this, a freshly installed python is "not found" one line later.
$machine = [System.Environment]::GetEnvironmentVariable("Path", "Machine")
$user = [System.Environment]::GetEnvironmentVariable("Path", "User")
$env:Path = $machine + ";" + $user

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host ""
    Write-Host "Python still not on PATH. Close this window, open a new PowerShell," -ForegroundColor Yellow
    Write-Host "and run:  python setup.py" -ForegroundColor Yellow
    exit 1
}

$argList = @((Join-Path $Repo "setup.py"), "--brand", $Brand, "--project", $Project)
if ($SkipNpm) { $argList += "--skip-npm" }

& python @argList
exit $LASTEXITCODE
