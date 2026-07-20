#Requires -Version 5.1
<#
.SYNOPSIS
  Baixa FFmpeg essentials (win64) e copia binarios para staging/ffmpeg/bin.
.DESCRIPTION
  Fonte: gyan.dev release essentials zip. Inclui ffmpeg.exe, ffprobe.exe e DLLs do bin/.
#>
param(
  [switch]$Force
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$StagingFfmpeg = Join-Path $Root "staging\ffmpeg"
$StagingBin = Join-Path $StagingFfmpeg "bin"
$CacheDir = Join-Path $Root "staging\cache"
$ZipName = "ffmpeg-release-essentials.zip"
$ZipUrl = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
$ZipPath = Join-Path $CacheDir $ZipName
$ExtractDir = Join-Path $CacheDir "ffmpeg-extract"

Write-Host "=== bundle-ffmpeg ===" -ForegroundColor Cyan
Write-Host "Destino: $StagingBin"

New-Item -ItemType Directory -Force -Path $CacheDir | Out-Null

$FfmpegExe = Join-Path $StagingBin "ffmpeg.exe"
if ((Test-Path $FfmpegExe) -and -not $Force) {
  Write-Host "FFmpeg ja presente: $FfmpegExe" -ForegroundColor Green
  exit 0
}

if ($Force -and (Test-Path $StagingFfmpeg)) {
  Remove-Item -Recurse -Force $StagingFfmpeg
}

if (-not (Test-Path $ZipPath)) {
  Write-Host "Baixando $ZipUrl ..."
  Invoke-WebRequest -Uri $ZipUrl -OutFile $ZipPath -UseBasicParsing
} else {
  Write-Host "Zip em cache: $ZipPath"
}

if (Test-Path $ExtractDir) {
  Remove-Item -Recurse -Force $ExtractDir
}
New-Item -ItemType Directory -Force -Path $ExtractDir | Out-Null
Write-Host "Extraindo FFmpeg essentials..."
Expand-Archive -Path $ZipPath -DestinationPath $ExtractDir -Force

$binSource = Get-ChildItem -Path $ExtractDir -Recurse -Directory -Filter "bin" |
  Where-Object { Test-Path (Join-Path $_.FullName "ffmpeg.exe") } |
  Select-Object -First 1

if (-not $binSource) {
  throw "Pasta bin/ com ffmpeg.exe nao encontrada no zip essentials"
}

New-Item -ItemType Directory -Force -Path $StagingBin | Out-Null
Copy-Item -Path (Join-Path $binSource.FullName "*") -Destination $StagingBin -Force

if (-not (Test-Path (Join-Path $StagingBin "ffmpeg.exe"))) {
  throw "ffmpeg.exe nao foi copiado para $StagingBin"
}
if (-not (Test-Path (Join-Path $StagingBin "ffprobe.exe"))) {
  throw "ffprobe.exe nao foi copiado para $StagingBin"
}

Write-Host "bundle-ffmpeg OK ($StagingBin)" -ForegroundColor Green
