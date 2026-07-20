#Requires -Version 5.1
<#
.SYNOPSIS
  First-run setup for Conversor Universal — DESENVOLVIMENTO LOCAL apenas.
.DESCRIPTION
  Checks Python venv, FFmpeg on PATH, and prepares Whisper tiny model download hint.

  NÃO é necessário para o usuário final. Produção = instalador NSIS self-contained
  (scripts\prepare-installer-resources.ps1 + electron npm run dist).
#>
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Backend = Join-Path $Root "backend"
$VenvPython = Join-Path $Backend "venv\Scripts\python.exe"

Write-Host "=== Conversor Universal — First-run setup ===" -ForegroundColor Cyan
Write-Host "Repo: $Root"
Write-Host ""

# 1) Backend venv
if (-not (Test-Path $VenvPython)) {
  Write-Host "[1/3] Criando venv e instalando requirements..." -ForegroundColor Yellow
  Push-Location $Backend
  try {
    python -m venv venv
    & .\venv\Scripts\python.exe -m pip install --upgrade pip
    & .\venv\Scripts\python.exe -m pip install -r requirements.txt
  } finally {
    Pop-Location
  }
} else {
  Write-Host "[1/3] venv OK: $VenvPython" -ForegroundColor Green
}

# 2) FFmpeg
$ffmpeg = Get-Command ffmpeg -ErrorAction SilentlyContinue
if (-not $ffmpeg) {
  $common = @(
    "C:\ffmpeg\ffmpeg-8.1.2-essentials_build\bin\ffmpeg.exe",
    "C:\ffmpeg\bin\ffmpeg.exe"
  )
  $found = $common | Where-Object { Test-Path $_ } | Select-Object -First 1
  if ($found) {
    Write-Host "[2/3] FFmpeg encontrado em $found" -ForegroundColor Green
    Write-Host "      Adicione esse diretorio ao PATH do usuario para o Electron herdar." -ForegroundColor Yellow
  } else {
    Write-Host "[2/3] FFmpeg NAO encontrado no PATH." -ForegroundColor Red
    Write-Host "      Baixe o build essentials: https://www.gyan.dev/ffmpeg/builds/" -ForegroundColor Yellow
    Write-Host "      Extraia e adicione a pasta bin ao PATH, depois reabra o terminal." -ForegroundColor Yellow
  }
} else {
  Write-Host "[2/3] FFmpeg OK: $($ffmpeg.Source)" -ForegroundColor Green
}

# 3) Whisper tiny (lazy download on first conversion; optional warm-up)
Write-Host "[3/3] Modelo Whisper 'tiny' (~75 MB) baixa na primeira conversao de audio/video." -ForegroundColor Yellow
Write-Host "      Para pre-baixar agora (requer internet):" -ForegroundColor Yellow
Write-Host "      & `"$VenvPython`" -c `"from faster_whisper import WhisperModel; WhisperModel('tiny', device='cpu', compute_type='int8')`"" -ForegroundColor DarkGray

$warmup = Read-Host "Pre-baixar Whisper tiny agora? (s/N)"
if ($warmup -match '^[sS]') {
  & $VenvPython -c "from faster_whisper import WhisperModel; WhisperModel('tiny', device='cpu', compute_type='int8'); print('Whisper tiny pronto')"
}

Write-Host ""
Write-Host "Pronto. Proximos passos:" -ForegroundColor Cyan
Write-Host "  cd frontend && npm install && npm start"
Write-Host "  cd electron && npm install && npm start"
Write-Host ""
