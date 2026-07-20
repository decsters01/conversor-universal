# Implementation Plan: Shell Electron Desktop

**Branch**: `006-electron-shell` | **Date**: 2026-07-18 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/006-electron-shell/spec.md`

## Summary

Criar um shell Electron mínimo e seguro que (1) carrega a UI React, (2) expõe diálogo nativo de pasta via IPC, e (3) sobe o backend FastAPI apenas em `127.0.0.1`. Hardening inclui CSP, first-run FFmpeg/Whisper (docs + script) e config electron-builder para Windows.

## Technical Context

**Language/Version**: TypeScript/JavaScript (Electron 33+), Python 3.11+ (sidecar)

**Primary Dependencies**: electron, electron-builder; backend FastAPI/uvicorn existente; frontend React CRA

**Storage**: N/A (histórico permanece em memória do backend nesta fase)

**Testing**: Smoke manual + scripts de verificação de prefs; testes backend P0 existentes

**Target Platform**: Windows 10/11 desktop

**Project Type**: Desktop app (Electron + Python sidecar + React)

**Performance Goals**: Startup UI < 10s em máquina de desenvolvimento; backend health em < 15s

**Constraints**: Backend bind só `127.0.0.1`; renderer sandboxed; sem remote content

**Scale/Scope**: 1 usuário local; 1 janela; 1 processo backend

## Constitution Check

- Isolamento de privilégios no renderer: PASS (FR-001)
- Paths/sanitização existentes no backend: reutilizados
- Sem secrets hardcoded: PASS

## Project Structure

### Documentation (this feature)

```text
specs/006-electron-shell/
├── spec.md
├── plan.md
├── research.md
├── tasks.md
└── checklists/requirements.md
```

### Source Code

```text
electron/
├── package.json
├── electron-builder.yml
├── src/
│   ├── main.js
│   ├── preload.js
│   └── csp.js
scripts/
├── check-desktop-deps.ps1
└── first-run-setup.ps1
frontend/   # existente
backend/    # existente (host 127.0.0.1 no spawn Electron)
```

## Implementation Approach

1. Pacote `electron/` com main/preload e webPreferences seguras.
2. IPC `dialog:selectFolder` → `dialog.showOpenDialog({ properties: ['openDirectory'] })`.
3. Spawn: `backend/venv/Scripts/python.exe -m uvicorn src.main:app --host 127.0.0.1 --port 8000`.
4. LoadURL: `ELECTRON_START_URL` ou `http://127.0.0.1:3000` (dev) / `file://frontend/build/index.html` (prod).
5. CSP via session headers; first-run script + README; electron-builder win target nsis/dir.

## Risks

- Path com espaços no workspace Windows → quotar args do spawn.
- Frontend CRA `file://` precisa `homepage: "."` — documentar fallback para loadURL localhost do build serve se necessário.
- FFmpeg/Whisper não empacotados no MVP — first-run script + mensagem clara.
