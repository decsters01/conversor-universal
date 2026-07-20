# Research: Transcrição Local Whisper

**Date**: 2026-07-18 | **Feature**: 004-transcricao-local-whisper

## Problem

`AudioConverter` usa `speech_recognition.Recognizer.recognize_google()`, que chama a API Google Speech. Em redes com bloqueio/timeout → `WinError 10060` e conversão "Falhou".

## Decision

Usar **faster-whisper** com modelo **`tiny`** (menor Whisper oficial, ~75 MB), idioma `pt`.

### Rationale

- Alinhado à research do 001 (Whisper local)
- `tiny` é o menor modelo Whisper (atende pedido do usuário)
- `faster-whisper` baixa de Hugging Face (`Systran/faster-whisper-tiny`) e roda em CPU com `int8`
- Evita dependência runtime da API Google

### Alternatives Considered

| Opção | Por que não |
|-------|-------------|
| Continuar Google STT | Causa o bug (timeout) |
| openai-whisper + torch | Torch pesado demais no Windows |
| Vosk PT | Menor qualidade; projeto já escolheu Whisper |
| Whisper `base` | Maior que o necessário; usuário pediu o menor |

## Config

- `WHISPER_MODEL=tiny` (default)
- `WHISPER_LANGUAGE=pt` (Whisper usa código ISO `pt`, não `pt-BR`)

## Error mapping

- Falha de download/rede → mensagem clara em PT
- Áudio incompreensível → texto marcador ou string vazia controlada
- Exceção genérica → `ConversionError` com mensagem legível
