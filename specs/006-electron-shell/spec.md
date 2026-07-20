# Feature Specification: Shell Electron Desktop

**Feature Branch**: `006-electron-shell`

**Created**: 2026-07-18

**Status**: Draft

**Input**: User description: "Empacotar o Conversor Universal como aplicativo desktop Windows com Electron: main/preload seguros, diálogo nativo de pasta, backend FastAPI só em localhost, carregar UI React."

**Related**: Prioridades de prontidão em [`specs/005-prontidao-producao/spec.md`](../005-prontidao-producao/spec.md).

## Clarifications

### Session 2026-07-18

- Q: Alvo desta feature? → A: Shell Electron mínimo shippável (MVP desktop), não assinatura de código completa.
- Q: Como o backend sobe? → A: Processo sidecar spawnado pelo main Electron, bind apenas em `127.0.0.1`.
- Q: Como escolher pastas? → A: `dialog.showOpenDialog` no main via IPC (não tkinter no Python).
- Q: Segurança do renderer? → A: `contextIsolation: true`, `nodeIntegration: false`, `sandbox: true`, CSP básica.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Abrir o app desktop (Priority: P1)

Como usuário Windows, quero abrir um app desktop que inicia a UI e o backend local automaticamente.

**Acceptance Scenarios**:

1. **Given** o app Electron iniciado, **When** a janela abre, **Then** a UI React carrega (dev: localhost:3000 ou build estático).
2. **Given** o app Electron iniciado, **When** o backend sobe, **Then** ele escuta apenas em `127.0.0.1` e responde `/health`.

### User Story 2 - Escolher pasta nativa (Priority: P1)

Como usuário, quero escolher pastas de entrada/saída pelo diálogo nativo do Windows.

**Acceptance Scenarios**:

1. **Given** a UI no renderer, **When** aciono “escolher pasta”, **Then** o main abre o diálogo nativo e devolve o caminho via IPC.
2. **Given** o usuário cancela o diálogo, **When** fecha sem selecionar, **Then** a UI recebe cancelamento sem erro.

### User Story 3 - Renderer isolado (Priority: P1)

Como usuário, quero que a UI não tenha acesso privilegiado ao sistema.

**Acceptance Scenarios**:

1. **Given** a janela do app, **When** inspeciono as webPreferences, **Then** contextIsolation está ativo, nodeIntegration desligado e sandbox habilitado.
2. **Given** o preload, **When** a UI usa a API exposta, **Then** só funções allowlisted (ex.: escolher pasta) estão disponíveis via `contextBridge`.

### User Story 4 - First-run e empacotamento (Priority: P2)

Como usuário, quero saber como obter FFmpeg/Whisper e gerar um instalador Windows básico.

**Acceptance Scenarios**:

1. **Given** first-run sem FFmpeg, **When** o app inicia, **Then** há mensagem/README/script claro de dependências.
2. **Given** config electron-builder, **When** rodo o build de empacotamento, **Then** gera artefato Windows (mesmo sem assinatura).

## Requirements *(mandatory)*

- **FR-001**: App Electron DEVE ter processo main + preload com `contextIsolation`, sem `nodeIntegration`, com `sandbox`.
- **FR-002**: IPC DEVE expor seleção de pasta via diálogo nativo do SO.
- **FR-003**: Main DEVE spawnar FastAPI/uvicorn apenas em `127.0.0.1`.
- **FR-004**: Main DEVE carregar o frontend React (URL de dev ou `frontend/build`).
- **FR-005**: CSP básica DEVE restringir o renderer a conteúdo local / localhost.
- **FR-006**: Documentação/script DEVE cobrir first-run FFmpeg + modelo Whisper `tiny`.
- **FR-007**: Configuração electron-builder básica DEVE existir para Windows.

## Success Criteria *(mandatory)*

- **SC-001**: Usuário inicia o app e vê a UI do Conversor Universal.
- **SC-002**: Backend não aceita conexão de outro host da LAN (só localhost).
- **SC-003**: Escolha de pasta usa diálogo nativo Windows via IPC.
- **SC-004**: Review rápido confirma isolamento do renderer (sem Node no renderer).

## Assumptions

- Backend e frontend existentes continuam a fonte de verdade da lógica de conversão.
- MVP pode rodar em modo desenvolvimento (`npm start` + Electron) antes do instalador assinado.
- Code signing e auto-update ficam para fase posterior (FR-016 da 005).

## Out of Scope

- Assinatura Authenticode / auto-update
- Reescrita da UI React
- Publicação em rede / SaaS
