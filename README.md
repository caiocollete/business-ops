# Business Ops

CLI MVP para descobrir oportunidades de SaaS e micro SaaS com tracao em mercados externos e baixa presenca no pais-alvo.

## O que este projeto faz

O fluxo atual:

1. recebe um pais-alvo e um nicho;
2. busca candidatos em uma base seed local;
3. estima tracao;
4. mede o gap de presenca no pais-alvo;
5. calcula score e estrategia recomendada;
6. gera relatorio Markdown, CSV, historico JSON e log.

Hoje o projeto e um MVP offline-first. Ele ja tem a arquitetura pronta para evoluir para fontes reais, mas ainda usa dados seed definidos em `config/sources.yml`.

## Estado atual

- Funciona localmente via CLI.
- Gera artefatos por execucao.
- Tem testes basicos.
- Ainda nao faz coleta live na web.

## Requisitos

O documento principal do produto esta em [requisitos.md](/Users/caio/Desktop/business-ops/requisitos.md:1).

## Quickstart

### Requisito de ambiente

Use `python3`. Nesta maquina, `python` pode apontar para Python 2.7.

### Executar uma analise

```bash
python3 scripts/run_discovery.py \
  --target-country Brazil \
  --source-markets "United States,United Kingdom,Europe" \
  --niche "AI B2B SaaS" \
  --limit 10 \
  --language pt-BR
```

### Reexecutar uma analise anterior

```bash
python3 scripts/run_discovery.py --resume latest
```

Ou:

```bash
python3 scripts/run_discovery.py --resume <run_id>
```

### Rodar testes

```bash
python3 -m unittest discover -s tests
```

## Estrutura do repositorio

```txt
.
├── requisitos.md
├── README.md
├── AGENTS.md
├── CODEX.md
├── CLAUDE.md
├── CONTRIBUTING.md
├── docs/
│   └── architecture.md
├── config/
│   ├── scoring.yml
│   └── sources.yml
├── prompts/
├── scripts/
│   └── run_discovery.py
├── src/
│   ├── agents/
│   └── core/
├── tests/
└── data/
    ├── reports/
    ├── processed/
    ├── history/
    └── logs/
```

## Como ler o projeto

Se voce esta chegando agora, a ordem mais eficiente e:

1. ler `requisitos.md`;
2. ler `docs/architecture.md`;
3. abrir `scripts/run_discovery.py`;
4. seguir os agentes em `src/agents/`;
5. revisar `config/scoring.yml` e `config/sources.yml`.

## Componentes principais

- `scripts/run_discovery.py`: orquestra a execucao.
- `src/agents/trend_hunter.py`: faz discovery dos candidatos.
- `src/agents/validation_agent.py`: estima tracao.
- `src/agents/country_gap_agent.py`: estima presenca local.
- `src/agents/opportunity_agent.py`: calcula score e estrategia.
- `src/agents/report_writer_agent.py`: monta o relatorio final.
- `src/core/config.py`: carrega configuracoes YAML-like.
- `src/core/storage.py`: grava CSV, JSON, logs e relatorios.

## Entradas aceitas pela CLI

- `--target-country`: pais-alvo da analise.
- `--source-markets`: mercados de origem separados por virgula.
- `--niche`: nicho principal.
- `--limit`: numero maximo de oportunidades.
- `--business-model`: filtros como `micro_saas,b2b_saas`.
- `--ticket`: filtros como `low_ticket,mid_ticket,enterprise`.
- `--language`: idioma desejado para o relatorio.
- `--resume`: reutiliza o historico de uma execucao anterior.

## Saidas geradas

Cada execucao nova gera:

- `data/reports/<run_id>.md`
- `data/processed/<run_id>.csv`
- `data/history/<run_id>.json`
- `data/logs/<run_id>.log`

## Limitacoes atuais

- Discovery ainda e baseado em seed local.
- Os scores usam heuristicas, nao validacao externa em tempo real.
- Os prompts ja existem, mas ainda nao ha integracao direta com LLM dentro do pipeline.

## Proximos passos recomendados

- Implementar adaptadores de fontes reais.
- Enriquecer evidencias de crescimento com sinais verificaveis.
- Melhorar deduplicacao e normalizacao de empresas.
- Adicionar mais testes alem do smoke test.
