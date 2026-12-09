<#
  One-command setup for the video-edit skill on Windows.

      powershell -ExecutionPolicy Bypass -File .\setup-windows.ps1

  Installs the toolchain, creates the Remotion project, copies the templates
  and brand file, and writes a local .env. Everything is native Windows —
  no WSL, no compiler.

  Flags:
    -Brand <id>       brand file to use (default: infylearn)
    -ProjectRoot <p>  where to create the Remotion project (default: .\reels)
    -SkipInstall      skip winget installs, just do the project setup
#>
param(
  [string]$Brand = "infylearn",
  [string]$ProjectRoot = ".\reels",
  [switch]$SkipInstall
)

$ErrorActionPreference = "Stop"
$Repo = Split-Path -Parent $MyInvocation.MyCommand.Path

function Step($msg) { Write-Host "`n=== $msg ===" -ForegroundColor Cyan }
function Have($cmd) { $null -ne (Get-Command $cmd -ErrorAction SilentlyContinue) }

# ---------------------------------------------------------------- toolchain
if (-not $SkipInstall) {
  Step "Toolchain"
  if (-not (Have winget)) {
    Write-Host "winget not found. Install 'App Installer' from the Microsoft Store, then re-run." -ForegroundColor Red
    exit 1
  }
  $pkgs = @(
    @{ cmd = "ffmpeg";  id = "Gyan.FFmpeg" },
    @{ cmd = "node";    id = "OpenJS.NodeJS.LTS" },
    @{ cmd = "python";  id = "Python.Python.3.12" },
    @{ cmd = "yt-dlp";  id = "yt-dlp.yt-dlp" },
    @{ cmd = "git";     id = "Git.Git" }
  )
  foreach ($p in $pkgs) {
    if (Have $p.cmd) { Write-Host "  already present: $($p.cmd)" }
    else {
      Write-Host "  installing $($p.id) ..."
      winget install --id $p.id --accept-source-agreements --accept-package-agreements --silent
    }
  }
  Write-Host "`n  PATH changes need a new shell. If a command is 'not found' below," -ForegroundColor Yellow
  Write-Host "  close this window, open a fresh PowerShell, and re-run with -SkipInstall." -ForegroundColor Yellow
}

# ------------------------------------------------------------ whisper binary
Step "Faster-Whisper (standalone, no Python or compiler)"
$WhisperDir = Join-Path $env:LOCALAPPDATA "video-edit\whisper"
$WhisperExe = Join-Path $WhisperDir "faster-whisper-xxl.exe"
if (Test-Path $WhisperExe) {
  Write-Host "  already present: $WhisperExe"
} else {
  New-Item -ItemType Directory -Force -Path $WhisperDir | Out-Null
  Write-Host "  Download the latest Windows build from:"
  Write-Host "    https://github.com/Purfview/whisper-standalone-win/releases" -ForegroundColor Cyan
  Write-Host "  Extract faster-whisper-xxl.exe to:"
  Write-Host "    $WhisperDir" -ForegroundColor Cyan
  Write-Host "  (Not scripted on purpose — asset names change between releases, and"
  Write-Host "   silently grabbing the wrong one is worse than one manual step.)"
}

# ----------------------------------------------------------- remotion project
Step "Remotion project"
$ProjectRoot = [System.IO.Path]::GetFullPath($ProjectRoot)
if (Test-Path (Join-Path $ProjectRoot "package.json")) {
  Write-Host "  already exists: $ProjectRoot"
} else {
  New-Item -ItemType Directory -Force -Path $ProjectRoot | Out-Null
  Push-Location $ProjectRoot
  npm init -y | Out-Null
  npm install --save-exact remotion @remotion/cli @remotion/media @remotion/google-fonts @remotion/captions react react-dom
  npm install --save-dev typescript @types/react @types/react-dom
  Pop-Location
}

$Src = Join-Path $ProjectRoot "src"
New-Item -ItemType Directory -Force -Path $Src | Out-Null
Copy-Item (Join-Path $Repo "skills\video-edit\templates\remotion\*") $Src -Recurse -Force
Copy-Item (Join-Path $Repo "style\brands\$Brand.json") (Join-Path $Src "brand.json") -Force
Write-Host "  templates + $Brand tokens -> $Src"

if (-not (Test-Path (Join-Path $Src "index.ts"))) {
  @'
import { registerRoot } from "remotion";
import { RemotionRoot } from "./Root";
registerRoot(RemotionRoot);
'@ | Set-Content (Join-Path $Src "index.ts") -Encoding UTF8
}
if (-not (Test-Path (Join-Path $ProjectRoot "remotion.config.ts"))) {
  @'
import { Config } from "@remotion/cli/config";
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
'@ | Set-Content (Join-Path $ProjectRoot "remotion.config.ts") -Encoding UTF8
}

# ------------------------------------------------------------------- the skill
Step "Skill"
$SkillDir = Join-Path $env:USERPROFILE ".claude\skills"
New-Item -ItemType Directory -Force -Path $SkillDir | Out-Null
$Target = Join-Path $SkillDir "video-edit"
Remove-Item -Recurse -Force $Target -ErrorAction SilentlyContinue
Copy-Item -Recurse (Join-Path $Repo "skills\video-edit") $Target
Write-Host "  installed -> $Target"

# ----------------------------------------------------------------------- .env
Step "Credentials"
$EnvFile = Join-Path $ProjectRoot ".env"
if (Test-Path $EnvFile) {
  Write-Host "  .env already exists — leaving it alone"
} else {
  Write-Host "  Paste your Freepik API key (input hidden; stored only in $EnvFile,"
  Write-Host "  which is gitignored and never committed):"
  $key = Read-Host -AsSecureString
  $plain = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto(
    [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($key))
  @(
    "FREEPIK_API_KEY=$plain",
    "WHISPER_BIN=$WhisperExe"
  ) | Set-Content $EnvFile -Encoding UTF8
  Write-Host "  written: $EnvFile"
}

# ---------------------------------------------------------------------- check
Step "Verifying"
python (Join-Path $Repo "skills\video-edit\scripts\setup_check.py")

Write-Host "`nNext: put footage in a project's 01_input\, connect that folder to Claude," -ForegroundColor Green
Write-Host "and ask it to edit using the video-edit skill." -ForegroundColor Green
