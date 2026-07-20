# Feature Specification: Seleção de Pasta com Busca Recursiva

**Feature Branch**: `002-selecao-pasta-recursiva`

**Created**: 2026-07-18

**Status**: Draft

**Input**: User description: "No ponto de seleção de pasta de entrada, o ideal é ter um botão 'Selecionar Pasta' onde o usuário escolhe literalmente a pasta. Dentro dessa pasta o sistema deve fazer busca recursiva em todas as subpastas para encontrar todos os arquivos suportados e converter."

## Clarifications

### Session 2026-07-18

- Q: A busca em subpastas é obrigatória ou opcional? → A: Obrigatória. Ao selecionar uma pasta, o sistema sempre varre recursivamente todas as pastas e subpastas.
- Q: Como o usuário escolhe a pasta? → A: Botão "Selecionar Pasta" abre o diálogo nativo do sistema operacional; o caminho continua visível e editável.
- Q: Arquivos não suportados em subpastas interrompem a validação? → A: Não. São ignorados; a pasta é válida se houver pelo menos um arquivo suportado em qualquer nível.

### Session 2026-07-18 (pasta de destino)

- Q: A pasta de saída também deve usar diálogo nativo? → A: Sim. Botão "Selecionar Pasta" no seletor de destino, com o mesmo diálogo nativo do SO.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Selecionar Pasta de Entrada (Priority: P1)

Como usuário, quero clicar em "Selecionar Pasta" e escolher uma pasta no diálogo do sistema, para não precisar digitar o caminho manualmente.

**Why this priority**: Remove atrito no fluxo principal e evita erros de digitação do caminho.

**Independent Test**: Clicar em "Selecionar Pasta", escolher uma pasta existente e verificar se o caminho aparece preenchido e a validação inicia.

**Acceptance Scenarios**:

1. **Given** a tela inicial no modo "Pasta", **When** o usuário clica em "Selecionar Pasta" e escolhe uma pasta válida, **Then** o caminho da pasta é exibido e o sistema valida a pasta automaticamente.
2. **Given** o diálogo de seleção aberto, **When** o usuário cancela, **Then** o caminho anterior permanece inalterado e nenhuma mensagem de erro é exibida.
3. **Given** o modo "Pasta", **When** o usuário digita o caminho manualmente e valida, **Then** o comportamento de validação e busca recursiva permanece o mesmo.

---

### User Story 2 - Busca Recursiva em Subpastas (Priority: P1)

Como usuário, quero que ao selecionar uma pasta o sistema encontre automaticamente todos os arquivos suportados em qualquer subpasta, para converter lotes organizados em pastas aninhadas.

**Why this priority**: Sem recursão, arquivos em subpastas seriam ignorados e a conversão ficaria incompleta.

**Independent Test**: Selecionar uma pasta com arquivos na raiz e em 2+ níveis de subpastas e verificar que todos os arquivos suportados entram na contagem.

**Acceptance Scenarios**:

1. **Given** uma pasta com arquivos suportados na raiz e em subpastas (`docs/a.pdf`, `media/video/clip.mp4`), **When** o usuário seleciona a pasta raiz, **Then** o sistema reporta todos os arquivos suportados encontrados em todos os níveis.
2. **Given** uma pasta com apenas arquivos não suportados em subpastas e nenhum suportado, **When** o usuário seleciona essa pasta, **Then** o sistema informa que não há arquivos suportados.
3. **Given** uma pasta com dezenas de subpastas, **When** a validação conclui, **Then** o usuário vê o total de arquivos suportados e o breakdown por tipo.

---

### User Story 3 - Feedback da Varredura (Priority: P2)

Como usuário, quero ver claramente que a pasta foi varrida de forma recursiva e quantos arquivos foram encontrados, para confiar que nada foi esquecido.

**Why this priority**: Transparência reduz dúvidas antes de iniciar a conversão.

**Independent Test**: Após selecionar pasta aninhada, verificar mensagem/resumo indicando busca em subpastas e totais.

**Acceptance Scenarios**:

1. **Given** uma pasta válida com arquivos em subpastas, **When** a validação termina, **Then** a interface mostra total de arquivos suportados e tipos, com indicação de que a busca inclui subpastas.

## Edge Cases

- Pasta sem permissão de leitura em alguma subpasta: continuar com o restante e reportar aviso quando possível.
- Atalhos/symlinks que apontam para fora da árvore: não seguir links que causem loop infinito; limitar a pastas reais sob a raiz selecionada.
- Pastas muito grandes (milhares de arquivos): a validação deve concluir e exibir totais, mesmo que demore alguns segundos.
- Usuário cancela o diálogo nativo: nenhuma alteração de estado.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Sistema DEVE exibir um botão rotulado "Selecionar Pasta" na área de pasta de entrada.
- **FR-002**: Sistema DEVE abrir o diálogo nativo do sistema operacional para escolha de pasta ao clicar nesse botão.
- **FR-003**: Sistema DEVE, após a seleção, preencher o caminho da pasta e validá-la automaticamente.
- **FR-004**: Sistema DEVE varrer recursivamente todas as subpastas da pasta selecionada ao validar e ao converter.
- **FR-005**: Sistema DEVE incluir na conversão todos os arquivos suportados encontrados em qualquer nível da árvore.
- **FR-006**: Sistema DEVE ignorar arquivos de formato não suportado sem falhar a validação.
- **FR-007**: Sistema DEVE continuar permitindo digitação manual do caminho da pasta.
- **FR-008**: Sistema DEVE informar ao usuário que a busca inclui subpastas.
- **FR-009**: Sistema DEVE exibir abaixo da seleção a lista completa dos arquivos suportados encontrados (nome, caminho relativo, tipo e tamanho).
- **FR-010**: Sistema DEVE exibir botão "Selecionar Pasta" na pasta de destino, abrindo o diálogo nativo do SO.

### Key Entities

- **Pasta de Entrada**: Pasta raiz escolhida pelo usuário; origem da varredura recursiva.
- **Arquivo Descoberto**: Arquivo suportado encontrado em qualquer profundidade sob a pasta de entrada.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Usuários selecionam uma pasta com diálogo nativo em no máximo 2 cliques a partir da tela inicial (modo Pasta).
- **SC-002**: Em uma pasta de teste com arquivos em 3 níveis de subpastas, 100% dos arquivos suportados são detectados na validação.
- **SC-003**: Cancelar o diálogo não altera o estado atual da seleção em 100% dos casos.
- **SC-004**: Usuários entendem que subpastas são incluídas (mensagem de ajuda visível na tela de seleção).

## Assumptions

- Aplicação roda localmente na mesma máquina do usuário (diálogo nativo acessível pelo backend local).
- Extensões suportadas permanecem as já definidas no Conversor Universal.
- A busca recursiva já existente no motor de arquivos continua sendo a fonte da verdade; esta feature garante UX de seleção e contrato explícito de recursão.
