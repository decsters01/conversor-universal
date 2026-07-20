# -*- coding: utf-8 -*-
"""Localize skill frontmatter name+description to Portuguese (UI picker)."""
from __future__ import annotations

import json
import re
from pathlib import Path

# folder -> (nome_pt_kebab_or_None_to_keep, descricao_pt)
# SpecKit: keep English name (slash commands /speckit-*)
TRANSLATIONS: dict[str, tuple[str | None, str]] = {
    # Debug / qualidade
    "systematic-debugging": (
        "debug-sistematico",
        "Debug Sistemático — Use ao encontrar bug, falha de teste ou comportamento inesperado, ANTES de propor correções. Investigação de causa raiz em 4 fases.",
    ),
    "parallel-debugging": (
        "debug-paralelo",
        "Debug Paralelo — Use em bugs complexos com várias causas possíveis. Investigação em paralelo com hipóteses concorrentes e arbitragem por evidência.",
    ),
    "agent-introspection-debugging": (
        "debug-introspeccao-agente",
        "Debug do Agente — Use quando o próprio agente falha: loop de tools, sem progresso, contexto estourado ou deriva da tarefa.",
    ),
    "verification-loop": (
        "loop-de-verificacao",
        "Loop de Verificação — Use DEPOIS de um fix ou feature: build, types, lint, testes e cobertura para confirmar qualidade.",
    ),
    "tdd-workflow": (
        "fluxo-tdd",
        "Fluxo TDD — Use ao escrever ou alterar código com testes: red → green → refactor, cobertura alta.",
    ),
    "ai-regression-testing": (
        "testes-regressao-ia",
        "Testes de Regressão com IA — Estratégias para detectar regressões em sistemas com componentes de IA/LLM.",
    ),
    "eval-harness": (
        "harness-de-avaliacao",
        "Harness de Avaliação — Framework formal para avaliar qualidade de saídas de modelos/agentes.",
    ),
    "e2e-testing": (
        "testes-e2e",
        "Testes E2E — Padrões Playwright para fluxos críticos de ponta a ponta na web.",
    ),
    "windows-desktop-e2e": (
        "testes-e2e-desktop-windows",
        "E2E Desktop Windows — Testes de apps nativos Windows (WPF/WinForms/Qt) com pywinauto/UIA. Não use para Electron.",
    ),
    "production-audit": (
        "auditoria-producao",
        "Auditoria de Produção — Auditoria local baseada em evidências de prontidão para produção.",
    ),
    "plankton-code-quality": (
        "qualidade-codigo-plankton",
        "Qualidade Plankton — Formatação/lint automático a cada edição via hooks, com correção assistida.",
    ),
    "error-handling": (
        "tratamento-de-erros",
        "Tratamento de Erros — Padrões robustos de error handling em APIs e aplicações.",
    ),
    "coding-standards": (
        "padroes-de-codigo",
        "Padrões de Código — Baseline de padrões e estilo entre projetos.",
    ),
    # SpecKit — MANTER name (comandos /speckit-*)
    "speckit-constitution": (
        None,
        "Speckit Constituição — Criar/atualizar princípios e diretrizes do projeto (constitution).",
    ),
    "speckit-specify": (
        None,
        "Speckit Especificar — Criar ou atualizar a especificação da feature a partir de descrição em linguagem natural.",
    ),
    "speckit-clarify": (
        None,
        "Speckit Esclarecer — Identificar e esclarecer ambiguidades da spec antes do planejamento.",
    ),
    "speckit-plan": (
        None,
        "Speckit Plano — Gerar o plano técnico de implementação a partir da spec.",
    ),
    "speckit-tasks": (
        None,
        "Speckit Tarefas — Gerar lista acionável e dependente de tarefas a partir do plano.",
    ),
    "speckit-implement": (
        None,
        "Speckit Implementar — Executar as tarefas e construir a feature conforme o plano.",
    ),
    "speckit-analyze": (
        None,
        "Speckit Analisar — Análise não destrutiva de consistência entre spec, plan e tasks.",
    ),
    "speckit-checklist": (
        None,
        "Speckit Checklist — Gerar checklist de qualidade sob demanda para a feature.",
    ),
    "speckit-taskstoissues": (
        None,
        "Speckit Tasks→Issues — Converter tasks.md em issues do GitHub.",
    ),
    "speckit-agent-context-update": (
        None,
        "Speckit Atualizar Contexto — Atualizar o contexto gerenciado do agente Spec Kit.",
    ),
    "speckit-converge": (
        None,
        "Speckit Convergir — Avaliar o código vs spec/plan/tasks e acrescentar tarefas restantes em tasks.md.",
    ),
    # Meta skills
    "skill-scout": (
        "explorar-skills",
        "Explorar Skills — Descobrir skills locais/marketplace relevantes para a tarefa atual.",
    ),
    "skill-stocktake": (
        "inventario-de-skills",
        "Inventário de Skills — Auditar skills instaladas: coberturas, lacunas e sobreposições.",
    ),
    "orquestrador-tarefas": (
        "orquestrador-tarefas",
        "Orquestrador de Tarefas — Divide problemas e delega um passo isolado por subagente, sem executar trabalho complexo sozinho.",
    ),
    "configure-ecc": (
        "configurar-ecc",
        "Configurar ECC — Instalador interativo do ECC (hooks, memória, skills) no Cursor.",
    ),
    "hookify-rules": (
        "regras-hookify",
        "Regras Hookify — Criar regras/hooks a partir de padrões observados em conversas.",
    ),
    "strategic-compact": (
        "compactacao-estrategica",
        "Compactação Estratégica — Sugerir compactação manual de contexto quando a sessão fica pesada.",
    ),
    "council": (
        "conselho",
        "Conselho — Convocar quatro vozes/perspectivas para analisar uma decisão.",
    ),
    "agent-sort": (
        "ordenar-agentes",
        "Ordenar Agentes — Escolher e ordenar agentes/subagentes com base em evidência para a tarefa.",
    ),
    "continuous-learning": (
        "aprendizado-continuo-legado",
        "[LEGADO] Aprendizado Contínuo — Preferir continuous-learning-v2.",
    ),
    "continuous-learning-v2": (
        "aprendizado-continuo-v2",
        "Aprendizado Contínuo v2 — Sistema de aprendizado baseado em instincts/padrões da sessão.",
    ),
    "iterative-retrieval": (
        "recuperacao-iterativa",
        "Recuperação Iterativa — Buscar informação progressivamente com refinamentos.",
    ),
    "documentation-lookup": (
        "consulta-documentacao",
        "Consulta de Documentação — Buscar docs/API atualizados de bibliotecas e frameworks.",
    ),
    # Frontend / UI
    "frontend-patterns": (
        "padroes-frontend",
        "Padrões Frontend — Padrões de desenvolvimento frontend (componentes, estado, estrutura).",
    ),
    "frontend-design-direction": (
        "direcao-design-frontend",
        "Direção de Design Frontend — Definir direção visual ECC para UI (tipografia, cor, composição).",
    ),
    "frontend-slides": (
        "slides-frontend",
        "Slides Frontend — Criar slides/apresentações com animação e visual forte.",
    ),
    "react-patterns": (
        "padroes-react",
        "Padrões React — Padrões React 18/19 (hooks, composição, boundaries).",
    ),
    "react-performance": (
        "performance-react",
        "Performance React — Otimizar render, bundle e performance em React/Next.js.",
    ),
    "react-testing": (
        "testes-react",
        "Testes React — Testes de componentes React (RTL, padrões modernos).",
    ),
    "motion-ui": (
        "motion-ui",
        "Motion UI — Animações de UI de produção (presença, hierarquia, sem ruído).",
    ),
    "make-interfaces-feel-better": (
        "melhorar-sensacao-das-interfaces",
        "Melhorar Sensação das Interfaces — Design engineering concreto para UX mais polida.",
    ),
    "ui-to-vue": (
        "ui-para-vue",
        "UI para Vue — Converter designs/UI em componentes Vue.",
    ),
    "web-design-guidelines": (
        "diretrizes-web-design",
        "Diretrizes Web Design — Revisar UI contra Web Interface Guidelines (acessibilidade, UX, boas práticas).",
    ),
    "angular-developer": (
        "desenvolvedor-angular",
        "Desenvolvedor Angular — Padrões e práticas Angular para features e refactors.",
    ),
    "nextjs-turbopack": (
        "nextjs-turbopack",
        "Next.js Turbopack — Orientação para Next.js 16+ com Turbopack.",
    ),
    # Backend / APIs
    "backend-patterns": (
        "padroes-backend",
        "Padrões Backend — Arquitetura e padrões de backend (camadas, serviços, APIs).",
    ),
    "api-design": (
        "design-de-api",
        "Design de API — Padrões REST/API (contratos, versionamento, erros).",
    ),
    "openapi": (
        "openapi",
        "OpenAPI — Spec OpenAPI 3.1, schemas, clients TypeScript e documentação de API.",
    ),
    "fastapi-patterns": (
        "padroes-fastapi",
        "Padrões FastAPI — Boas práticas FastAPI (async, DI, Pydantic, OpenAPI).",
    ),
    "mcp-server-patterns": (
        "padroes-servidor-mcp",
        "Padrões Servidor MCP — Construir servidores MCP robustos.",
    ),
    "nestjs-patterns": (
        "padroes-nestjs",
        "Padrões NestJS — Arquitetura e padrões NestJS.",
    ),
    # Languages / frameworks
    "python-patterns": (
        "padroes-python",
        "Padrões Python — Idiomas Pythonic, PEP 8, tipagem.",
    ),
    "python-testing": (
        "testes-python",
        "Testes Python — Estratégias de teste em Python (pytest etc.).",
    ),
    "django-patterns": (
        "padroes-django",
        "Padrões Django — Arquitetura e padrões Django.",
    ),
    "django-tdd": (
        "tdd-django",
        "TDD Django — Test-driven development em Django.",
    ),
    "django-verification": (
        "verificacao-django",
        "Verificação Django — Loop de verificação específico Django.",
    ),
    "dotnet-patterns": (
        "padroes-dotnet",
        "Padrões .NET — C#/.NET idiomático (async, DI, arquitetura).",
    ),
    "csharp-testing": (
        "testes-csharp",
        "Testes C# — Estratégias de teste em C#/.NET.",
    ),
    "golang-patterns": (
        "padroes-go",
        "Padrões Go — Go idiomático (concurrency, erros, pacotes).",
    ),
    "golang-testing": (
        "testes-go",
        "Testes Go — Testes e tabelas de teste em Go.",
    ),
    "rust-patterns": (
        "padroes-rust",
        "Padrões Rust — Ownership, lifetimes, erros, padrões idiomáticos.",
    ),
    "rust-testing": (
        "testes-rust",
        "Testes Rust — Estratégias de teste em Rust.",
    ),
    "java-coding-standards": (
        "padroes-java",
        "Padrões Java — Coding standards Java (Spring/Quarkus context).",
    ),
    "springboot-patterns": (
        "padroes-spring-boot",
        "Padrões Spring Boot — Arquitetura e práticas Spring Boot.",
    ),
    "springboot-tdd": (
        "tdd-spring-boot",
        "TDD Spring Boot — Test-driven development em Spring Boot.",
    ),
    "springboot-verification": (
        "verificacao-spring-boot",
        "Verificação Spring Boot — Loop de verificação Spring Boot.",
    ),
    "quarkus-patterns": (
        "padroes-quarkus",
        "Padrões Quarkus — Arquitetura Quarkus 3.x LTS.",
    ),
    "quarkus-tdd": (
        "tdd-quarkus",
        "TDD Quarkus — Test-driven development em Quarkus.",
    ),
    "quarkus-verification": (
        "verificacao-quarkus",
        "Verificação Quarkus — Loop de verificação Quarkus.",
    ),
    "laravel-patterns": (
        "padroes-laravel",
        "Padrões Laravel — Arquitetura e práticas Laravel.",
    ),
    "laravel-tdd": (
        "tdd-laravel",
        "TDD Laravel — Test-driven development em Laravel.",
    ),
    "laravel-verification": (
        "verificacao-laravel",
        "Verificação Laravel — Loop de verificação Laravel.",
    ),
    "laravel-plugin-discovery": (
        "descoberta-plugins-laravel",
        "Plugins Laravel — Descobrir e avaliar plugins/pacotes Laravel.",
    ),
    "kotlin-patterns": (
        "padroes-kotlin",
        "Padrões Kotlin — Idiomas Kotlin, null-safety, coroutines context.",
    ),
    "kotlin-testing": (
        "testes-kotlin",
        "Testes Kotlin — Estratégias de teste em Kotlin/Android.",
    ),
    "kotlin-coroutines-flows": (
        "coroutines-flows-kotlin",
        "Coroutines/Flows Kotlin — Padrões de concorrência com coroutines e Flow.",
    ),
    "kotlin-ktor-patterns": (
        "padroes-ktor",
        "Padrões Ktor — Servidores e APIs com Ktor.",
    ),
    "kotlin-exposed-patterns": (
        "padroes-exposed",
        "Padrões Exposed — ORM JetBrains Exposed para Kotlin.",
    ),
    "dart-flutter-patterns": (
        "padroes-dart-flutter",
        "Padrões Dart/Flutter — Widgets, estado e arquitetura Flutter pronta para produção.",
    ),
    "compose-multiplatform-patterns": (
        "padroes-compose-multiplatform",
        "Padrões Compose Multiplatform — UI Compose cross-platform.",
    ),
    "android-clean-architecture": (
        "arquitetura-limpa-android",
        "Clean Architecture Android — Camadas e organização de apps Android.",
    ),
    "cpp-coding-standards": (
        "padroes-cpp",
        "Padrões C++ — Coding standards e C++ moderno.",
    ),
    "cpp-testing": (
        "testes-cpp",
        "Testes C++ — Estratégias de teste em C++.",
    ),
    "fsharp-testing": (
        "testes-fsharp",
        "Testes F# — Padrões de teste em F#.",
    ),
    "perl-patterns": (
        "padroes-perl",
        "Padrões Perl — Perl 5.36+ idiomático.",
    ),
    "perl-testing": (
        "testes-perl",
        "Testes Perl — Estratégias de teste em Perl.",
    ),
    "bun-runtime": (
        "runtime-bun",
        "Runtime Bun — Bun como runtime e gerenciador de pacotes.",
    ),
    # Conteúdo / negócios
    "article-writing": (
        "escrita-de-artigos",
        "Escrita de Artigos — Guias, posts e textos longos com estrutura clara.",
    ),
    "content-engine": (
        "motor-de-conteudo",
        "Motor de Conteúdo — Conteúdo nativo por plataforma (social, landing, etc.).",
    ),
    "market-research": (
        "pesquisa-de-mercado",
        "Pesquisa de Mercado — Pesquisa de mercado estruturada para produto/posição.",
    ),
    "investor-materials": (
        "materiais-para-investidores",
        "Materiais para Investidores — Pitch decks e materiais de fundraising.",
    ),
    "investor-outreach": (
        "outreach-investidores",
        "Outreach Investidores — E-mails frios/quentes para investidores.",
    ),
    "code-tour": (
        "code-tour",
        "CodeTour — Criar tours `.tour` para onboarding no código.",
    ),
}

FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.DOTALL)


def yaml_quote(s: str) -> str:
    escaped = s.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def update_frontmatter(fm: str, new_name: str | None, new_desc: str) -> str:
    # Replace description (handles "..." , '...' , plain, or >- block)
    if re.search(r"(?m)^description:\s*>-", fm):
        fm = re.sub(
            r"(?ms)^description:\s*>-\s*\n(?:[ \t]+.+\n?)+",
            f"description: {yaml_quote(new_desc)}\n",
            fm,
            count=1,
        )
    elif re.search(r'(?m)^description:\s*"', fm):
        fm = re.sub(
            r'(?ms)^description:\s*".*?"',
            f"description: {yaml_quote(new_desc)}",
            fm,
            count=1,
        )
    elif re.search(r"(?m)^description:\s*'", fm):
        fm = re.sub(
            r"(?ms)^description:\s*'.*?'",
            f"description: {yaml_quote(new_desc)}",
            fm,
            count=1,
        )
    elif re.search(r"(?m)^description:\s*", fm):
        fm = re.sub(
            r"(?m)^description:\s*.+$",
            f"description: {yaml_quote(new_desc)}",
            fm,
            count=1,
        )
    else:
        fm = f"description: {yaml_quote(new_desc)}\n" + fm

    if new_name is not None:
        if re.search(r"(?m)^name:\s*", fm):
            fm = re.sub(
                r'(?m)^name:\s*["\']?[^"\'\r\n]+["\']?',
                f"name: {new_name}",
                fm,
                count=1,
            )
        else:
            fm = f"name: {new_name}\n" + fm

    return fm


def process_file(path: Path) -> str:
    folder = path.parent.name
    if folder not in TRANSLATIONS:
        return "skip-no-map"

    raw = path.read_bytes()
    # Handle UTF-16 (orquestrador was UTF-16 LE)
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        text = raw.decode("utf-16")
        encoding_out = "utf-8"
    elif b"\x00n\x00a\x00m\x00e" in raw[:200]:
        text = raw.decode("utf-16-le")
        encoding_out = "utf-8"
    else:
        text = raw.decode("utf-8")
        encoding_out = "utf-8"

    m = FRONTMATTER_RE.match(text)
    if not m:
        return "skip-no-fm"

    new_name, new_desc = TRANSLATIONS[folder]
    new_fm = update_frontmatter(m.group(1), new_name, new_desc)
    new_text = f"---\n{new_fm.strip()}\n---\n" + text[m.end() :]
    path.write_text(new_text, encoding=encoding_out, newline="\n")
    return "updated"


def main() -> None:
    roots = [
        Path.home() / ".cursor" / "skills",
        Path.home() / ".claude" / "skills",
        Path(r"c:\Users\decsters\Downloads\Telegram Desktop\.cursor\skills"),
    ]
    stats = {"updated": 0, "skip-no-map": 0, "skip-no-fm": 0, "missing_in_disk": []}
    seen_folders = set()
    for root in roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("SKILL.md")):
            seen_folders.add(path.parent.name)
            result = process_file(path)
            stats[result] = stats.get(result, 0) + 1

    for folder in TRANSLATIONS:
        if folder not in seen_folders:
            stats["missing_in_disk"].append(folder)

    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
