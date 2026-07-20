# Research: Conversor Universal

**Date**: 2026-07-16
**Feature**: Conversor Universal
**Status**: Complete

## Summary

Pesquisa realizada para identificar as melhores tecnologias e abordagens para implementação do Conversor Universal. Todas as decisões técnicas foram tomadas com base em critérios de maturidade, performance, facilidade de uso e comunidade ativa.

## Decisions

### 1. Framework Backend: FastAPI

**Decision**: Usar FastAPI como framework web para o backend.

**Rationale**:
- Performance superior a Flask e Django para APIs REST
- Suporte nativo a async/await (essencial para processamento paralelo de arquivos)
- Type hints obrigatórios (alinhado com PEP 8 e qualidade de código)
- Documentação automática via Swagger/OpenAPI
- Validação de dados integrada via Pydantic
- Comunidade ativa e crescimento rápido

**Alternatives Considered**:
- Flask: Mais simples, mas sem suporte async nativo e menos performático
- Django: Framework full-stack muito pesado para uma API simples
- Tornado: Boa performance, mas menos ergonômico que FastAPI

### 2. Framework Frontend: React + TypeScript

**Decision**: Usar React 18 com TypeScript para o frontend.

**Rationale**:
- Ecossistema maduro e vasta comunidade
- TypeScript garante type safety e melhor DX
- React 18 com Concurrent Features para UI responsiva
- Large pool de desenvolvedores disponíveis
- Suporte excelente a testes (Jest, React Testing Library)

**Alternatives Considered**:
- Vue.js: Boa alternativa, mas menor ecossistema no Brasil
- Angular: Framework muito pesado para este projeto
- Svelte: Promissor, mas menos maduro e menor comunidade

### 3. Conversão de Vídeo: FFmpeg

**Decision**: Usar FFmpeg para extração de áudio de vídeos.

**Rationale**:
- Padrão da indústria para manipulação de vídeo/áudio
- Suporte a todos os formatos necessários (MP4, AVI, MKV, MOV, WMV)
- Performance excepcional e baixo consumo de memória
- Cross-platform (Windows, Linux, macOS)
- Extensivamente testado e documentado

**Alternatives Considered**:
- MoviePy: Wrapper Python, mas menos performático e flexível
- OpenCV: Foco em visão computacional, não ideal para áudio
- PyAV: Binding Python para FFmpeg, mas menos maduro

### 4. Transcrição de Áudio: OpenAI Whisper

**Decision**: Usar OpenAI Whisper (via whisper library) para transcrição de áudio, sempre em português brasileiro.

**Rationale**:
- Estado da arte em transcrição de áudio
- Suporte nativo a português brasileiro
- Modelos de diferentes tamanhos (tiny, base, small, medium, large)
- Pode rodar localmente (sem dependência de cloud)
- Precisão superior a 90% para áudios claros em português

**Alternatives Considered**:
- Google Speech Recognition: Requer internet e tem limites de uso
- Mozilla DeepSpeech: Menos preciso que Whisper para português
- Vosk: Offline, mas menos preciso que Whisper

### 5. OCR de Imagens: EasyOCR + Tesseract

**Decision**: Usar EasyOCR como primário e Tesseract como fallback.

**Rationale**:
- EasyOCR: Melhor para textos complexos e múltiplos idiomas
- Tesseract: Mais rápido para textos simples e bem formatados
- Combinação garante melhor cobertura de casos
- Ambos são open-source e gratuitos

**Alternatives Considered**:
- Google Cloud Vision: Requer internet e custos por uso
- Amazon Textract: Idem
- PaddleOCR: Boa alternativa, mas menos maduro

### 6. Extração de PDF: pdfplumber + PyPDF2

**Decision**: Usar pdfplumber como primário e PyPDF2 como fallback.

**Rationale**:
- pdfplumber: Melhor para PDFs complexos com tabelas e layouts
- PyPDF2: Mais rápido para PDFs simples com texto digital
- Combinação garante melhor extração em diferentes tipos de PDF
- Ambos suportam PDFs escaneados (com OCR)

**Alternatives Considered**:
- Camelot: Foco em tabelas, menos versátil
- Tabula-py: Wrapper Java, mais pesado
- pdfminer.six: Mais complexo e menos ergonômico

### 7. Comunicação Frontend-Backend: REST + WebSocket

**Decision**: Usar REST para operações CRUD e WebSocket para progresso em tempo real.

**Rationale**:
- REST: Padrão para operações de conversão (iniciar, cancelar, listar)
- WebSocket: Essencial para atualizações de progresso em tempo real
- FastAPI suporta ambos nativamente
- Frontend pode usar Axios (REST) e Socket.IO (WebSocket)

**Alternatives Considered**:
- Apenas REST com polling: Menos eficiente e mais latência
- GraphQL: Overhead desnecessário para este caso de uso
- gRPC: Complexo demais para uma aplicação web

### 8. Gerenciamento de Estado Frontend: React Context + Hooks

**Decision**: Usar React Context API com custom hooks.

**Rationale**:
- Nativo do React, sem dependências externas
- Suficiente para o escopo do projeto (single-user)
- Custom hooks encapsulam lógica de conversão e progresso
- Fácil de testar e manter

**Alternatives Considered**:
- Redux: Overkill para este projeto
- Zustand: Boa alternativa, mas Context é suficiente
- Jotai/Recoil: Atom-based, desnecessário para este caso

### 9. Estilização: Tailwind CSS

**Decision**: Usar Tailwind CSS para estilização.

**Rationale**:
- Utility-first: Desenvolvimento rápido de UI
- Performance: Gera apenas CSS utilizado
- Consistência: Design system embutido
- DX: IntelliSense e autocomplete excelente
- Comunidade ativa e vasta documentação

**Alternatives Considered**:
- CSS Modules: Mais verboso e menos produtivo
- Styled Components: Runtime overhead
- Chakra UI: Component library, menos flexibilidade

### 10. Testes: pytest + Jest + Playwright

**Decision**: 
- Backend: pytest com pytest-cov e pytest-asyncio
- Frontend: Jest com React Testing Library
- E2E: Playwright

**Rationale**:
- pytest: Padrão para Python, excelente DX e plugins
- Jest: Padrão para React, rápido e com boa cobertura
- Playwright: Moderno, multi-browser, bom para E2E

**Alternatives Considered**:
- unittest (Python): Mais verboso e menos ergonômico
- Vitest: Boa alternativa a Jest, mas menos maduro
- Cypress: Popular, mas Playwright é mais moderno

## Research Tasks Completed

- [x] Identificar melhores frameworks para backend Python
- [x] Identificar melhores frameworks para frontend TypeScript
- [x] Pesquisar bibliotecas de conversão de vídeo
- [x] Pesquisar bibliotecas de transcrição de áudio
- [x] Pesquisar bibliotecas de OCR
- [x] Pesquisar bibliotecas de extração de PDF
- [x] Definir padrão de comunicação frontend-backend
- [x] Definir gerenciamento de estado frontend
- [x] Definir abordagem de estilização
- [x] Definir stack de testes

## Next Steps

Completada a pesquisa, estamos prontos para avançar para a Fase 1: Design & Contracts.