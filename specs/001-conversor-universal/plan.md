# Implementation Plan: Conversor Universal

**Branch**: `001-conversor-universal` | **Date**: 2026-07-16 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-conversor-universal/spec.md`

## Summary

O Conversor Universal é uma aplicação web que permite aos usuários adicionar arquivos para conversão de duas formas: (1) colocando arquivos em uma pasta "input" designada, ou (2) selecionando arquivos individualmente através de uma janela de seleção. O sistema converte múltiplos tipos de arquivo (vídeos, áudios, imagens, PDFs) para texto. Utiliza pipeline de conversão em cadeia quando necessário (ex: vídeo→áudio→texto em português brasileiro) e permite ao usuário escolher o formato de saída desejado e onde salvar os resultados. Arquitetura com frontend em React/TypeScript e backend em Python/FastAPI.

## Technical Context

**Language/Version**: 
- Backend: Python 3.11+
- Frontend: TypeScript 5.3+

**Primary Dependencies**:
- Backend: FastAPI, Pydantic, FFmpeg, SpeechRecognition, Whisper, Pillow, Tesseract/EasyOCR, PyPDF2, pdfplumber
- Frontend: React 18, Tailwind CSS, Axios, React Router

**Storage**: File system local (nenhum banco de dados necessário para v1)

**Testing**: 
- Backend: pytest, pytest-cov, pytest-asyncio
- Frontend: Jest, React Testing Library
- E2E: Playwright

**Target Platform**: 
- Backend: Linux/macOS/Windows (servidor local)
- Frontend: Web (navegadores modernos - Chrome, Firefox, Safari, Edge)

**Project Type**: Web application (frontend + backend)

**Performance Goals**: 
- Converter 10 arquivos mistos em <5 minutos
- Suportar 100 arquivos simultaneamente
- Atualização de progresso a cada 2 segundos

**Constraints**: 
- FFmpeg deve estar instalado ou ser instalável automaticamente
- Operação em ambiente local (não cloud)
- Acesso ao sistema de arquivos local
- Internet pode ser necessária para download de modelos de OCR/ASR

**Scale/Scope**: 
- Uso individual (single-user)
- Suporte a até 100 arquivos por conversão
- Arquivos de até 1GB cada

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Princípios da Constituição

1. **Universalidade de Formatos** ✅ PASSA
   - Sistema suporta vídeos (MP4, AVI, MKV, MOV, WMV)
   - Sistema suporta áudios (MP3, WAV, FLAC, AAC, OGG)
   - Sistema suporta imagens (JPG, PNG, GIF, BMP, WEBP, TIFF)
   - Sistema suporta PDFs (digital e escaneado)

2. **Conversão em Cadeia (Pipeline)** ✅ PASSA
   - Pipeline vídeo→áudio→texto implementado
   - Cada etapa é independente e testável
   - Conversões intermediárias executadas quando necessário

3. **Flexibilidade de Output** ✅ PASSA
   - Usuário pode escolher formato de saída
   - Opções: texto completo, apenas áudio, apenas OCR
   - Interface clara e acessível para seleção

4. **Arquitetura Modular (Frontend/Backend)** ✅ PASSA
   - Frontend em TypeScript/React
   - Backend em Python/FastAPI
   - Comunicação via JSON/REST
   - Módulos independentes e substituíveis

5. **Test-Driven Development (NON-NEGOTIABLE)** ✅ PASSA
   - TDD obrigatório para todas as funcionalidades
   - Cobertura mínima de 80%
   - Testes de integração para fluxos críticos

### Veredicto: ✅ TODOS OS GATES PASSARAM

## Project Structure

### Documentation (this feature)

```text
specs/001-conversor-universal/
├── plan.md              # Este arquivo (output do /speckit-plan)
├── spec.md              # Especificação da feature
├── research.md          # Output da Fase 0 (pesquisa)
├── data-model.md        # Output da Fase 1 (modelo de dados)
├── quickstart.md        # Output da Fase 1 (guia de validação)
├── contracts/           # Output da Fase 1 (contratos de API)
└── tasks.md             # Output da Fase 2 (tarefas - criado por /speckit-tasks)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py          # Endpoints FastAPI
│   │   └── dependencies.py    # Dependências injetáveis
│   ├── converters/
│   │   ├── __init__.py
│   │   ├── base.py            # Interface base para conversores
│   │   ├── video.py           # Conversor de vídeo (FFmpeg)
│   │   ├── audio.py           # Conversor de áudio (Whisper)
│   │   ├── image.py           # Conversor de imagem (OCR)
│   │   └── pdf.py             # Conversor de PDF
│   ├── pipeline/
│   │   ├── __init__.py
│   │   ├── engine.py          # Motor de pipeline
│   │   └── steps.py           # Etapas de conversão
│   ├── models/
│   │   ├── __init__.py
│   │   ├── file.py            # Modelo de arquivo
│   │   ├── conversion.py      # Modelo de conversão
│   │   └── result.py          # Modelo de resultado
│   ├── services/
│   │   ├── __init__.py
│   │   ├── file_service.py    # Serviço de arquivos
│   │   ├── conversion_service.py  # Serviço de conversão
│   │   └── progress_service.py    # Serviço de progresso (WebSocket)
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── validators.py      # Validações
│   │   └── helpers.py         # Funções auxiliares
│   └── main.py                # Ponto de entrada FastAPI
└── tests/
    ├── unit/
    │   ├── test_converters.py
    │   ├── test_pipeline.py
    │   └── test_services.py
    ├── integration/
    │   ├── test_api.py
    │   └── test_conversion_flow.py
    └── conftest.py

frontend/
├── src/
│   ├── components/
│   │   ├── common/
│   │   │   ├── Button.tsx
│   │   │   ├── ProgressBar.tsx
│   │   │   └── FileList.tsx
│   │   ├── features/
│   │   │   ├── FolderSelector.tsx      # Seleção de pasta "input"
│   │   │   ├── FileSelector.tsx        # Seleção individual de arquivos
│   │   │   ├── OutputFolderSelector.tsx # Seleção pasta de destino
│   │   │   ├── OutputFormatSelector.tsx
│   │   │   ├── ConversionProgress.tsx
│   │   │   └── ResultsList.tsx
│   │   └── layout/
│   │       ├── Header.tsx
│   │       └── Footer.tsx
│   ├── pages/
│   │   ├── Home.tsx
│   │   └── Results.tsx
│   ├── services/
│   │   ├── api.ts             # Cliente API
│   │   └── websocket.ts       # WebSocket para progresso
│   ├── hooks/
│   │   ├── useConversion.ts
│   │   └── useProgress.ts
│   ├── types/
│   │   └── index.ts
│   ├── App.tsx
│   ├── index.tsx
│   └── styles/
│       └── globals.css
├── public/
├── package.json
├── tsconfig.json
├── tailwind.config.js
└── tests/
    ├── components/
    └── integration/

requirements.txt               # Dependências Python
docker-compose.yml             # Opcional: containerização
README.md                      # Documentação principal
```

**Structure Decision**: Estrutura de web application com frontend e backend separados. Backend em Python com FastAPI seguindo arquitetura hexagonal (ports/adapters). Frontend em React com TypeScript seguindo padrão de componentes funcionais. Separação clara entre camadas de API, serviços, modelos e conversores.

## Complexity Tracking

> **Nenhuma violação de constituição justificada**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | N/A | N/A |