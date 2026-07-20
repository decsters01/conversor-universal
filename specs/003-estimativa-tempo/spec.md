# Feature Specification: Estimativa de Tempo da Conversão

**Feature Branch**: `003-estimativa-tempo`

**Created**: 2026-07-18

**Status**: Draft

**Input**: User description: "Não tem estimativa de tempo no progresso da conversão."

## Clarifications

### Session 2026-07-18

- Q: Como calcular a estimativa? → A: Com base no tempo médio por arquivo já processado × arquivos restantes.
- Q: O que mostrar antes do primeiro arquivo terminar? → A: "Calculando estimativa…" até haver pelo menos 1 arquivo processado.
- Q: Pausar zera a estimativa? → A: Não; ao retomar, recalcula com o tempo decorrido efetivo de processamento.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ver tempo restante (Priority: P1)

Como usuário, quero ver uma estimativa de tempo restante durante a conversão, para saber quanto falta.

**Acceptance Scenarios**:

1. **Given** uma conversão em execução com pelo menos 1 arquivo processado, **When** o progresso atualiza, **Then** a interface exibe tempo restante legível (ex.: "2m 30s restantes").
2. **Given** uma conversão recém-iniciada sem arquivos processados, **When** a tela de progresso aparece, **Then** exibe "Calculando estimativa…".
3. **Given** uma conversão concluída, **When** o status muda para concluído, **Then** a estimativa deixa de ser exibida.

## Requirements *(mandatory)*

- **FR-001**: Sistema DEVE calcular tempo restante com média dos arquivos já processados.
- **FR-002**: Sistema DEVE exibir a estimativa na tela de progresso em português.
- **FR-003**: Sistema DEVE atualizar a estimativa a cada atualização de progresso (pelo menos a cada 2 segundos).
- **FR-004**: Sistema DEVE mostrar estado "Calculando estimativa…" até o primeiro arquivo terminar.

## Success Criteria *(mandatory)*

- **SC-001**: Após o 1º arquivo, o usuário vê ETA em menos de 2 segundos.
- **SC-002**: Em lotes ≥5 arquivos, a estimativa fica visível durante ≥90% do tempo de execução após o 1º arquivo.

## Assumptions

- Tempo por arquivo varia; a estimativa é aproximada, não exata.
