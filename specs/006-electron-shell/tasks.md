# Tasks: Shell Electron Desktop

**Feature**: `006-electron-shell` | **Date**: 2026-07-18

## Phase 1: SpecKit & scaffolding

- [x] T001 Criar `specs/006-electron-shell/` (spec, plan, research, tasks, checklist)
- [x] T002 Atualizar `.specify/feature.json` para `specs/006-electron-shell`

## Phase 2: Electron shell mínimo

- [x] T003 Criar `electron/package.json` com electron + scripts start/build
- [x] T004 Implementar `electron/src/main.js` (janela, spawn backend 127.0.0.1, load UI)
- [x] T005 Implementar `electron/src/preload.js` com contextBridge + IPC pasta
- [x] T006 Hardening: sandbox/contextIsolation/nodeIntegration false + CSP

## Phase 3: First-run & packaging

- [x] T007 Scripts first-run FFmpeg/Whisper + check de deps
- [x] T008 Config `electron-builder.yml` Windows (nsis/dir)
- [x] T009 Documentar no README como rodar o app Electron

## Phase 4: Backend desktop alignment (shared with 005)

- [x] T010 Temps Whisper com UUID
- [x] T011 Limite de concorrência `MAX_CONCURRENT_CONVERSIONS`
- [x] T012 Garantir cancel/ZIP/WS P0 (serviço + rotas + testes)
