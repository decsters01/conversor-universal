# Feature Specification: Instalador Self-Contained Windows

**Feature Branch**: `007-installer-self-contained`

**Created**: 2026-07-18

**Status**: Draft

**Input**: User description: "Colocar tudo no instalador Electron self-contained: Python, FFmpeg, Whisper tiny, frontend build e backend, sem depender de npm start / Python do sistema / FFmpeg no PATH em produção."

**Related**: Shell Electron em [`specs/006-electron-shell/`](../006-electron-shell/); prontidão em [`specs/005-prontidao-producao/`](../005-prontidao-producao/).

## Clarifications

### Session 2026-07-18 (decisões fechadas)

- Produção = instalador Windows NSIS que inclui o runtime necessário (não só o shell Electron).
- Python: embutido (embeddable + deps) via `extraResources` — não usar Python do sistema em prod.
- FFmpeg: essentials embutido em `resources/ffmpeg`.
- Whisper: modelo `tiny` pré-baixado no build e incluído no pacote.
- Frontend: build React estático embutido (sem `npm start` em produção).
- Backend: spawn pelo Electron main apontando para Python/FFmpeg empacotados, host `127.0.0.1`.
- Fora do pacote: `.rdp`, `.ex5`, vídeos de teste, `node_modules` desnecessários do monorepo, secrets.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Instalar e abrir sem setup manual (Priority: P1)

Como usuário Windows, quero instalar o Conversor Universal com um instalador e abrir o app sem instalar Python, FFmpeg, Node nem baixar modelos manualmente.

**Why this priority**: É o valor central do self-contained; sem isso o “instalador” ainda exige first-run técnico.

**Independent Test**: Em máquina limpa (sem Python/FFmpeg no PATH), instalar o `.exe` NSIS, abrir o app e ver a UI + `/health` do backend.

**Acceptance Scenarios**:

1. **Given** um PC Windows sem Python/FFmpeg instalados, **When** o usuário roda o Setup NSIS e inicia o app, **Then** a janela abre e o backend responde em localhost.
2. **Given** o app instalado, **When** o usuário inicia a primeira conversão de áudio/vídeo, **Then** a transcrição Whisper `tiny` funciona offline (modelo já no pacote).

---

### User Story 2 - Converter mídia com FFmpeg embutido (Priority: P1)

Como usuário, quero converter vídeo/áudio sem precisar configurar FFmpeg no PATH do Windows.

**Why this priority**: FFmpeg é dependência crítica do pipeline; falha silenciosa ou mensagem de “instale FFmpeg” quebra a promessa do instalador.

**Independent Test**: Converter um MP4 curto no app instalado e obter saída esperada sem FFmpeg no PATH do sistema.

**Acceptance Scenarios**:

1. **Given** FFmpeg ausente do PATH do sistema, **When** o usuário converte um vídeo, **Then** o app usa o FFmpeg empacotado e conclui com sucesso.
2. **Given** o FFmpeg empacotado corrompido/ausente, **When** o app inicia ou tenta converter, **Then** o usuário vê mensagem clara de falha (sem crash opaco).

---

### User Story 3 - UI pronta sem servidor de desenvolvimento (Priority: P1)

Como usuário, quero ver a interface do Conversor Universal ao abrir o app instalado, sem precisar rodar `npm start`.

**Why this priority**: Produção desktop não pode depender do CRA em modo dev.

**Independent Test**: Abrir o app a partir do atalho do instalador com rede desligada (exceto localhost interno) e ver a Home do Conversor.

**Acceptance Scenarios**:

1. **Given** o app instalado, **When** o usuário abre pelo atalho, **Then** a UI React (build de produção) carrega sem porta 3000 de desenvolvimento.
2. **Given** o build frontend ausente no pacote, **When** o app inicia, **Then** exibe erro acionável (não tela em branco indefinida).

---

### User Story 4 - Instalação e desinstalação limpas (Priority: P2)

Como usuário, quero escolher pasta de instalação e remover o app pelo desinstalador do Windows sem deixar segredos ou lixo óbvio de desenvolvimento.

**Why this priority**: Experiência Windows esperada; reduz risco de vazamento de artefatos sensíveis.

**Independent Test**: Instalar com pasta customizada, usar o app, desinstalar via “Aplicativos” e verificar remoção dos binários principais.

**Acceptance Scenarios**:

1. **Given** o Setup NSIS, **When** o usuário escolhe diretório de instalação, **Then** os arquivos vão para esse local e o atalho aponta corretamente.
2. **Given** o app desinstalado, **When** o usuário verifica a pasta de instalação, **Then** os binários do app foram removidos (dados de usuário em pastas de dados podem permanecer documentados).

## Edge Cases

- Disco com pouco espaço: instalador ou first-launch deve falhar com mensagem clara antes de estado inconsistente.
- Antivírus bloqueando spawn do Python/FFmpeg empacotados: mensagem orientando exclusão/permissão, sem silêncio.
- Porta 8000 ocupada: falha explícita ou estratégia documentada (porta fixa 8000 nesta feature; mudança de porta fica fora de escopo).
- Upgrade de versão: instalador NSIS sobrescreve recursos empacotados; cache de usuário não deve quebrar o modelo Whisper bundled.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O artefato de produção DEVE ser um instalador Windows NSIS gerado pelo electron-builder.
- **FR-002**: O pacote instalado DEVE incluir runtime Python embutido com dependências do backend (não depender do Python do sistema em produção).
- **FR-003**: O pacote instalado DEVE incluir FFmpeg essentials em local conhecido relativo ao app.
- **FR-004**: O pacote instalado DEVE incluir o modelo Whisper `tiny` pré-obtido no build (uso offline na primeira conversão).
- **FR-005**: O pacote instalado DEVE incluir o build de produção do frontend React.
- **FR-006**: O processo main do Electron DEVE spawnar o backend usando o Python empacotado, com host `127.0.0.1`.
- **FR-007**: O backend empacotado DEVE usar o FFmpeg empacotado (PATH ou variável dedicada apontando para `resources/ffmpeg`).
- **FR-008**: Em produção empacotada, a UI DEVE carregar o frontend estático embutido (não `npm start` / porta 3000 de desenvolvimento).
- **FR-009**: O pacote NÃO DEVE incluir arquivos `.rdp`, `.ex5`, vídeos de teste, secrets (`.env` com segredos) nem `node_modules` do monorepo além do necessário ao app Electron.
- **FR-010**: O usuário DEVE conseguir instalar, abrir e realizar uma conversão básica (ex.: áudio→texto ou vídeo→texto) sem passos manuais de first-run PowerShell.

### Key Entities

- **Pacote de distribuição**: instalador NSIS e conteúdo em `resources/` (Python, FFmpeg, Whisper, backend, frontend).
- **Runtime embutido**: interpretador Python + site-packages usados só pelo app.
- **Recurso nativo**: FFmpeg essentials e modelo Whisper `tiny`.

## Success Criteria *(mandatory)*

- **SC-001**: Em máquina limpa Windows 10/11, após instalar o Setup, o usuário abre o app e vê a interface em menos de 30 segundos no hardware de referência do projeto (SSD, 8 GB+ RAM).
- **SC-002**: Em máquina limpa sem Python/FFmpeg no PATH, uma conversão de arquivo de áudio curto (< 1 min) completa com sucesso usando apenas recursos empacotados.
- **SC-003**: 100% das dependências de runtime listadas nesta feature (Python app, FFmpeg, Whisper tiny, UI) estão presentes após a instalação (verificáveis por smoke checklist).
- **SC-004**: O instalador não contém os artefatos excluídos (`.rdp`, `.ex5`, vídeos de teste, secrets) — validação por inspeção do conteúdo empacotado.
- **SC-005**: O backend do app instalado não aceita conexões de outros hosts da LAN (apenas localhost).

## Assumptions

- Assinatura de código (Authenticode) permanece fora de escopo nesta feature (como na 006); o instalador é gerável e usável com avisos do SmartScreen.
- Modelo padrão continua `tiny`; outros tamanhos Whisper não entram no instalador.
- Alvo único: Windows x64.
- EasyOCR/modelos OCR pesados: se não forem estritamente necessários ao smoke P1, podem ficar como download sob demanda documentado — o obrigatório do instalador é Whisper `tiny` + FFmpeg + Python/deps do `requirements.txt` atuais.
- Desenvolvimento local (`npm start` + venv do repo) continua válido; esta feature redefine apenas o caminho de **produção** via instalador.

## Out of Scope

- Assinatura digital / notarização.
- Instaladores macOS/Linux.
- Auto-update (Squirrel/electron-updater).
- Empacotar o monorepo inteiro ou ferramentas de desenvolvimento.
- Pré-instalar todos os modelos OCR possíveis.

## Dependencies

- Feature 006 (shell Electron) como base.
- Backend FastAPI + `faster-whisper` + pipeline FFmpeg existentes.
- Frontend React com build de produção utilizável via `file://` ou equivalente local.
