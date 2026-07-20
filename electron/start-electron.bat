@echo off
setlocal EnableExtensions
chcp 65001 >nul

set "ELECTRON_DIR=%~dp0"
for %%I in ("%ELECTRON_DIR%..") do set "ROOT=%%~fI"
set "BACKEND=%ROOT%\backend"

echo ========================================
echo   Conversor Universal - Electron
echo ========================================
echo.

if not exist "%BACKEND%\venv\Scripts\python.exe" (
  echo [ERRO] venv do backend nao encontrado.
  echo Rode: powershell -ExecutionPolicy Bypass -File "%ROOT%\scripts\first-run-setup.ps1"
  pause
  exit /b 1
)

if not exist "%ELECTRON_DIR%node_modules\electron" (
  echo [1/2] Instalando dependencias do Electron...
  pushd "%ELECTRON_DIR%"
  call npm install
  if errorlevel 1 (
    echo [ERRO] npm install falhou no electron/
    popd
    pause
    exit /b 1
  )
  popd
)

echo Em modo dev, inicie o frontend em outro terminal:
echo   cd frontend ^&^& npm start
echo O Electron carrega http://127.0.0.1:3000 se frontend/build nao existir.
echo.

set "ELECTRON_START_URL=http://127.0.0.1:3000"
pushd "%ELECTRON_DIR%"
call npm start
popd
endlocal
