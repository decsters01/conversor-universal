# Research: Shell Electron Desktop

**Feature**: `006-electron-shell` | **Date**: 2026-07-18

## Decisions

### 1. Electron + sidecar Python (não embutir CPython no installer ainda)

- **Decision**: Spawn do venv existente via `child_process.spawn`.
- **Why**: MVP rápido e alinhado ao repo atual; evita pyinstaller nesta fase.
- **Alt**: PyInstaller / embedded Python — adiado.

### 2. Diálogo de pasta no main (IPC), não tkinter

- **Decision**: `dialog.showOpenDialog` no main; preload expõe `window.desktopAPI.selectFolder()`.
- **Why**: Spec 005 FR-005; tkinter em servidor era anti-padrão.
- **Alt**: Manter `/folders/browse` só como fallback web/dev.

### 3. Bind `127.0.0.1` obrigatório no spawn Electron

- **Decision**: Ignorar `BACKEND_HOST=0.0.0.0` do `.env.example` quando spawnado pelo Electron.
- **Why**: SC-003 da 005 / FR-003 desta feature.

### 4. Hardening renderer

- **Decision**: `contextIsolation: true`, `nodeIntegration: false`, `sandbox: true`, CSP default-src 'self' + connect-src localhost.
- **Why**: Checklist OWASP Electron / FR-001/005.

### 5. First-run FFmpeg / Whisper

- **Decision**: Script PowerShell `scripts/first-run-setup.ps1` + seção README; app mostra dialog se health/ffmpeg falhar.
- **Why**: Empacotar bins no installer assinado é P2.

### 6. electron-builder

- **Decision**: Target `nsis` + `dir` sem certificateFile.
- **Why**: Artefato Windows gerável; assinatura fica para depois.

## References

- Electron security tutorial (contextIsolation, sandbox)
- Spec 005 recalibrada para alvo Electron
