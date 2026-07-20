# Implementation Plan: Transcrição Local Whisper

**Branch**: `004-transcricao-local-whisper` | **Date**: 2026-07-18 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/004-transcricao-local-whisper/spec.md`

## Summary

Substituir `SpeechRecognition.recognize_google` (API online) por Whisper local com modelo `tiny` (menor oficial), eliminando WinError 10060. Download automático na primeira execução; depois offline.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: `faster-whisper` (CTranslate2), FFmpeg, FastAPI existente

**Storage**: Cache local do modelo Whisper (`~/.cache/huggingface` / cache faster-whisper)

**Testing**: pytest (unit com mock do modelo; integração opcional se modelo presente)

**Target Platform**: Windows 10+ (CPU); Linux/macOS compatível

**Project Type**: Web app (backend FastAPI + frontend React)

**Performance Goals**: Áudio ≤30s transcrito em CPU com modelo `tiny` sem timeout de rede

**Constraints**: Offline após download; modelo padrão = `tiny` (~75 MB); idioma fixo `pt`

**Scale/Scope**: Um conversor (`AudioConverter`); cadeia vídeo→texto reutiliza o mesmo motor

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- Preferir implementação mínima e focada no bug (OK)
- Erros explícitos e mensagens claras (OK — FR-005)
- Sem secrets hardcoded (OK)
- Testes unitários atualizados para o novo motor (OK)

## Project Structure

### Documentation (this feature)

```text
specs/004-transcricao-local-whisper/
├── plan.md
├── research.md
├── quickstart.md
├── checklists/requirements.md
└── tasks.md
```

### Source Code (touch points)

```text
backend/
├── requirements.txt              # add faster-whisper
├── src/converters/audio.py       # Whisper local em vez de Google
├── tests/unit/test_audio_converter.py
└── (.env.example na raiz)        # WHISPER_MODEL=tiny
```

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | — | — |

## Phase 0 / Phase 1

Ver `research.md` e `quickstart.md`. Sem mudança de contrato HTTP (mesmo endpoint de conversão).
