# Conversor Universal

Software **local** (Windows / web) que converte **vídeos, áudios, imagens e PDFs** em texto — sempre em **português brasileiro**.

Quando precisa, usa conversão em cadeia (ex.: vídeo → áudio → texto).

---

## O que funciona hoje

| Recurso | Status |
|---------|--------|
| Converter **vídeo → áudio** (FFmpeg) | Funciona |
| Transcrever **áudio → texto** (Whisper, pt-BR) | Funciona |
| Pipeline **vídeo → áudio → texto** | Funciona |
| **OCR** em imagens (EasyOCR / Tesseract) | Funciona |
| Extrair texto de **PDF** | Funciona |
| Escolher **formato de saída** (texto, só áudio, OCR, etc.) | Funciona |
| Selecionar **arquivos** ou **pasta** (recursiva) | Funciona |
| Escolher **pasta de destino** dos resultados | Funciona |
| **Progresso em tempo real** (WebSocket) | Funciona |
| Download de resultados (**TXT** / **ZIP**) | Funciona |
| App **desktop Electron** (Windows, backend em `127.0.0.1`) | Funciona |
| UI web React em desenvolvimento (`localhost:3000`) | Funciona |

> Desenvolvimento orientado por **Spec Kit**: veja a pasta [`specs/`](specs/).

---

## Formatos suportados

| Tipo | Extensões |
|------|-----------|
| Vídeo | MP4, AVI, MKV, MOV, WMV |
| Áudio | MP3, WAV, FLAC, AAC, OGG |
| Imagem | JPG, JPEG, PNG, GIF, BMP, WEBP, TIFF |
| PDF | PDF (texto digital ou escaneado via OCR) |

### Formatos de saída (API)

| Valor | O que faz |
|-------|-----------|
| `full_text` | Tudo para texto (pipeline completo) |
| `video_to_audio` / `audio_only` | Vídeo → áudio (sem transcrição) |
| `video_to_text` | Vídeo → áudio → texto |
| `audio_to_text` | Áudio → texto (Whisper) |
| `image_to_text` / `ocr_only` | Imagem → texto (OCR) |
| `pdf_text` | PDF → texto |

Idioma de transcrição: **sempre pt-BR**.

---

## Stack

| Camada | Tecnologia |
|--------|------------|
| Backend | Python 3.11+, FastAPI, FFmpeg, Whisper, EasyOCR |
| Frontend | React 18, TypeScript, Axios |
| Desktop | Electron (Windows) |
| API | REST `/api/v1` + WebSocket `/ws` |

---

## Pré-requisitos (modo desenvolvimento)

- **Python** 3.11+
- **Node.js** 18+ e npm 9+
- **FFmpeg** 4.4+ no `PATH`
- (Opcional) **Tesseract OCR** se `OCR_ENGINE=tesseract`

---

## Instalação rápida

```bash
git clone https://github.com/decsters01/conversor-universal.git
cd conversor-universal
cp .env.example .env
```

### Backend

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

---

## Como rodar

### Opção A — Desktop Electron (recomendado no Windows)

```powershell
# 1) Setup inicial (venv, FFmpeg, opcional Whisper)
powershell -ExecutionPolicy Bypass -File .\scripts\first-run-setup.ps1

# 2) Frontend (outro terminal)
cd frontend
npm install
npm start

# 3) Shell Electron (sobe o backend em 127.0.0.1 e abre a janela)
cd ..\electron
npm install
npm start
```

Gerar instalador Windows (NSIS, sem assinatura):

```bash
cd electron
npm run dist
```

Artefatos em `electron/dist/`.

### Opção B — Web (dois terminais)

**Backend** (porta `8000`):

```bash
cd backend
venv\Scripts\activate
uvicorn src.main:app --reload --host 127.0.0.1 --port 8000
```

**Frontend** (porta `3000`):

```bash
cd frontend
npm start
```

Abra [http://localhost:3000](http://localhost:3000).

Documentação interativa da API: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Como usar

1. Abra a interface
2. Escolha **pasta de entrada** ou selecione **arquivos**
3. Escolha a **pasta de destino**
4. Selecione o **formato de saída**
5. Inicie a conversão e acompanhe o progresso
6. Baixe os resultados (arquivo ou ZIP)

---

## Configuração

Principais variáveis (`.env` — modelo em [`.env.example`](.env.example)):

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `BACKEND_HOST` / `BACKEND_PORT` | `127.0.0.1` / `8000` | Servidor API |
| `WHISPER_MODEL` | `tiny` | Modelo Whisper (`tiny`, `base`, `small`…) |
| `WHISPER_LANGUAGE` | `pt` | Idioma da transcrição |
| `OCR_ENGINE` | `easyocr` | `easyocr` ou `tesseract` |
| `MAX_CONCURRENT_CONVERSIONS` | `2` | Jobs em paralelo |
| `MAX_FILE_SIZE_MB` | `1024` | Limite por arquivo |

---

## API (resumo)

Base: `http://localhost:8000/api/v1`

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `GET` | `/formats` | Formatos suportados |
| `POST` | `/folders/validate` | Valida pasta e lista arquivos |
| `POST` | `/conversions` | Inicia conversão |
| `GET` | `/conversions/{id}` | Status |
| `GET` | `/conversions/{id}/results` | Resultados |
| `GET` | `/conversions/{id}/download` | Download ZIP |
| `WS` | `/ws/conversions/{id}` | Progresso ao vivo |

Contrato completo: [`specs/001-conversor-universal/contracts/api-contract.md`](specs/001-conversor-universal/contracts/api-contract.md)

---

## Testes

```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

---

## Estrutura

```text
backend/     # FastAPI, pipeline, conversores
frontend/    # React + TypeScript
electron/    # App desktop Windows
scripts/     # Setup, bundling, instalador
specs/       # Spec Kit (requisitos, planos, tarefas)
```

---

## Limites (v1)

- Uso **local**, um usuário (sem login)
- Até **100 arquivos** por lote; até **1 GB** por arquivo
- Sem DRM / PDF com senha (sem a senha)
- Na primeira execução pode baixar modelos (Whisper / OCR)

---

## Spec Kit

Este projeto usa [Spec Kit](https://github.com/github/spec-kit). Artefatos em [`specs/001-conversor-universal/`](specs/001-conversor-universal/).

Fluxo: `/speckit-specify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement`

---

## Licença

Código aberto — uso livre conforme o repositório. Contribuições são bem-vindas via Pull Request.
