# Research: Instalador Self-Contained Windows

**Feature**: `007-installer-self-contained` | **Date**: 2026-07-18

## Current state (inspecionado)

| Área | Situação hoje |
|------|----------------|
| `electron/package.json` | electron-builder NSIS+dir; `extraResources` só `../scripts` |
| `electron/src/main.js` | Spawn usa `backend/venv` ou `python` do PATH; UI via `ELECTRON_START_URL` / `frontend/build` / `:3000` |
| `scripts/first-run-setup.ps1` | Cria venv, checa FFmpeg no PATH, Whisper sob demanda — **dev-oriented** |
| README | Fluxo Electron depende de first-run + `npm start` do frontend |
| `.env.example` | `WHISPER_MODEL=tiny`, host localhost documentado |

Gap: o instalador atual **não** embute Python/FFmpeg/Whisper/UI de produção de forma self-contained.

## Decisions (fechadas — sem Option A/B)

### 1. Python: embeddable oficial + pip no staging

- **Decision**: Python 3.11 **Windows embeddable** amd64 + `pip install -r backend/requirements.txt` no diretório de staging; distribuído via `extraResources/python`.
- **Why**: Alinhado ao Windows x64 do repo; evita PyInstaller (mais frágil com faster-whisper/CTranslate2); reutiliza o mesmo código FastAPI.
- **Rejected**: depender do Python do sistema; PyInstaller one-file; conda portable.

### 2. FFmpeg: essentials embutido

- **Decision**: FFmpeg essentials win64 em `resources/ffmpeg/bin`; env do sidecar aponta PATH/`FFMPEG_BINARY`.
- **Why**: Mesma família de build já citada no first-run; tamanho aceitável; não exige PATH do usuário.
- **Rejected**: winget/choco no first-run do usuário final; full shared build.

### 3. Whisper: pré-bundle `tiny` no CI/build

- **Decision**: Download do modelo `tiny` durante `prepare-installer-resources` e inclusão em `resources/whisper`; runtime offline.
- **Why**: Cumpre SC-002 sem internet; ~75 MB previsível; default já é `tiny` no `.env.example`.
- **Rejected**: download no first-run do instalador (pior UX offline); embutir `base`/`small`.

### 4. Frontend: production build apenas

- **Decision**: `npm run build` → `resources/frontend`; main usa `loadFile` quando `app.isPackaged`.
- **Why**: Produção não pode depender de `npm start`/webpack-dev-server.
- **Rejected**: servir UI via uvicorn estático nesta fase (possível depois, mas loadFile é suficiente).

### 5. Empacotamento: electron-builder NSIS + extraResources

- **Decision**: Target release = **NSIS**; conteúdos nativos/Python/UI via `extraResources` (não dentro do asar — bins e Python precisam de filesystem real).
- **Why**: Já iniciado na 006; `extraResources` é o padrão electron-builder para sidecars.
- **Rejected**: Squirrel; MSI como primário; zip-only como release.

### 6. Secrets e lixo do workspace

- **Decision**: Gerar `SECRET_KEY` em `%APPDATA%/ConversorUniversal/` no primeiro launch se ausente; filtros de exclusão para `.rdp`, `.ex5`, vídeos de teste, `.env`, `venv`, monorepo `node_modules`.
- **Why**: FR-009 / SC-004; workspace atual contém artefatos perigosos/irrelevantes.

### 7. Wheels CPU-only

- **Decision**: No staging pip, instalar stack **CPU** (evitar CUDA wheels gigantes).
- **Why**: Controla tamanho (~600–900 MB descomprimido) e roda em PCs sem GPU NVIDIA.

## References

- Python embeddable packages (python.org Windows)
- electron-builder `extraResources` / NSIS options
- faster-whisper / CTranslate2 model cache locations
- Specs 005 e 006 (localhost, shell Electron)
