#Requires -Version 5.1
<#
.SYNOPSIS
  Falha se staging/ contiver artefatos proibidos (.rdp, .ex5, .env, videos de teste).
#>
param(
  [string]$StagingPath = "",
  [switch]$SkipWhisperCheck
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
if (-not $StagingPath) {
  $StagingPath = Join-Path $Root "staging"
}

Write-Host "=== verify-installer-contents ===" -ForegroundColor Cyan
Write-Host "Inspect: $StagingPath"

if (-not (Test-Path $StagingPath)) {
  throw "Staging nao existe: $StagingPath"
}

$forbiddenPatterns = @(
  "*.rdp",
  "*.ex5",
  "*.mp4",
  "*.mkv",
  "*.avi",
  "*.mov",
  "*.wmv",
  ".env",
  ".env.*"
)

$found = @()
foreach ($pat in $forbiddenPatterns) {
  $hits = Get-ChildItem -Path $StagingPath -Recurse -Force -File -Filter $pat -ErrorAction SilentlyContinue
  foreach ($h in $hits) {
    $found += $h.FullName
  }
}

$envHits = Get-ChildItem -Path $StagingPath -Recurse -Force -File -ErrorAction SilentlyContinue |
  Where-Object { $_.Name -eq ".env" -or ($_.Name -like ".env.*" -and $_.Name -ne ".env.example") }
foreach ($h in $envHits) {
  if ($found -notcontains $h.FullName) { $found += $h.FullName }
}

$badDirs = Get-ChildItem -Path $StagingPath -Recurse -Force -Directory -ErrorAction SilentlyContinue |
  Where-Object { $_.Name -in @("venv", ".venv", "node_modules", ".git") }
foreach ($d in $badDirs) {
  $found += $d.FullName
}

if ($found.Count -gt 0) {
  Write-Host "FAIL - artefatos proibidos no staging:" -ForegroundColor Red
  $found | ForEach-Object { Write-Host "  $_" -ForegroundColor Red }
  exit 1
}

$required = @(
  "python\python.exe",
  "ffmpeg\bin\ffmpeg.exe",
  "ffmpeg\bin\ffprobe.exe",
  "backend\src\main.py",
  "frontend\index.html"
)
$missing = @()
foreach ($rel in $required) {
  $p = Join-Path $StagingPath $rel
  if (-not (Test-Path $p)) { $missing += $rel }
}

if (-not $SkipWhisperCheck) {
  $whisperDir = Join-Path $StagingPath "whisper"
  if (-not (Test-Path $whisperDir)) {
    $missing += "whisper/"
  } else {
    $wfiles = Get-ChildItem -Path $whisperDir -Recurse -File -ErrorAction SilentlyContinue
    if (-not $wfiles -or $wfiles.Count -eq 0) {
      $missing += "whisper/* (vazio)"
    }
  }
}

if ($missing.Count -gt 0) {
  Write-Host "FAIL - recursos obrigatorios ausentes:" -ForegroundColor Red
  $missing | ForEach-Object { Write-Host "  $_" -ForegroundColor Red }
  exit 1
}

Write-Host "OK - staging sem exclusoes proibidas e com recursos minimos." -ForegroundColor Green
exit 0
