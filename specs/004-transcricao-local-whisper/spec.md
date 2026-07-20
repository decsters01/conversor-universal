# Feature Specification: Transcrição Local Whisper

**Feature Branch**: `004-transcricao-local-whisper`

**Created**: 2026-07-18

**Status**: Draft

**Input**: User description: "Corrigir falha de transcrição (WinError 10060 / timeout de conexão). A conversão áudio→texto não deve depender de API online. Se for necessário baixar modelo, usar o menor possível (Hugging Face / internet) e rodar localmente."

## Clarifications

### Session 2026-07-18

- Q: Qual causa do erro? → A: Timeout de conexão (WinError 10060) ao chamar API online de reconhecimento de fala.
- Q: Qual modelo baixar? → A: O menor modelo Whisper disponível (`tiny`), suficiente para português brasileiro offline.
- Q: Internet após o download? → A: Após o modelo estar em cache local, a transcrição DEVE funcionar sem internet.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Transcrever áudio offline (Priority: P1)

Como usuário, quero converter vídeos/áudios para texto sem depender de serviço online, para que a conversão não falhe por timeout de rede.

**Why this priority**: Sem transcrição confiável, a conversão principal (vídeo/áudio → texto) fica inutilizável.

**Independent Test**: Converter um arquivo de áudio curto para texto com rede bloqueada (ou após o modelo já baixado) e obter um arquivo `.txt` com conteúdo.

**Acceptance Scenarios**:

1. **Given** um áudio/vídeo válido e o modelo Whisper `tiny` disponível localmente, **When** o usuário inicia conversão para texto, **Then** o sistema gera arquivo de texto em português brasileiro sem chamar API online.
2. **Given** o modelo ainda não está em cache, **When** a primeira conversão inicia, **Then** o sistema baixa automaticamente o modelo `tiny` e conclui a transcrição (ou informa falha clara se o download for impossível).
3. **Given** falha de rede durante tentativa de download do modelo, **When** a transcrição não pode iniciar, **Then** o sistema exibe erro claro em português indicando problema de download/rede, não um timeout genérico de API.

---

### User Story 2 - Mensagens de erro úteis (Priority: P2)

Como usuário, quero entender por que a transcrição falhou, para saber se preciso de internet só no primeiro download ou se há outro problema.

**Why this priority**: Reduz frustração e suporte; o erro atual (WinError 10060 truncado) é opaco.

**Independent Test**: Forçar falha de modelo ausente / download e verificar a mensagem na UI de progresso.

**Acceptance Scenarios**:

1. **Given** uma falha de transcrição, **When** o status da conversão atualiza, **Then** a lista de erros mostra mensagem legível (ex.: falha ao carregar modelo / falha ao transcrever), sem stack técnica truncada como única informação.

### Edge Cases

- Áudio sem fala compreensível → resultado com marcador ou texto vazio controlado, sem crash.
- Áudio muito longo → processa em chunks ou de uma vez sem estourar memória de forma silenciosa; falha com mensagem clara se impossível.
- Modelo corrompido no cache → mensagem pedindo limpeza/re-download, sem loop infinito.

## Requirements *(mandatory)*

- **FR-001**: Sistema DEVE transcrever áudio para texto usando motor local (Whisper), sem depender de API online em runtime após o modelo estar disponível.
- **FR-002**: Sistema DEVE usar por padrão o menor modelo Whisper (`tiny`) configurável via variável de ambiente.
- **FR-003**: Sistema DEVE usar idioma português brasileiro para transcrição.
- **FR-004**: Sistema DEVE baixar o modelo automaticamente na primeira necessidade, se ainda não estiver em cache.
- **FR-005**: Sistema DEVE reportar erros de transcrição/download com mensagens claras para a UI de progresso.
- **FR-006**: Conversão vídeo → texto DEVE continuar usando o mesmo motor de áudio (cadeia vídeo → áudio → texto).

## Success Criteria *(mandatory)*

- **SC-001**: Com modelo `tiny` em cache, conversão de áudio curto (≤30s) para texto conclui sem erro de conexão de rede.
- **SC-002**: 100% das falhas de transcrição exibem mensagem legível na UI (não apenas código WinError truncado).
- **SC-003**: Tamanho do modelo padrão baixado é o menor oficial Whisper (`tiny`, ~75 MB).

## Assumptions

- FFmpeg permanece disponível para extrair/converter áudio para formato aceito pelo Whisper.
- Há espaço em disco suficiente (~100 MB) para cache do modelo `tiny`.
- A primeira execução pode precisar de internet só para o download do modelo.
- Qualidade do `tiny` é aceitável para o MVP; modelos maiores podem ser configurados depois via env.
