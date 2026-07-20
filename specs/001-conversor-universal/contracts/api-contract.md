# API Contract: Conversor Universal

**Date**: 2026-07-16
**Version**: 1.0.0
**Base URL**: `http://localhost:8000/api/v1`

## Overview

Contrato de API REST para o Conversor Universal. Define endpoints, métodos, request/response schemas e códigos de erro.

## Authentication

Para v1, não há autenticação (sistema local single-user). Futuras versões podem adicionar autenticação via JWT.

## Endpoints

### 1. Listar Formatos Suportados

**Endpoint**: `GET /formats`

**Description**: Retorna todos os formatos de arquivo suportados pelo sistema.

**Response (200 OK)**:
```json
{
  "video": ["mp4", "avi", "mkv", "mov", "wmv"],
  "audio": ["mp3", "wav", "flac", "aac", "ogg"],
  "image": ["jpg", "jpeg", "png", "gif", "bmp", "webp", "tiff"],
  "pdf": ["pdf"]
}
```

### 2. Validar Pasta

**Endpoint**: `POST /folders/validate`

**Description**: Valida se uma pasta existe e lista os arquivos suportados **recursivamente** (todas as subpastas).

**Query Parameters**:
- `folder_path` (string, required): Caminho absoluto da pasta

**Response (200 OK)**:
```json
{
  "valid": true,
  "path": "/home/user/videos",
  "recursive": true,
  "total_files": 15,
  "supported_files": 15,
  "files_by_type": {
    "video": 5,
    "audio": 3,
    "image": 4,
    "pdf": 3
  },
  "errors": []
}
```

**Error Response (400 Bad Request)**:
```json
{
  "detail": "Nenhum arquivo suportado encontrado na pasta nem nas subpastas"
}
```

### 2b. Selecionar Pasta (Diálogo Nativo)

**Endpoint**: `POST /folders/browse`

**Description**: Abre o diálogo nativo do sistema operacional para o usuário escolher uma pasta de entrada.

**Response (200 OK — seleção)**:
```json
{
  "cancelled": false,
  "path": "C:\\Users\\user\\Documents\\input"
}
```

**Response (200 OK — cancelado)**:
```json
{
  "cancelled": true,
  "path": null
}
```

### 2c. (legado) Validar Pasta — corpo JSON

**Endpoint**: `POST /folders/validate`

**Description**: Valida se uma pasta existe e lista os arquivos suportados.

**Request Body**:
```json
{
  "path": "/home/user/videos"
}
```

**Response (200 OK)**:
```json
{
  "valid": true,
  "path": "/home/user/videos",
  "total_files": 15,
  "files_by_type": {
    "video": 5,
    "audio": 3,
    "image": 4,
    "pdf": 3
  },
  "files": [
    {
      "name": "video1.mp4",
      "path": "/home/user/videos/video1.mp4",
      "type": "video",
      "size": 104857600,
      "extension": ".mp4"
    }
  ],
  "warnings": [],
  "errors": []
}
```

**Error Response (400 Bad Request)**:
```json
{
  "valid": false,
  "error": "Folder not found or not accessible",
  "details": "Path '/invalid/path' does not exist"
}
```

### 3. Iniciar Conversão

**Endpoint**: `POST /conversions`

**Description**: Inicia uma nova conversão de arquivos.

**Request Body**:
```json
{
  "input_type": "folder",
  "folder_path": "/home/user/videos",
  "selected_files": ["/path/to/file1.mp4", "/path/to/file2.pdf"],
  "output_format": "full_text",
  "output_directory": "/home/user/output",
  "options": {
    "ocr_engine": "easyocr",
    "whisper_model": "base"
  }
}
```

**Enumerações para `input_type`**:
- `folder`: Usar pasta "input" (folder_path obrigatório)
- `files`: Seleção individual de arquivos (selected_files obrigatório)

**Enumerações para `output_format`**:
- `full_text`: Conversão completa para texto
- `audio_only`: Apenas vídeo para áudio
- `ocr_only`: Apenas OCR de imagens
- `pdf_text`: Apenas extração de PDF
- `video_to_text`: Vídeo para texto (pipeline completo)
- `image_to_text`: Imagem para texto (OCR)
- `audio_to_text`: Áudio para texto (transcrição)

**Response (201 Created)**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "input_type": "folder",
  "folder_path": "/home/user/videos",
  "output_format": "full_text",
  "output_directory": "/home/user/output",
  "total_files": 15,
  "created_at": "2026-07-16T01:00:00Z",
  "estimated_time": 300
}
```

### 4. Listar Conversões

**Endpoint**: `GET /conversions`

**Description**: Lista todas as conversões.

**Query Parameters**:
- `status` (optional): Filtrar por status (pending, running, completed, failed, cancelled)
- `limit` (optional): Limite de resultados (default: 20)
- `offset` (optional): Offset para paginação (default: 0)

**Response (200 OK)**:
```json
{
  "total": 50,
  "limit": 20,
  "offset": 0,
  "conversions": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "status": "running",
      "folder_path": "/home/user/videos",
      "output_format": "full_text",
      "progress": 0.45,
      "total_files": 15,
      "processed_files": 7,
      "successful_files": 6,
      "failed_files": 1,
      "created_at": "2026-07-16T01:00:00Z",
      "estimated_time_remaining": 150
    }
  ]
}
```

### 5. Obter Detalhes da Conversão

**Endpoint**: `GET /conversions/{id}`

**Description**: Obtém detalhes de uma conversão específica.

**Response (200 OK)**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "running",
  "folder_path": "/home/user/videos",
  "output_format": "full_text",
  "progress": 0.45,
  "total_files": 15,
  "processed_files": 7,
  "successful_files": 6,
  "failed_files": 1,
  "created_at": "2026-07-16T01:00:00Z",
  "started_at": "2026-07-16T01:00:05Z",
  "estimated_time_remaining": 150,
  "files": [
    {
      "id": "file-uuid-1",
      "name": "video1.mp4",
      "status": "completed",
      "progress": 1.0,
      "result_id": "result-uuid-1"
    },
    {
      "id": "file-uuid-2",
      "name": "video2.mp4",
      "status": "processing",
      "progress": 0.7,
      "current_step": "audio_extraction"
    }
  ],
  "errors": [
    {
      "file_id": "file-uuid-3",
      "file_name": "corrupted.mp4",
      "error": "File is corrupted and cannot be processed",
      "timestamp": "2026-07-16T01:02:30Z"
    }
  ]
}
```

**Error Response (404 Not Found)**:
```json
{
  "error": "Conversion not found",
  "details": "No conversion found with ID 'invalid-uuid'"
}
```

### 6. Cancelar Conversão

**Endpoint**: `POST /conversions/{id}/cancel`

**Description**: Cancela uma conversão em andamento.

**Response (200 OK)**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "cancelled",
  "message": "Conversion cancelled successfully",
  "processed_files": 7,
  "remaining_files": 8
}
```

**Error Response (400 Bad Request)**:
```json
{
  "error": "Cannot cancel conversion",
  "details": "Conversion is not in a cancellable state (current: completed)"
}
```

### 7. Pausar Conversão

**Endpoint**: `POST /conversions/{id}/pause`

**Description**: Pausa uma conversão em andamento.

**Response (200 OK)**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "paused",
  "message": "Conversion paused successfully"
}
```

### 8. Retomar Conversão

**Endpoint**: `POST /conversions/{id}/resume`

**Description**: Retoma uma conversão pausada.

**Response (200 OK)**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "running",
  "message": "Conversion resumed successfully"
}
```

### 9. Listar Resultados

**Endpoint**: `GET /conversions/{id}/results`

**Description**: Lista todos os resultados de uma conversão.

**Response (200 OK)**:
```json
{
  "conversion_id": "550e8400-e29b-41d4-a716-446655440000",
  "total_results": 10,
  "results": [
    {
      "id": "result-uuid-1",
      "file_id": "file-uuid-1",
      "file_name": "video1.mp4",
      "output_format": "full_text",
      "text_length": 1500,
      "quality_score": 0.95,
      "confidence": 0.92,
      "processing_time": 45,
      "created_at": "2026-07-16T01:05:00Z",
      "download_url": "/api/v1/results/result-uuid-1/download"
    }
  ]
}
```

### 10. Baixar Resultado Individual

**Endpoint**: `GET /results/{id}/download`

**Description**: Baixa o resultado de uma conversão individual.

**Response (200 OK)**:
- Content-Type: `text/plain` (para texto) ou `audio/mpeg` (para áudio)
- Content-Disposition: `attachment; filename="video1.txt"`

### 11. Baixar Todos os Resultados (ZIP)

**Endpoint**: `GET /conversions/{id}/download`

**Description**: Baixa todos os resultados de uma conversão em um arquivo ZIP.

**Query Parameters**:
- `format` (optional): Formato do arquivo (txt, zip - default: zip)

**Response (200 OK)**:
- Content-Type: `application/zip`
- Content-Disposition: `attachment; filename="conversion-550e8400.zip"`

### 12. WebSocket para Progresso em Tempo Real

**Endpoint**: `ws://localhost:8000/ws/conversions/{id}`

**Description**: WebSocket para receber atualizações de progresso em tempo real.

**Messages do Servidor**:
```json
{
  "type": "progress",
  "data": {
    "conversion_id": "550e8400-e29b-41d4-a716-446655440000",
    "overall_progress": 0.45,
    "current_file": {
      "id": "file-uuid-2",
      "name": "video2.mp4",
      "progress": 0.7,
      "current_step": "audio_extraction",
      "step_progress": 0.8
    },
    "stats": {
      "processed_files": 7,
      "successful_files": 6,
      "failed_files": 1,
      "estimated_time_remaining": 150
    }
  },
  "timestamp": "2026-07-16T01:03:00Z"
}
```

```json
{
  "type": "file_completed",
  "data": {
    "file_id": "file-uuid-2",
    "file_name": "video2.mp4",
    "result_id": "result-uuid-2",
    "processing_time": 30
  },
  "timestamp": "2026-07-16T01:03:30Z"
}
```

```json
{
  "type": "file_failed",
  "data": {
    "file_id": "file-uuid-3",
    "file_name": "corrupted.mp4",
    "error": "File is corrupted",
    "timestamp": "2026-07-16T01:04:00Z"
  }
}
```

```json
{
  "type": "conversion_completed",
  "data": {
    "conversion_id": "550e8400-e29b-41d4-a716-446655440000",
    "total_files": 15,
    "successful_files": 14,
    "failed_files": 1,
    "total_processing_time": 280,
    "download_url": "/api/v1/conversions/550e8400-e29b-41d4-a716-446655440000/download"
  },
  "timestamp": "2026-07-16T01:05:00Z"
}
```

## Error Codes

| HTTP Code | Error Type | Description |
|-----------|------------|-------------|
| 400 | Bad Request | Requisição inválida (parâmetros ausentes ou inválidos) |
| 404 | Not Found | Recurso não encontrado (conversão, arquivo, resultado) |
| 409 | Conflict | Estado inválido (ex: pausar conversão já concluída) |
| 422 | Unprocessable Entity | Entidade não processável (ex: arquivo não suportado) |
| 500 | Internal Server Error | Erro interno do servidor |

## Rate Limiting

Para v1, não há rate limiting (sistema local). Futuras versões podem adicionar:
- 100 requisições por minuto por IP
- 10 conversões simultâneas por usuário

## Versioning

API versionada via URL path (`/api/v1/`). Mudanças breaking incrementam a versão da API.

## CORS

Para desenvolvimento local, CORS habilitado para `http://localhost:3000` (frontend React).