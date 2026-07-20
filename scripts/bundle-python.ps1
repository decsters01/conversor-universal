#Requires -Version 5.1
<#
.SYNOPSIS
  Baixa Python 3.11 embeddable (Windows amd64), habilita site-packages e instala deps do backend (CPU).
.DESCRIPTION
  Destino: staging/python (relativo a raiz do repositorio).
  Idempotente: reutiliza staging/python se python.exe ja existir (use -Force para refazer).
#>
param(
  [switch]$Force,
  [string]$PythonVersion = "3.11.9"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$StagingPython = Join-Path $Root "staging\python"
$CacheDir = Join-Path $Root "staging\cache"
$ZipName = "python-$PythonVersion-embed-amd64.zip"
$ZipUrl = "https://www.python.org/ftp/python/$PythonVersion/$ZipName"
$ZipPath = Join-Path $CacheDir $ZipName
$GetPipUrl = "https://bootstrap.pypa.io/get-pip.py"
$GetPipPath = Join-Path $CacheDir "get-pip.py"
$Requirements = Join-Path $Root "backend\requirements.txt"

Write-Host "=== bundle-python ===" -ForegroundColor Cyan
Write-Host "Destino: $StagingPython"

New-Item -ItemType Directory -Force -Path $CacheDir | Out-Null

if ($Force -and (Test-Path $StagingPython)) {
  Write-Host "Removendo staging/python (-Force)..." -ForegroundColor Yellow
  Remove-Item -Recurse -Force $StagingPython
}

$PythonExe = Join-Path $StagingPython "python.exe"
if ((Test-Path $PythonExe) -and -not $Force) {
  Write-Host "Python embed ja presente: $PythonExe" -ForegroundColor Green
} else {
  if (-not (Test-Path $ZipPath)) {
    Write-Host "Baixando $ZipUrl ..."
    Invoke-WebRequest -Uri $ZipUrl -OutFile $ZipPath -UseBasicParsing
  } else {
    Write-Host "Zip em cache: $ZipPath"
  }

  New-Item -ItemType Directory -Force -Path $StagingPython | Out-Null
  Write-Host "Extraindo embeddable..."
  Expand-Archive -Path $ZipPath -DestinationPath $StagingPython -Force

  $pth = Get-ChildItem -Path $StagingPython -Filter "python*._pth" | Select-Object -First 1
  if (-not $pth) {
    throw "Arquivo python*._pth nao encontrado em $StagingPython"
  }
  $pthContent = Get-Content -LiteralPath $pth.FullName -Raw
  $pthContent = $pthContent -replace '(?m)^#\s*import\s+site\s*$', 'import site'
  if ($pthContent -notmatch '(?m)^import\s+site\s*$') {
    $pthContent = $pthContent.TrimEnd() + "`r`nimport site`r`n"
  }
  if ($pthContent -notmatch '(?m)^Lib\\site-packages\s*$') {
    $pthContent = $pthContent.TrimEnd() + "`r`nLib\site-packages`r`n"
  }
  # Backend sibling em resources/ (instalador) e staging/ — necessário porque embeddable isola sys.path
  if ($pthContent -notmatch '(?m)^\.\.\\backend\s*$') {
    $pthContent = $pthContent.TrimEnd() + "`r`n..\backend`r`n"
  }
  Set-Content -LiteralPath $pth.FullName -Value $pthContent -NoNewline -Encoding ASCII
  Write-Host "Atualizado $($pth.Name) (import site + ..\backend)" -ForegroundColor Green
}

# Garante ..\backend no ._pth mesmo em runs idempotentes (Python ja presente)
$pthAlways = Get-ChildItem -Path $StagingPython -Filter "python*._pth" -ErrorAction SilentlyContinue | Select-Object -First 1
if ($pthAlways) {
  $alwaysContent = Get-Content -LiteralPath $pthAlways.FullName -Raw
  if ($alwaysContent -notmatch '(?m)^\.\.\\backend\s*$') {
    $alwaysContent = $alwaysContent.TrimEnd() + "`r`n..\backend`r`n"
    Set-Content -LiteralPath $pthAlways.FullName -Value $alwaysContent -NoNewline -Encoding ASCII
    Write-Host "Adicionado ..\backend ao $($pthAlways.Name)" -ForegroundColor Green
  }
}

if (-not (Test-Path $GetPipPath)) {
  Write-Host "Baixando get-pip.py ..."
  Invoke-WebRequest -Uri $GetPipUrl -OutFile $GetPipPath -UseBasicParsing
}

Write-Host "Garantindo pip..."
& $PythonExe $GetPipPath --no-warn-script-location
if ($LASTEXITCODE -ne 0) {
  throw "get-pip.py falhou (exit $LASTEXITCODE)"
}

if (-not (Test-Path $Requirements)) {
  throw "requirements.txt nao encontrado: $Requirements"
}

Write-Host "pip install -r backend/requirements.txt (CPU / sem CUDA)..."
$env:PIP_DISABLE_PIP_VERSION_CHECK = "1"
& $PythonExe -m pip install --upgrade pip setuptools wheel --no-warn-script-location
if ($LASTEXITCODE -ne 0) { throw "pip upgrade falhou" }

& $PythonExe -m pip install -r $Requirements --no-warn-script-location
if ($LASTEXITCODE -ne 0) {
  throw "pip install requirements falhou (exit $LASTEXITCODE). Verifique a rede e rode novamente."
}

Write-Host "bundle-python OK" -ForegroundColor Green
