#Requires -Version 5.1
<#
.SYNOPSIS
  Quick health check of desktop dependencies.
#>
$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot
$Backend = Join-Path $Root "backend"
$VenvPython = Join-Path $Backend "venv\Scripts\python.exe"
$ElectronPkg = Join-Path $Root "electron\package.json"

$ok = $true

function Assert-Ok($label, $cond, $hint) {
  if ($cond) {
    Write-Host "[OK] $label" -ForegroundColor Green
  } else {
    Write-Host "[FAIL] $label — $hint" -ForegroundColor Red
    $script:ok = $false
  }
}

Assert-Ok "Python venv" (Test-Path $VenvPython) "Rode scripts\first-run-setup.ps1"
Assert-Ok "FFmpeg no PATH" [bool](Get-Command ffmpeg -ErrorAction SilentlyContinue) "Instale FFmpeg e adicione ao PATH"
Assert-Ok "Pacote Electron" (Test-Path $ElectronPkg) "Pasta electron/ ausente"
Assert-Ok "Frontend package.json" (Test-Path (Join-Path $Root "frontend\package.json")) "Frontend ausente"

if ($ok) {
  Write-Host "`nDependencias basicas OK para MVP desktop." -ForegroundColor Cyan
  exit 0
} else {
  Write-Host "`nCorrija os itens FAIL antes de empacotar." -ForegroundColor Yellow
  exit 1
}
