# Implementation Plan: Instalador Self-Contained Windows

**Branch**: `007-installer-self-contained` | **Date**: 2026-07-18 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/007-installer-self-contained/spec.md`

## Summary

Transformar o shell Electron (006) em distribuição Windows **self-contained**: instalador NSIS que inclui Python embeddable + deps do backend, FFmpeg essentials, modelo Whisper `tiny`, build React e código backend. Em produção o main spawna o Python empacotado, aponta FFmpeg para `resources/ffmpeg`, carrega UI estática e escuta só em `127.0.0.1`. Sem first-run PowerShell obrigatório para o usuário final.

## Technical Context

**Language/Version**: Electron 33+ (Node), Python 3.11 embeddable (Windows amd64), PowerShell para scripts de build

**Primary Dependencies**: electron-builder (NSIS), Python embeddable + pip, FFmpeg essentials (gyan.dev), faster-whisper (modelo `tiny`), React CRA production build

**Storage**: Modelo Whisper e bins em `process.resourcesPath`; dados de usuário (temp/output) fora do instalador quando possível

**Testing**: Smoke em VM/máquina limpa; checklist de conteúdo do pacote; testes unitários backend existentes (não substituídos)

**Target Platform**: Windows 10/11 x64

**Project Type**: Desktop packaged app (Electron + sidecar Python)

**Performance Goals**: Startup UI < 30s (SC-001); health backend < 20s após spawn

**Constraints**: Host `127.0.0.1`; sem secrets no pacote; excluir artefatos de lixo do workspace; sem assinatura nesta fase

**Scale/Scope**: 1 usuário local; 1 instalador; tamanho estimado do artefato ~500–900 MB (comprimido NSIS ~350–600 MB)

## Constitution Check

- Backend só localhost: PASS (FR-006 / SC-005)
- Sem secrets no bundle: PASS (FR-009)
- Isolamento renderer (herdado 006): PASS
- Paths/validação backend existentes: reutilizados

## Project Structure

### Documentation (this feature)

```text
specs/007-installer-self-contained/
├── spec.md
├── plan.md
├── research.md
├── tasks.md
└── checklists/requirements.md
```

### Runtime layout (após install / em `extraResources`)

```text
<app>/
├── Conversor Universal.exe          # Electron
└── resources/
    ├── app.asar                     # main/preload Electron
    ├── python/                      # Python 3.11 embeddable + site-packages
    ├── ffmpeg/
    │   └── bin/
    │       ├── ffmpeg.exe
    │       └── ffprobe.exe
    ├── whisper/
    │   └── tiny/                    # arquivos do modelo pré-baixados no build
    ├── backend/                     # src + requirements (sem venv do repo)
    └── frontend/                    # conteúdo de frontend/build
```

### Build tooling (repo)

```text
scripts/
├── bundle-python.ps1                # baixa embeddable, pip install -r requirements.txt
├── bundle-ffmpeg.ps1                # baixa essentials → staging/ffmpeg
├── bundle-whisper-tiny.ps1          # pré-baixa modelo tiny → staging/whisper
├── prepare-installer-resources.ps1  # orquestra staging + filtros de exclusão
└── first-run-setup.ps1              # permanece para DEV; não é requisito do usuário final
electron/
├── package.json                     # extraResources → staging/*
├── electron-builder.yml             # target nsis only (dir opcional para debug)
└── src/main.js                      # paths via process.resourcesPath quando app.isPackaged
```

## Decisões fechadas (obrigatórias)

### D1 — Python embeddable + deps em `extraResources`

- Usar **Python 3.11 Windows embeddable amd64** (não PyInstaller, não portable genérico de terceiros).
- No build: extrair para `staging/python`, habilitar `import site` no `python*._pth`, instalar pip, depois `pip install -r backend/requirements.txt` nesse interpretador.
- Empacotar `staging/python` e `staging/backend` (código-fonte do backend, **sem** `venv/`, **sem** `__pycache__/`, **sem** `.env`).
- Em produção: `spawn(resources/python/python.exe, ["-m", "uvicorn", ...], { cwd: resources/backend })`.

### D2 — FFmpeg essentials em `resources/ffmpeg`

- Baixar build **essentials** (gyan.dev, win64) no script de prepare.
- Incluir apenas `bin/ffmpeg.exe` e `bin/ffprobe.exe` (+ DLLs se o zip trouxer na mesma pasta).
- Main define `FFMPEG_BINARY` / prepend `PATH` com `path.join(process.resourcesPath, "ffmpeg", "bin")` no `env` do spawn.

### D3 — Whisper `tiny` pré-bundle no build

- Script de build executa warm-up com o Python de staging: `WhisperModel('tiny', ...)` forçando download para `staging/whisper` (ou `HF_HOME` / cache CTranslate2 apontando para esse dir).
- Em runtime, env do backend aponta o cache para `resources/whisper` para **nunca** exigir rede na primeira conversão.
- Modelos maiores (`base`+) **não** entram no instalador.

### D4 — Frontend: só production build

- Pipeline de dist: `cd frontend && npm ci && npm run build` antes do electron-builder.
- Garantir `homepage: "."` (ou equivalente) para assets relativos sob `file://` / loadFile.
- Main em `app.isPackaged`: `loadFile(path.join(process.resourcesPath, "frontend", "index.html"))`.
- `ELECTRON_START_URL` / porta 3000 apenas em desenvolvimento não empacotado.

### D5 — Spawn backend empacotado, host fixo

- Sempre `--host 127.0.0.1 --port 8000` no spawn Electron.
- Ignorar `BACKEND_HOST=0.0.0.0` se presente em env do sistema.
- CORS inclui origem `file://` e localhost conforme 006.

### D6 — electron-builder target NSIS

- Target principal: **`nsis`** (`oneClick: false`, `allowToChangeInstallationDirectory: true`).
- Target `dir` opcional só para debug local (`npm run pack`), não é o artefato de release.
- Sem `certificateFile` nesta feature.

### D7 — Exclusões explícitas do pacote

Nunca copiar para staging/installer:

| Excluir | Motivo |
|---------|--------|
| `*.rdp` | Credenciais/infra remota |
| `*.ex5` | Artefatos não relacionados |
| `*.mp4` / `test_input/` / vídeos de teste | Peso e irrelevância |
| `.env` com secrets | Segurança |
| `backend/venv/` | Substituído pelo Python embed |
| `frontend/node_modules/`, `electron/node_modules/` no extraResources | Já resolvidos pelo builder / build |
| `node_modules/` da raiz do monorepo | Desnecessário |
| `.git/`, `specs/` (opcional no bundle) | Não necessário em runtime |

Incluir apenas: Electron app, `resources/{python,ffmpeg,whisper,backend,frontend}`.

## Implementation Approach

1. **Staging scripts** — `prepare-installer-resources.ps1` orquestra D1–D3 e copia frontend build + backend filtrado.
2. **electron-builder `extraResources`** — mapear pastas de `staging/` → `resources/`.
3. **main.js paths** — branch `app.isPackaged` vs dev (venv do repo + frontend dev/build local).
4. **Backend env** — `PATH`/`FFMPEG_*` + cache Whisper; `SECRET_KEY` gerado em first-launch em `%APPDATA%` (não commitado, não no instalador).
5. **Pipeline de release** — um comando documentado: prepare → `frontend build` → `electron npm run dist`.
6. **Smoke** — checklist em máquina limpa (SC-001..005).

## Estimated size (aprox.)

| Componente | Tamanho aproximado |
|------------|--------------------|
| Electron runtime + app | 180–220 MB |
| Python embed + site-packages (`faster-whisper`, CTranslate2, FastAPI, etc.) | 250–450 MB |
| FFmpeg essentials (bins) | 80–100 MB |
| Whisper `tiny` | ~75 MB |
| Frontend build | 5–15 MB |
| Backend source | < 5 MB |
| **Total descomprimido** | **~600–900 MB** |
| **Instalador NSIS (comprimido)** | **~350–600 MB** |

Varia com versões de wheels CTranslate2/CUDA vs CPU; **fixar CPU-only** no pip do staging (`ctranslate2` CPU) para manter o tamanho previsível.

## Risks

| Risco | Mitigação |
|-------|-----------|
| Python embeddable + pip frágil | Script idempotente; pin Python 3.11.x; documentar URL oficial |
| `file://` + React Router / assets | `homepage: "."`; preferir `loadFile`; smoke UI |
| Antivírus marca bins empacotados | Documentar; assinatura fica feature futura |
| Tamanho do instalador | CPU-only + só `tiny`; excluir OCR models extras se não no requirements |
| Path com espaços | Sempre quotar args; usar `path.join` |

## What we will NOT implement in this planning pass

- Bundling completo / scripts de staging / mudanças de código — só especificação e plano.
- Code signing, auto-update, macOS/Linux.

## Next command

`/speckit-implement` — executar as tasks em [tasks.md](./tasks.md).
