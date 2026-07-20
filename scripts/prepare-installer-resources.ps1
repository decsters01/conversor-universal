#Requires -Version 5.1
<#
.SYNOPSIS
  Orquestra staging do instalador self-contained (Python, FFmpeg, Whisper, backend, frontend).
.DESCRIPTION
  Gera staging/{python,ffmpeg,whisper,backend,frontend} com exclusoes de seguranca.
  Depois: cd electron && npm run dist
#>
param(
  [switch]$Force,
  [switch]$SkipFrontendBuild,
  [switch]$SkipWhisper
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Staging = Join-Path $Root "staging"
$Scripts = $PSScriptRoot

Write-Host "=== prepare-installer-resources ===" -ForegroundColor Cyan
Write-Host "Repo: $Root"
Write-Host "Staging: $Staging"

New-Item -ItemType Directory -Force -Path $Staging | Out-Null

$forceArgs = @{}
if ($Force) { $forceArgs["Force"] = $true }

# --- T001 / T002 ---
& (Join-Path $Scripts "bundle-python.ps1") @forceArgs
if ($LASTEXITCODE -ne 0) { throw "bundle-python.ps1 falhou" }

& (Join-Path $Scripts "bundle-ffmpeg.ps1") @forceArgs
if ($LASTEXITCODE -ne 0) { throw "bundle-ffmpeg.ps1 falhou" }

# --- Frontend production build ---
$FrontendDir = Join-Path $Root "frontend"
$FrontendBuild = Join-Path $FrontendDir "build"
$StagingFrontend = Join-Path $Staging "frontend"

if (-not $SkipFrontendBuild) {
  Write-Host "=== frontend npm install && npm run build ===" -ForegroundColor Cyan
  Push-Location $FrontendDir
  try {
    if (Test-Path (Join-Path $FrontendDir "package-lock.json")) {
      npm ci
      if ($LASTEXITCODE -ne 0) {
        Write-Host "npm ci falhou (lock dessincronizado?) - tentando npm install..." -ForegroundColor Yellow
        npm install
        if ($LASTEXITCODE -ne 0) { throw "npm install falhou no frontend" }
      }
    } else {
      npm install
      if ($LASTEXITCODE -ne 0) { throw "npm install falhou no frontend" }
    }
    npm run build
    if ($LASTEXITCODE -ne 0) { throw "npm run build falhou no frontend" }
  } finally {
    Pop-Location
  }
}

if (-not (Test-Path (Join-Path $FrontendBuild "index.html"))) {
  throw "frontend/build/index.html ausente. Rode o build do frontend ou remova -SkipFrontendBuild."
}

if (Test-Path $StagingFrontend) {
  Remove-Item -Recurse -Force $StagingFrontend
}
New-Item -ItemType Directory -Force -Path $StagingFrontend | Out-Null
Copy-Item -Path (Join-Path $FrontendBuild "*") -Destination $StagingFrontend -Recurse -Force
Write-Host "Frontend copiado -> staging/frontend" -ForegroundColor Green

# --- Backend filtrado ---
$BackendSrc = Join-Path $Root "backend"
$StagingBackend = Join-Path $Staging "backend"
Write-Host "=== copiar backend (filtrado) ===" -ForegroundColor Cyan

if (Test-Path $StagingBackend) {
  Remove-Item -Recurse -Force $StagingBackend
}
New-Item -ItemType Directory -Force -Path $StagingBackend | Out-Null

$excludeDirNames = @(
  "venv", ".venv", "env", "__pycache__", ".pytest_cache", ".mypy_cache",
  "node_modules", "temp", "output", "logs", "test-input", "test-output",
  ".git"
)
$excludeFilePatterns = @(
  "*.rdp", "*.ex5", "*.mp4", "*.mkv", "*.avi", "*.mov", "*.wmv",
  "*.env", ".env", ".env.*", "*.pyc", "*.pyo", "*.log", "*.bak"
)

function Test-ExcludedFile {
  param([System.IO.FileInfo]$File)
  $name = $File.Name
  foreach ($pat in $excludeFilePatterns) {
    if ($name -like $pat) { return $true }
  }
  if ($name -eq ".env" -or $name -like ".env.*") { return $true }
  return $false
}

function Copy-BackendFiltered {
  param([string]$Source, [string]$Dest)
  Get-ChildItem -LiteralPath $Source -Force | ForEach-Object {
    if ($_.PSIsContainer) {
      if ($excludeDirNames -contains $_.Name) {
        Write-Host "  skip dir: $($_.FullName.Substring($Root.Length))" -ForegroundColor DarkGray
        return
      }
      $targetDir = Join-Path $Dest $_.Name
      New-Item -ItemType Directory -Force -Path $targetDir | Out-Null
      Copy-BackendFiltered -Source $_.FullName -Dest $targetDir
    } else {
      if (Test-ExcludedFile -File $_) {
        Write-Host "  skip file: $($_.FullName.Substring($Root.Length))" -ForegroundColor DarkGray
        return
      }
      Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $Dest $_.Name) -Force
    }
  }
}

Copy-BackendFiltered -Source $BackendSrc -Dest $StagingBackend

if (-not (Test-Path (Join-Path $StagingBackend "requirements.txt"))) {
  Copy-Item (Join-Path $BackendSrc "requirements.txt") (Join-Path $StagingBackend "requirements.txt") -Force
}

Get-ChildItem -Path $StagingBackend -Recurse -Force -File -ErrorAction SilentlyContinue |
  Where-Object { $_.Name -eq ".env" -or $_.Name -like ".env.*" } |
  ForEach-Object {
    Write-Host "  removendo secret: $($_.FullName)" -ForegroundColor Yellow
    Remove-Item -LiteralPath $_.FullName -Force
  }

Write-Host "Backend copiado -> staging/backend" -ForegroundColor Green

# --- Whisper (apos Python) ---
if (-not $SkipWhisper) {
  & (Join-Path $Scripts "bundle-whisper-tiny.ps1") @forceArgs
  if ($LASTEXITCODE -ne 0) { throw "bundle-whisper-tiny.ps1 falhou" }
} else {
  Write-Host "Whisper pulado (-SkipWhisper)" -ForegroundColor Yellow
}

# --- Verificacao rapida de exclusoes ---
$verifyArgs = @{}
if ($SkipWhisper) { $verifyArgs["SkipWhisperCheck"] = $true }
& (Join-Path $Scripts "verify-installer-contents.ps1") @verifyArgs
if ($LASTEXITCODE -ne 0) { throw "verify-installer-contents.ps1 falhou" }

Write-Host ""
Write-Host "Staging pronto. Proximo passo:" -ForegroundColor Cyan
Write-Host "  cd electron"
Write-Host "  npm ci"
Write-Host "  npm run dist"
Write-Host ""
