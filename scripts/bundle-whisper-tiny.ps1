#Requires -Version 5.1
<#
.SYNOPSIS
  Pre-baixa o modelo Whisper tiny no Python de staging para uso offline.
.DESCRIPTION
  Requer staging/python ja preparado (bundle-python.ps1).
  Destino: staging/whisper (download_root do faster-whisper).
#>
param(
  [switch]$Force
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$StagingPython = Join-Path $Root "staging\python\python.exe"
$StagingWhisper = Join-Path $Root "staging\whisper"

Write-Host "=== bundle-whisper-tiny ===" -ForegroundColor Cyan
Write-Host "Destino: $StagingWhisper"

if (-not (Test-Path $StagingPython)) {
  throw "Python de staging nao encontrado. Rode scripts\bundle-python.ps1 primeiro."
}

$already = $false
if ((Test-Path $StagingWhisper) -and -not $Force) {
  $modelFiles = Get-ChildItem -Path $StagingWhisper -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -match 'model\.bin|config\.json' }
  if ($modelFiles -and $modelFiles.Count -gt 0) {
    $already = $true
  }
}

if ($already) {
  Write-Host "Whisper tiny ja presente em $StagingWhisper" -ForegroundColor Green
  exit 0
}

if ($Force -and (Test-Path $StagingWhisper)) {
  Remove-Item -Recurse -Force $StagingWhisper
}
New-Item -ItemType Directory -Force -Path $StagingWhisper | Out-Null

# Escrever script Python temporario (evita problemas de quoting no -c)
$WarmupPy = Join-Path $Root "staging\cache\warmup_whisper.py"
New-Item -ItemType Directory -Force -Path (Split-Path $WarmupPy) | Out-Null
@(
  "from faster_whisper import WhisperModel"
  "import sys"
  "root = sys.argv[1]"
  "print('Baixando Whisper tiny para:', root)"
  "WhisperModel('tiny', device='cpu', compute_type='int8', download_root=root)"
  "print('Whisper tiny OK')"
) | Set-Content -LiteralPath $WarmupPy -Encoding ASCII

Write-Host "Warm-up WhisperModel('tiny') - pode baixar ~75 MB..."
& $StagingPython $WarmupPy $StagingWhisper
if ($LASTEXITCODE -ne 0) {
  throw "Falha ao pre-baixar Whisper tiny. Verifique a rede e rode: scripts\bundle-whisper-tiny.ps1"
}

Write-Host "bundle-whisper-tiny OK" -ForegroundColor Green
