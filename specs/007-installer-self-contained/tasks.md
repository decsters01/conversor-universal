# Tasks: Instalador Self-Contained Windows

**Feature**: `007-installer-self-contained` | **Date**: 2026-07-18

**Prerequisites**: Spec + plan + research prontos. Implementação via `/speckit-implement`.

## Phase 0: SpecKit (esta sessão)

- [x] T000 Criar `specs/007-installer-self-contained/` (spec, plan, research, tasks, checklist)
- [x] T000b Atualizar `.specify/feature.json` → `specs/007-installer-self-contained`

## Phase 1: Staging & exclusões

- [x] T001 Criar `scripts/bundle-python.ps1` (embeddable 3.11 + pip + `requirements.txt` CPU-only → `staging/python`)
- [x] T002 Criar `scripts/bundle-ffmpeg.ps1` (essentials → `staging/ffmpeg/bin`)
- [x] T003 Criar `scripts/bundle-whisper-tiny.ps1` (pré-baixa `tiny` → `staging/whisper`)
- [x] T004 Criar `scripts/prepare-installer-resources.ps1` (orquestra T001–T003, copia `backend/` filtrado + `frontend/build`, aplica exclusões `.rdp`/`.ex5`/vídeos/`.env`/`venv`)

## Phase 2: Electron packaging paths

- [x] T005 Atualizar `electron/package.json` + `electron-builder.yml`: `extraResources` de `staging/*`; target release **nsis**; filtros `files` só shell Electron
- [x] T006 Refatorar `electron/src/main.js`: se `app.isPackaged`, usar `process.resourcesPath` para python/backend/ffmpeg/frontend; senão manter fluxo dev (venv + `:3000`/build local)
- [x] T007 Injetar env no spawn: `PATH`/`FFMPEG_*`, cache Whisper → `resources/whisper`, `BACKEND_HOST=127.0.0.1`, CORS com `file://`
- [x] T008 Garantir frontend production: `homepage: "."` (ou equivalente) e pipeline `npm run build` antes do dist

## Phase 3: Secrets & first-launch

- [x] T009 First-launch: criar config em `%APPDATA%` com `SECRET_KEY` gerado (não embutir secret no instalador)
- [x] T010 Manter `first-run-setup.ps1` documentado como **dev only**; README de produção aponta só ao Setup NSIS

## Phase 4: Docs & smoke

- [x] T011 Atualizar README: “Como construir o instalador” + “O que entra no pacote” + tamanho aproximado
- [x] T012 Smoke checklist máquina limpa: install → UI → health → conversão áudio curta offline → inspeção de exclusões
- [x] T013 (Opcional) Script `scripts/verify-installer-contents.ps1` que falha se achar `.rdp`/`.ex5`/`.env`/vídeos de teste no staging

## Dependency order

```text
T001, T002, T003 → T004 → T005 → T006 → T007
T008 paralelo a T005–T007
T009 após T006
T010–T013 após pacote gerável
```

## Parallel opportunities

- T001 / T002 / T003 em paralelo (downloads independentes)
- T008 (frontend homepage/build) em paralelo com T001–T004

## Implementation notes (2026-07-18)

- Artefato gerado: `electron/dist/Conversor Universal-Setup-1.0.0.exe` (~329 MB)
- `signAndEditExecutable: false` no electron-builder para evitar falha de symlink do winCodeSign sem Developer Mode
- Smoke de conteúdo: `verify-installer-contents.ps1` PASS; smoke em máquina limpa documentado em `smoke-checklist.md`
