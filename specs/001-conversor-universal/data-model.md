# Data Model: Conversor Universal

**Date**: 2026-07-16
**Feature**: Conversor Universal
**Status**: Complete

## Summary

Modelo de dados para o Conversor Universal, definindo entidades, atributos, relacionamentos e regras de validação. Modelo focado em representar arquivos, conversões e resultados de forma clara e testável.

## Entities

### 1. Arquivo (File)

Representa um arquivo no sistema de arquivos local.

**Atributos**:
- `id`: UUID - Identificador único do arquivo
- `nome`: str - Nome do arquivo com extensão (ex: "video.mp4")
- `caminho`: str - Caminho completo no sistema de arquivos (ex: "/home/user/videos/video.mp4")
- `tipo`: FileType - Tipo do arquivo (VIDEO, AUDIO, IMAGE, PDF, UNKNOWN)
- `extensao`: str - Extensão do arquivo (ex: ".mp4", ".pdf")
- `tamanho`: int - Tamanho do arquivo em bytes
- `status`: FileStatus - Status atual (PENDING, PROCESSING, COMPLETED, FAILED)
- `erro`: Optional[str] - Mensagem de erro se conversão falhou
- `metadata`: dict - Metadados extras (duração para vídeos/áudios, dimensões para imagens)
- `criado_em`: datetime - Timestamp de criação
- `atualizado_em`: datetime - Timestamp de última atualização

**Validações**:
- `nome` não pode estar vazio
- `caminho` deve ser um caminho válido no sistema de arquivos
- `tamanho` deve ser >= 0
- `extensao` deve corresponder ao tipo do arquivo
- Arquivo deve existir no caminho especificado

**Enumerações**:
```python
class FileType(str, Enum):
    VIDEO = "video"
    AUDIO = "audio"
    IMAGE = "image"
    PDF = "pdf"
    UNKNOWN = "unknown"

class FileStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
```

### 2. Conversão (Conversion)

Representa um job de conversão solicitado pelo usuário.

**Atributos**:
- `id`: UUID - Identificador único da conversão
- `pasta_origem`: Optional[str] - Caminho da pasta de origem (se usando pasta "input")
- `arquivos_selecionados`: Optional[List[str]] - Lista de caminhos de arquivos selecionados individualmente
- `pasta_destino`: str - Caminho da pasta de destino onde os resultados serão salvos
- `formato_saida`: OutputFormat - Formato de saída desejado
- `status`: ConversionStatus - Status da conversão
- `progresso`: float - Progresso geral (0.0 a 1.0)
- `arquivos`: List[File] - Lista de arquivos na conversão
- `total_arquivos`: int - Total de arquivos
- `arquivos_processados`: int - Quantidade de arquivos processados
- `arquivos_com_sucesso`: int - Quantidade de arquivos convertidos com sucesso
- `arquivos_com_erro`: int - Quantidade de arquivos com erro
- `inicio_em`: datetime - Timestamp de início
- `fim_em`: Optional[datetime] - Timestamp de conclusão
- `tempo_estimado`: Optional[int] - Tempo estimado restante em segundos
- `erros`: List[str] - Lista de erros encontrados

**Validações**:
- `pasta_origem` ou `arquivos_selecionados` deve estar preenchido (pelo menos um)
- `pasta_destino` deve existir ou o sistema deve ter permissão para criá-la
- `formato_saida` deve ser um valor válido da enumeração
- `progresso` deve estar entre 0.0 e 1.0
- `total_arquivos` deve ser >= 0
- `arquivos_processados` <= `total_arquivos`

**Enumerações**:
```python
class OutputFormat(str, Enum):
    FULL_TEXT = "full_text"  # Conversão completa para texto
    AUDIO_ONLY = "audio_only"  # Apenas vídeo para áudio
    OCR_ONLY = "ocr_only"  # Apenas OCR de imagens
    PDF_TEXT = "pdf_text"  # Apenas extração de PDF
    VIDEO_TO_TEXT = "video_to_text"  # Vídeo para texto (pipeline completo)
    IMAGE_TO_TEXT = "image_to_text"  # Imagem para texto (OCR)
    AUDIO_TO_TEXT = "audio_to_text"  # Áudio para texto (transcrição)

class ConversionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
```

### 3. Resultado (Result)

Representa o output de uma conversão de arquivo.

**Atributos**:
- `id`: UUID - Identificador único do resultado
- `arquivo_id`: UUID - ID do arquivo original
- `conversao_id`: UUID - ID da conversão
- `texto`: str - Texto convertido (pode ser vazio se conversão falhou)
- `formato`: OutputFormat - Formato do resultado
- `tamanho_texto`: int - Tamanho do texto em caracteres
- `qualidade`: float - Score de qualidade da conversão (0.0 a 1.0)
- `confianca`: float - Confiança da transcrição/OCR (0.0 a 1.0)
- `tempo_processamento`: int - Tempo de processamento em segundos
- `criado_em`: datetime - Timestamp de criação
- `caminho_saida`: Optional[str] - Caminho do arquivo de saída (se salvo em disco)

**Validações**:
- `texto` não pode estar vazio se conversão foi bem-sucedida
- `qualidade` deve estar entre 0.0 e 1.0
- `confianca` deve estar entre 0.0 e 1.0
- `tempo_processamento` deve ser >= 0

### 4. Pipeline

Representa uma cadeia de conversão com múltiplas etapas.

**Atributos**:
- `id`: UUID - Identificador único do pipeline
- `nome`: str - Nome do pipeline (ex: "video_to_text")
- `etapas`: List[PipelineStep] - Lista de etapas ordenadas
- `descricao`: str - Descrição do pipeline

**Etapas do Pipeline (PipelineStep)**:
- `id`: UUID - Identificador único da etapa
- `pipeline_id`: UUID - ID do pipeline
- `ordem`: int - Ordem de execução (1, 2, 3...)
- `tipo_entrada`: FileType - Tipo de arquivo de entrada
- `tipo_saida`: FileType - Tipo de arquivo de saída
- `conversor`: str - Nome do conversor a ser usado (ex: "FFmpegVideoConverter")
- `configuracoes`: dict - Configurações específicas da etapa

**Pipelines Predefinidos**:
1. **video_to_text**: VIDEO → AUDIO → TEXT
2. **image_to_text**: IMAGE → TEXT (OCR)
3. **audio_to_text**: AUDIO → TEXT (transcrição)
4. **pdf_to_text**: PDF → TEXT (extração)
5. **full_conversion**: Executa todos os pipelines apropriados baseado no tipo de arquivo

## Relationships

### Arquivo → Conversão
- Um arquivo pertence a uma conversão (N:1)
- Uma conversão tem múltiplos arquivos (1:N)

### Conversão → Resultado
- Uma conversão gera múltiplos resultados (1:N)
- Um resultado pertence a uma conversão (N:1)

### Arquivo → Resultado
- Um arquivo tem um resultado por conversão (1:1)
- Um resultado pertence a um arquivo (1:1)

### Pipeline → PipelineStep
- Um pipeline tem múltiplas etapas (1:N)
- Uma etapa pertence a um pipeline (N:1)

### PipelineStep → Conversor
- Uma etapa usa um conversor específico (N:1)
- Um conversor pode ser usado em múltiplas etapas (1:N)

## State Transitions

### FileStatus
```
PENDING → PROCESSING → COMPLETED
PENDING → PROCESSING → FAILED
```

### ConversionStatus
```
PENDING → RUNNING → COMPLETED
PENDING → RUNNING → FAILED
PENDING → RUNNING → CANCELLED
RUNNING → PAUSED → RUNNING
```

## Indexes

### Performance Indexes
- `File.caminho` - Índice único para busca por caminho
- `File.conversao_id` - Índice para busca por conversão
- `Conversion.status` - Índice para filtrar por status
- `Conversion.criado_em` - Índice para ordenação temporal
- `Result.arquivo_id` - Índice para busca por arquivo
- `Result.conversao_id` - Índice para busca por conversão

## Validation Rules Summary

### Business Rules
1. Arquivos duplicados na mesma conversão devem ser ignorados (mesmo caminho)
2. Arquivos protegidos por senha devem gerar erro específico
3. Vídeos sem áudio devem gerar erro na etapa de extração de áudio
4. Imagens sem texto legível devem gerar resultado com confiança baixa
5. PDFs criptografados sem senha devem ser rejeitados

### Data Integrity Rules
1. Todo arquivo DEVE pertencer a uma conversão
2. Todo resultado DEVE pertencer a um arquivo e uma conversão
3. Progresso DEVE ser atualizado atomicamente
4. Status DEVE seguir transições válidas
5. Timestamps DEVE estar em UTC

## Migration Strategy

Para v1, não há necessidade de migração de dados (sistema novo). Estrutura de arquivos:
- `{pasta_destino}/{conversion_id}/` - Pasta de saída por conversão (escolhida pelo usuário)
- `{pasta_destino}/{conversion_id}/{file_id}.txt` - Texto convertido
- `{pasta_destino}/{conversion_id}/{file_id}.mp3` - Áudio extraído (se aplicável)
- `{pasta_destino}/{conversion_id}/metadata.json` - Metadados da conversão