# Feature Specification: Conversor Universal

**Feature Branch**: `001-conversor-universal`

**Created**: 2026-07-16

**Status**: Draft

**Input**: User description: "Criar software chamado Conversor Universal que lê todos os tipos de arquivo dentro de uma pasta e converte para texto. Suporta vídeos, áudios, imagens e PDFs. Conversão em cadeia quando necessário (vídeo → áudio → texto). Permite ao usuário escolher o formato de saída (ex: apenas vídeo para áudio). Frontend em TypeScript, backend em Python."

## Clarifications

### Session 2026-07-16

- Q: O sistema deve buscar arquivos recursivamente em subpastas ou apenas na pasta raiz? → A: O usuário terá duas opções de entrada: (1) Uma pasta "input" onde coloca todos os arquivos que deseja converter, ou (2) Seleção individual de arquivos dentro do próprio programa através de uma janela de seleção.
- Q: Como o sistema deve determinar o idioma para transcrição de áudio? → A: Sempre em português brasileiro. Não haverá opção de seleção de idioma.
- Q: Onde o sistema deve salvar os resultados da conversão? → A: O próprio usuário deve selecionar onde quer salvar os resultados.

### Session 2026-07-18

- Q: Ao escolher pasta de entrada, a busca deve incluir subpastas? → A: Sim, sempre recursiva. Ver feature `002-selecao-pasta-recursiva` (botão "Selecionar Pasta" + varredura em todas as subpastas).
- Q: Como o usuário escolhe a pasta? → A: Botão "Selecionar Pasta" abre diálogo nativo do SO; caminho permanece editável.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Converter Arquivos para Texto (Priority: P1)

Como usuário, quero poder adicionar arquivos para conversão de duas formas: (1) colocando arquivos em uma pasta "input" designada, ou (2) selecionando arquivos individualmente através de uma janela de seleção no programa. O sistema deve converter todos os arquivos adicionados para texto automaticamente.

**Why this priority**: Esta é a funcionalidade principal do sistema. Sem ela, o produto não entrega valor. Permite ao usuário processar arquivos de forma flexível, seja em lote (pasta) ou individualmente.

**Independent Test**: Pode ser testado adicionando arquivos via pasta "input" ou via seleção individual e verificando se todos os arquivos são convertidos para texto corretamente.

**Acceptance Scenarios**:

1. **Given** uma pasta "input" contendo 10 arquivos de diferentes tipos (3 vídeos, 2 áudios, 3 imagens, 2 PDFs), **When** o usuário inicia a conversão, **Then** o sistema converte todos os 10 arquivos para texto (transcrição de áudio sempre em português brasileiro) e exibe os resultados.

2. **Given** o usuário seleciona 5 arquivos individuais através da janela de seleção, **When** clica em "Converter", **Then** o sistema converte os 5 arquivos selecionados para texto.

3. **Given** uma pasta "input" vazia e nenhum arquivo selecionado, **When** o usuário tenta iniciar a conversão, **Then** o sistema exibe mensagem informativa de que não há arquivos para converter.

---

### User Story 2 - Selecionar Formato de Saída (Priority: P2)

Como usuário, quero poder escolher o formato de saída desejado antes da conversão. Por exemplo, quero converter vídeos apenas para áudio, sem transcrever para texto.

**Why this priority**: Dá flexibilidade ao usuário para diferentes necessidades. Alguns usuários querem apenas extrair áudio de vídeos, outros querem texto completo.

**Independent Test**: Pode ser testado selecionando uma pasta com vídeos e escolhendo "Apenas Áudio" como formato de saída, verificando se os arquivos de áudio são gerados sem transcrição.

**Acceptance Scenarios**:

1. **Given** uma pasta com vídeos, **When** o usuário seleciona "Vídeo → Áudio" como formato de saída, **Then** o sistema converte os vídeos para arquivos de áudio sem transcrever.

2. **Given** uma pasta com imagens, **When** o usuário seleciona "Imagem → Texto (OCR)" como formato de saída, **Then** o sistema extrai texto das imagens usando OCR.

3. **Given** uma pasta com arquivos mistos, **When** o usuário seleciona "Converter Tudo para Texto", **Then** o sistema usa o pipeline completo (vídeo→áudio→texto em português, imagem→texto, PDF→texto).

---

### User Story 3 - Visualizar Progresso em Tempo Real (Priority: P3)

Como usuário, quero ver o progresso da conversão em tempo real, sabendo qual arquivo está sendo processado e quantos faltam.

**Why this priority**: Melhora a experiência do usuário durante processamentos longos. Evita que o usuário pense que o sistema travou.

**Independent Test**: Pode ser testado iniciando uma conversão de múltiplos arquivos e verificando se a barra de progresso é atualizada corretamente.

**Acceptance Scenarios**:

1. **Given** uma conversão em andamento com 5 arquivos, **When** o segundo arquivo está sendo processado, **Then** o sistema exibe "Processando 2 de 5: arquivo2.mp4" com barra de progresso.

2. **Given** uma conversão em andamento, **When** um arquivo falha na conversão, **Then** o sistema exibe erro específico para aquele arquivo e continua com os próximos.

---

### User Story 4 - Baixar Resultados (Priority: P4)

Como usuário, quero poder selecionar onde salvar os resultados e baixá-los em formato organizado (texto individual por arquivo ou arquivo único consolidado).

**Why this priority**: Permite ao usuário utilizar os resultados fora do sistema. Essencial para produtividade.

**Independent Test**: Pode ser testado após uma conversão concluída, verificando se os botões de download funcionam e os arquivos estão corretos no local selecionado.

**Acceptance Scenarios**:

1. **Given** uma conversão concluída com 3 arquivos, **When** o usuário seleciona uma pasta de destino e clica em "Baixar Tudo", **Then** o sistema gera um arquivo ZIP com todos os textos organizados na pasta selecionada.

2. **Given** uma conversão concluída, **When** o usuário clica em um arquivo específico e seleciona onde salvar, **Then** o sistema salva o texto daquele arquivo no local escolhido.

3. **Given** uma conversão concluída, **When** o usuário não seleciona uma pasta de destino, **Then** o sistema exibe mensagem solicitando que selecione onde salvar.

---

### Edge Cases

- O que acontece quando um arquivo está corrompido e não pode ser convertido?
- Como o sistema lida com arquivos protegidos por senha (PDFs, vídeos)?
- O que acontece quando a pasta contém arquivos de formato não suportado?
- Como o sistema lida com arquivos muito grandes (>1GB)?
- O que acontece quando o disco está cheio durante a conversão?
- Como o sistema lida com vídeos sem áudio?
- O que acontece quando imagens não contêm texto legível?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Sistema DEVE permitir ao usuário adicionar arquivos de duas formas: (1) pasta "input" designada onde o usuário coloca os arquivos, ou (2) seleção individual de arquivos através de janela de seleção.
- **FR-002**: Sistema DEVE detectar automaticamente todos os tipos de arquivo suportados nos arquivos adicionados (pasta ou seleção individual).
- **FR-003**: Sistema DEVE converter vídeos para áudio usando FFmpeg quando necessário.
- **FR-004**: Sistema DEVE transcrever áudio para texto usando SpeechRecognition ou Whisper, sempre em português brasileiro.
- **FR-005**: Sistema DEVE extrair texto de imagens usando OCR (Tesseract ou EasyOCR).
- **FR-006**: Sistema DEVE extrair texto de PDFs usando PyPDF2 ou pdfplumber.
- **FR-007**: Sistema DEVE permitir ao usuário escolher o formato de saída (texto completo, apenas áudio, apenas OCR, etc.).
- **FR-008**: Sistema DEVE exibir progresso em tempo real durante a conversão.
- **FR-009**: Sistema DEVE permitir download dos resultados em formato TXT ou ZIP.
- **FR-016**: Sistema DEVE permitir ao usuário selecionar a pasta de destino onde os resultados serão salvos.
- **FR-010**: Sistema DEVE tratar erros de conversão individualmente, sem interromper o processamento dos demais arquivos.
- **FR-011**: Sistema DEVE suportar os seguintes formatos de vídeo: MP4, AVI, MKV, MOV, WMV.
- **FR-012**: Sistema DEVE suportar os seguintes formatos de áudio: MP3, WAV, FLAC, AAC, OGG.
- **FR-013**: Sistema DEVE suportar os seguintes formatos de imagem: JPG, PNG, GIF, BMP, WEBP, TIFF.
- **FR-014**: Sistema DEVE suportar PDFs com texto digital e digitalizados (via OCR).
- **FR-015**: Sistema DEVE validar arquivos antes da conversão (tamanho, formato, integridade).

### Key Entities

- **Arquivo**: Representa um arquivo no sistema de arquivos. Atributos: nome, caminho, tipo, tamanho, status de conversão.
- **Conversão**: Representa um job de conversão. Atributos: ID, pasta de origem, formato de saída, status, progresso, lista de arquivos.
- **Resultado**: Representa o output de uma conversão. Atributos: arquivo original, texto convertido, formato, timestamp.
- **Pipeline**: Representa uma cadeia de conversão. Atributos: etapas (vídeo→áudio→texto), configurações de cada etapa.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Usuários podem converter uma pasta com 10 arquivos de mistos em menos de 5 minutos.
- **SC-002**: Sistema suporta conversão de até 100 arquivos simultaneamente sem degradação de performance.
- **SC-003**: Taxa de sucesso na conversão de arquivos válidos é de pelo menos 95%.
- **SC-004**: Usuários podem completar a conversão completa (selecionar pasta → escolher formato → baixar resultados) em menos de 3 cliques.
- **SC-005**: Transcrição de áudio tem precisão mínima de 90% para áudios claros em português brasileiro.
- **SC-006**: OCR de imagens com texto legível tem precisão mínima de 95%.
- **SC-007**: Sistema processa vídeos de até 1GB sem erro de memória.
- **SC-008**: Interface exibe progresso atualizado a cada 2 segundos durante conversão.

## Assumptions

- Usuários têm FFmpeg instalado no sistema ou o sistema pode instalá-lo automaticamente.
- Áudios para transcrição estão em português brasileiro (idioma fixo, sem opção de seleção).
- Imagens para OCR contêm texto legível (não manuscrito ilegível).
- PDFs não são protegidos por senha ou o usuário fornece a senha.
- Sistema opera em ambiente local (não cloud) com acesso ao sistema de arquivos.
- Usuários têm permissão de leitura na pasta selecionada e escrita na pasta de destino.
- Internet pode ser necessária para download de modelos de OCR e transcrição.
- Sistema não processa vídeos com DRM (proteção de cópia digital).