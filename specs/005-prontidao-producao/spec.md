# Feature Specification: Prontidão para Produção (Desktop Electron)

**Feature Branch**: `005-prontidao-producao`

**Created**: 2026-07-18

**Status**: Draft

**Input**: User description: "Fazer um review completo do que falta para colocar o Conversor Universal em produção."

**Source**: Review termo-nuclear [thermo-nuclear-code-quality-review](3cc134f3-2a4d-4119-8870-1d99f2eae937) em 2026-07-18; recalibragem Electron em 2026-07-18.

## Clarifications

### Session 2026-07-18

- Q: O sistema está pronto para produção? → A: Não para exposição em rede/SaaS. Funciona como ferramenta local/dev; exposição em rede é insegura e operacionalmente frágil.
- Q: Escopo desta feature (inicial)? → A: Fechar blockers P0/P1 do review (segurança de rede, jobs controláveis, persistência, Docker/config, bugs ZIP/WS) — **superseded** pela sessão de recalibragem abaixo quanto a prioridade de rede/Docker.

### Session 2026-07-18 (recalibragem Electron)

- Q: Qual é o alvo de “produção” deste produto? → A: **Aplicativo desktop Windows empacotado com Electron** (um usuário, backend em localhost). Não é SaaS nem API pública em rede.
- Q: Auth JWT / API key na internet e Docker de produção em rede ainda são P0? → A: **Não.** Rebaixados: com backend escutando só `127.0.0.1` e sem exposição pública, auth de rede e stack Docker/nginx deixam de ser blockers de ship desktop. Podem permanecer como requisitos futuros / fora do caminho crítico.
- Q: Como o usuário escolhe pastas no desktop? → A: Diálogo nativo do SO via **processo principal Electron (IPC)** — não diálogo tkinter/Python no servidor.
- Q: O que continua bloqueando um ship Electron sério? → A: Bugs de produto (cancel/pause reais, ZIP de download correto, limpeza ou correção de WebSocket) + hardening Electron (isolamento de contexto, sandbox, backend localhost-only, CSP) + operação desktop (limites/temps Whisper, FFmpeg/Whisper no first-run ou empacotados).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - App desktop local seguro (Priority: P1)

Como usuário do Conversor Universal no Windows, quero um app desktop que conversa só com um backend local na minha máquina, para converter pastas sem expor o host na rede.

**Acceptance Scenarios**:

1. **Given** o app desktop em execução, **When** o backend de conversão sobe, **Then** ele aceita conexões apenas em localhost (não escuta em todas as interfaces).
2. **Given** o usuário precisa escolher uma pasta de origem/destino, **When** aciona “escolher pasta”, **Then** abre o diálogo nativo do Windows via shell do desktop (não depende de UI do servidor remoto).
3. **Given** o renderer da UI, **When** o app está em modo release, **Then** o processo de UI não tem acesso direto a APIs privilegiadas do sistema (isolamento de contexto / sem integração Node no renderer).

### User Story 2 - Controle real de jobs (Priority: P1)

Como usuário, quero cancelar/pausar conversões de verdade, ou não ver esses controles se não funcionam.

**Acceptance Scenarios**:

1. **Given** uma conversão em andamento, **When** o usuário cancela, **Then** o processamento para e nenhum arquivo novo é gerado após o cancelamento.
2. **Given** download de todos os resultados, **When** a conversão tem resultados válidos, **Then** o ZIP contém os arquivos (não vazio).
3. **Given** progresso por WebSocket desalinhado ou morto, **When** o app acompanha a conversão, **Then** o progresso continua confiável via polling, ou o canal WS é removido/corrigido até funcionar.

### User Story 3 - Operação estável no desktop (Priority: P2)

Como usuário desktop, quero limites de concorrência, temps seguros e limpeza ao fechar, para conversões pesadas (Whisper/FFmpeg) não corromperem a máquina nem o histórico da sessão.

**Acceptance Scenarios**:

1. **Given** N conversões simultâneas acima do limite configurado, **When** novas chegam, **Then** entram em fila ou são rejeitadas com mensagem clara.
2. **Given** duas conversões Whisper em paralelo, **When** ambas usam arquivos temporários, **Then** cada uma usa identificadores únicos (sem colisão).
3. **Given** o usuário fecha o app, **When** havia temps/ZIPs de sessão, **Then** o cleanup remove artefatos temporários da sessão (ou agenda remoção segura).

### User Story 4 - Rede/SaaS e Docker (Priority: P3 — adiado)

Como operador de API em rede, quero auth, allowlist e Docker de produção — **fora do caminho crítico** enquanto o alvo for Electron local.

**Acceptance Scenarios** (não bloqueiam ship desktop):

1. **Given** decisão futura de publicar a API em rede, **When** o escopo for reativado, **Then** auth, allowlist de paths, secrets e Docker prod voltam a ser requisitos obrigatórios.
2. **Given** alvo atual Electron, **When** se avalia prontidão, **Then** ausência de JWT/Docker rede **não** impede o veredito de MVP desktop.

### Edge Cases

- Job cancelado no meio do Whisper/FFmpeg → processos filhos terminam.
- WebSocket indisponível → polling continua funcionando (ou WS é removido até estar correto).
- Tentativa de bind do backend em `0.0.0.0` no app desktop → falha ou é forçado para localhost.
- First-run sem FFmpeg/modelo Whisper → UX clara de download/instalação ou mensagem de dependência faltando.
- Histórico só em memória → aceitável para sessão única; persistência local (SQLite/arquivo) é melhoria P2, não blocker de MVP se documentado.

## Requirements *(mandatory)*

### P0 — Bloqueadores (ship Electron)

- **FR-001**: Cancelamento DEVE interromper o pipeline em execução (ou controles devem ser removidos da UI).
- **FR-002**: Download ZIP DEVE incluir os resultados reais da conversão.
- **FR-003**: URL e envio de progresso WebSocket DEVEM estar alinhados, ou WS removido/limpo até funcionar (polling permanece confiável).
- **FR-004**: Backend do app DEVE escutar apenas em localhost (`127.0.0.1`), nunca em todas as interfaces no modo desktop.
- **FR-005**: Escolha de pasta DEVE usar diálogo nativo do SO via IPC do processo principal do desktop (não diálogo tkinter/servidor).
- **FR-006**: Shell desktop DEVE endurecer o renderer: isolamento de contexto ativo, sem Node no renderer, sandbox habilitado quando suportado; CSP básica no UI.
- **FR-007**: Temps Whisper DEVEM usar identificadores únicos sob concorrência.
- **FR-008**: Concorrência DEVE respeitar limite configurável para conversões pesadas (`MAX_CONCURRENT_*` ou equivalente documentado).

### P1 — Operação desktop

- **FR-009**: Cleanup de temp/ZIP DEVE ocorrer ao fechar o app e/ou por agendamento de sessão.
- **FR-010**: First-run DEVE garantir FFmpeg e modelo Whisper `tiny` (empacotados ou download com UX clara).
- **FR-011**: Variáveis de `.env.example` documentadas DEVEM ser realmente lidas pelo código (ou removidas da docs).
- **FR-012**: Histórico de conversões DEVE persistir além do processo (SQLite/arquivo local) **ou** a UI DEVE deixar explícito que o histórico é só da sessão.
- **FR-013**: CI mínima DEVE rodar testes backend + build frontend (e, quando existir, smoke do shell desktop).

### P2 — Qualidade / endurecimento adicional

- **FR-014**: Formatos de saída DEVEM usar mapa canônico (sem ramos duplicados / tipo PDF-como-texto).
- **FR-015**: Métricas básicas de saúde/jobs DEVEM existir (pelo menos no backend local).
- **FR-016**: Distribuição séria Windows DEVE considerar assinatura de código e auto-update (pode ser fase posterior ao MVP).

### P3 — Adiado (rede / SaaS / Docker) — não bloqueia desktop

- **FR-017**: Autenticar rotas de API e WebSocket antes de processar (**quando** a API for exposta além de localhost).
- **FR-018**: Restringir leitura/escrita a roots configurados / allowlist (**quando** exposto em rede; no desktop, sanitização de paths ainda é desejável).
- **FR-019**: Docs OpenAPI DEVEM estar fechados ou protegidos em builds de release se houver risco de superfície; em localhost o risco é baixo.
- **FR-020**: Secrets padrão DEVEM ser rejeitados em perfil de servidor/produção rede.
- **FR-021**: Docker de produção NÃO DEVE usar bind mount de código fonte; healthchecks DEVEM usar binários presentes na imagem — **fora do caminho de produção Electron** (instalador `.exe`/`.msi` + sidecar Python).

## Success Criteria *(mandatory)*

- **SC-001**: Cancelar uma conversão para o trabalho em ≤5s (ou UI não oferece cancel).
- **SC-002**: ZIP de resultados com ≥1 arquivo convertidos contém ≥1 entry válida.
- **SC-003**: Backend do app desktop não aceita conexão de outro host da rede local (apenas localhost).
- **SC-004**: Usuário escolhe pasta pelo diálogo nativo do Windows a partir do app (sem depender de browse remoto do servidor).
- **SC-005**: Duas conversões Whisper concorrentes não corrompem temps uma da outra.
- **SC-006**: Review de segurança do shell desktop não encontra Node no renderer nem backend em `0.0.0.0` no modo app.
- **SC-007** (adiado / não bloqueante): Auth + allowlist + Docker prod verdes — aplicável só se o alvo voltar a ser API em rede.

## Assumptions

- “Produção” = **aplicativo Electron desktop Windows** (1 usuário, backend localhost), não API/SaaS em rede pública.
- Shell Electron completo (main/preload/IPC + spawn FastAPI) pode ser detalhado em feature SpecKit separada (`006-electron-shell`); esta `005` redefine prioridades e blockers de prontidão sob o alvo desktop.
- Whisper continua local (`tiny` default) com limites de CPU/RAM.
- Persistência inicial pode ser SQLite local; fila pode ser in-process com semáforo.
- Auth JWT, allowlist rígida de servidor e Docker/nginx permanecem válidos para um futuro alvo rede, mas **não** definem o veredito de ship do MVP desktop.

## Out of Scope (esta feature)

- Rebranding de UI
- Modelos Whisper maiores que `tiny`/`base`
- Multi-tenant SaaS completo
- Publicação da API em rede pública como caminho de produção atual
- Implementação completa do shell Electron (pode ser feature `006`) — aqui só os requisitos de prontidão e prioridades
