# Quickstart Guide: Conversor Universal

**Date**: 2026-07-16
**Feature**: Conversor Universal
**Status**: Complete

## Overview

Guia rápido para validar o funcionamento do Conversor Universal. Inclui pré-requisitos, configuração, cenários de teste e comandos essenciais.

## Pré-requisitos

### Sistema Operacional
- Linux (Ubuntu 20.04+, Debian 11+)
- macOS (11+)
- Windows (10+ com WSL2 recomendado)

### Software Necessário

**Backend (Python)**:
- Python 3.11+
- pip 23.0+
- FFmpeg 4.4+ (para conversão de vídeo/áudio)
- Tesseract OCR 5.0+ (opcional, para OCR alternativo)

**Frontend (Node.js)**:
- Node.js 18+
- npm 9+ ou yarn 1.22+

**Opcional**:
- Docker 24+ e Docker Compose v2 (para containerização)
- Git 2.30+ (para versionamento)

### Instalação Rápida

**Ubuntu/Debian**:
```bash
# Atualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Python e pip
sudo apt install python3.11 python3.11-venv python3-pip -y

# Instalar FFmpeg
sudo apt install ffmpeg -y

# Instalar Tesseract OCR (opcional)
sudo apt install tesseract-ocr tesseract-ocr-por tesseract-ocr-eng -y

# Instalar Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install nodejs -y
```

**macOS (com Homebrew)**:
```bash
# Instalar dependências
brew install python@3.11 ffmpeg tesseract node
```

**Windows (com WSL2)**:
```powershell
# Instalar WSL2 (se não instalado)
wsl --install -d Ubuntu

# Dentro do WSL2, seguir instruções do Ubuntu acima
```

## Configuração do Projeto

### 1. Clonar Repositório

```bash
git clone <repository-url>
cd conversor-universal
```

### 2. Configurar Backend

```bash
# Criar ambiente virtual
cd backend
python3.11 -m venv venv
source venv/bin/activate  # Linux/macOS
# ou
venv\Scripts\activate  # Windows

# Instalar dependências
pip install -r requirements.txt

# Verificar instalação
python -c "import fastapi; print(f'FastAPI {fastapi.__version__}')"
```

### 3. Configurar Frontend

```bash
# Instalar dependências
cd frontend
npm install

# Verificar instalação
npm list react
```

### 4. Configuração de Ambiente

Criar arquivo `.env` na raiz do projeto:

```env
# Backend
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
WHISPER_MODEL=base
OCR_ENGINE=easyocr
MAX_FILE_SIZE_MB=1024
OUTPUT_DIR=./output

# Frontend
REACT_APP_API_URL=http://localhost:8000/api/v1
REACT_APP_WS_URL=ws://localhost:8000/ws
```

## Validação Rápida

### Cenário 1: Verificar Backend

```bash
# Iniciar backend
cd backend
source venv/bin/activate
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Em outro terminal, testar endpoint
curl http://localhost:8000/api/v1/formats

# Esperado:
# {"video":["mp4","avi","mkv","mov","wmv"],"audio":["mp3","wav","flac","aac","ogg"],"image":["jpg","jpeg","png","gif","bmp","webp","tiff"],"pdf":["pdf"]}
```

### Cenário 2: Verificar Frontend

```bash
# Iniciar frontend
cd frontend
npm start

# Abrir navegador em http://localhost:3000
# Verificar se a página carrega corretamente
```

### Cenário 3: Validar Pasta

```bash
# Criar pasta de teste com arquivos de exemplo
mkdir -p test-files
# Adicionar alguns arquivos de teste (vídeos, áudios, imagens, PDFs)

# Validar pasta via API
curl -X POST http://localhost:8000/api/v1/folders/validate \
  -H "Content-Type: application/json" \
  -d '{"path": "./test-files"}'

# Esperado:
# {"valid":true,"path":"./test-files","total_files":N,"files_by_type":{...},"files":[...]}
```

### Cenário 4: Iniciar Conversão

```bash
# Iniciar conversão de teste
curl -X POST http://localhost:8000/api/v1/conversions \
  -H "Content-Type: application/json" \
  -d '{
    "folder_path": "./test-files",
    "output_format": "full_text",
    "options": {
      "language": "pt-BR",
      "whisper_model": "base"
    }
  }'

# Salvar o ID retornado
CONVERSION_ID="<returned-id>"

# Verificar status
curl http://localhost:8000/api/v1/conversions/$CONVERSION_ID

# Acompanhar progresso via WebSocket (usando wscat ou similar)
wscat -c ws://localhost:8000/ws/conversions/$CONVERSION_ID
```

### Cenário 5: Baixar Resultados

```bash
# Listar resultados
curl http://localhost:8000/api/v1/conversions/$CONVERSION_ID/results

# Baixar resultado individual
curl -O http://localhost:8000/api/v1/results/<result-id>/download

# Baixar todos como ZIP
curl -O http://localhost:8000/api/v1/conversions/$CONVERSION_ID/download
```

## Testes Automatizados

### Backend

```bash
cd backend
source venv/bin/activate

# Executar todos os testes
pytest

# Executar com cobertura
pytest --cov=src --cov-report=html

# Executar testes específicos
pytest tests/unit/test_converters.py -v
pytest tests/integration/test_api.py -v
```

### Frontend

```bash
cd frontend

# Executar testes
npm test

# Executar com cobertura
npm test -- --coverage

# Executar testes específicos
npm test -- --testPathPattern=FolderSelector
```

### E2E (Playwright)

```bash
# Instalar Playwright (se necessário)
cd frontend
npx playwright install

# Executar testes E2E
npx playwright test

# Executar com interface visual
npx playwright test --ui
```

## Cenários de Validação Detalhados

### CV-001: Conversão Completa de Pasta Mista

**Objetivo**: Validar conversão de pasta com múltiplos tipos de arquivo

**Pré-requisitos**:
- Pasta `test-files/` com:
  - 2 vídeos (MP4, AVI)
  - 2 áudios (MP3, WAV)
  - 2 imagens (JPG com texto, PNG com texto)
  - 2 PDFs (1 digital, 1 escaneado)

**Passos**:
1. Iniciar backend e frontend
2. Selecionar pasta `test-files/` na interface
3. Escolher formato "Texto Completo"
4. Clicar em "Converter"
5. Acompanhar progresso
6. Baixar resultados

**Critérios de Sucesso**:
- Todos os 8 arquivos convertidos
- Taxa de sucesso >= 87.5% (7/8)
- Tempo total < 5 minutos
- Texto extraído é legível e coerente

### CV-002: Conversão Apenas Vídeo para Áudio

**Objetivo**: Validar conversão seletiva

**Pré-requisitos**:
- Pasta com 3 vídeos (MP4, MKV, MOV)

**Passos**:
1. Selecionar pasta na interface
2. Escolher formato "Apenas Áudio"
3. Iniciar conversão
4. Baixar resultados

**Critérios de Sucesso**:
- 3 arquivos de áudio gerados (MP3 ou WAV)
- Duração do áudio corresponde ao vídeo
- Qualidade do áudio preservada

### CV-003: Tratamento de Erros

**Objetivo**: Validar comportamento em cenários de erro

**Pré-requisitos**:
- Pasta com:
  - 1 arquivo corrompido
  - 1 arquivo protegido por senha
  - 1 arquivo de formato não suportado

**Passos**:
1. Selecionar pasta na interface
2. Iniciar conversão
3. Verificar tratamento de erros

**Critérios de Sucesso**:
- Arquivos válidos convertidos normalmente
- Erros específicos exibidos para cada arquivo problemático
- Conversão não interrompida por erros individuais

## Troubleshooting

### Problema: FFmpeg não encontrado

**Solução**:
```bash
# Verificar instalação
ffmpeg -version

# Se não instalado, instalar:
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg

# Windows
# Baixar de https://ffmpeg.org/download.html
```

### Problema: Erro de permissão na pasta

**Solução**:
```bash
# Verificar permissões
ls -la /caminho/para/pasta

# Conceder permissões
chmod -R 755 /caminho/para/pasta
```

### Problema: Modelo Whisper não carrega

**Solução**:
```bash
# Verificar espaço em disco (modelos podem ser grandes)
df -h

# Limpar cache do modelo (se corrompido)
rm -rf ~/.cache/whisper

# Usar modelo menor
export WHISPER_MODEL=tiny
```

### Problema: Frontend não conecta ao backend

**Solução**:
```bash
# Verificar se backend está rodando
curl http://localhost:8000/health

# Verificar CORS no backend
# Adicionar origem do frontend em CORS_ORIGINS

# Verificar variáveis de ambiente
echo $REACT_APP_API_URL
```

## Comandos Úteis

### Backend

```bash
# Iniciar em modo desenvolvimento
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Iniciar em modo produção
uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4

# Gerar documentação OpenAPI
python -m src.generate_docs

# Limpar arquivos temporários
rm -rf output/* temp/*
```

### Frontend

```bash
# Iniciar em modo desenvolvimento
npm start

# Build para produção
npm run build

# Analisar bundle
npm run analyze

# Lint
npm run lint
```

### Docker (Opcional)

```bash
# Build e iniciar todos os serviços
docker-compose up --build

# Apenas backend
docker-compose up backend

# Apenas frontend
docker-compose up frontend

# Parar todos os serviços
docker-compose down
```

## Próximos Passos

Após validar o quickstart:
1. Executar `/speckit-tasks` para gerar lista de tarefas detalhada
2. Implementar funcionalidades seguindo TDD
3. Executar testes automatizados
4. Realizar code review
5. Deploy em ambiente de staging