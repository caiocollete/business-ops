# SaaS Gap Agent

CLI MVP para descobrir oportunidades de SaaS e micro SaaS com tracao em mercados externos e baixa presenca no pais-alvo.

## O que este projeto faz

O fluxo atual:

1. recebe um pais-alvo e um nicho;
2. busca candidatos apenas em fontes reais;
3. estima tracao;
4. mede o gap de presenca no pais-alvo;
5. calcula score e estrategia recomendada;
6. gera relatorio Markdown, CSV, historico JSON e log.

Politica atual:

- toda execucao normal deve usar dados reais;
- o CLI so aceita `--source-mode live`;
- se nenhuma fonte real retornar dados, a execucao falha;
- o sistema nao pode completar relatorios com seed, mock ou dados sinteticos.

## Estado atual

- Funciona localmente via CLI.
- Gera artefatos por execucao.
- Tem testes basicos.
- Ja possui adaptadores live para `Product Hunt`, `G2`, `Hacker News`, `Reddit` e `Y Combinator`.
- `Product Hunt` e `G2` exigem token.
- `Hacker News` e `Reddit` usam endpoints publicos.
- Seed data nao e permitido no runtime.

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
  --source-mode live \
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

## Fontes reais suportadas

### Sem token

- `Hacker News`: usa a Firebase API publica.
- `Reddit`: usa `search.json` publico com `User-Agent`.
- `Y Combinator`: usa o diretorio publico oficial em `ycombinator.com/companies/industry/...`.

### Com token

- `Product Hunt`: defina `PRODUCT_HUNT_TOKEN`.
- `G2`: defina `G2_API_TOKEN`.

Exemplo:

```bash
export PRODUCT_HUNT_TOKEN="..."
export G2_API_TOKEN="..."
python3 scripts/run_discovery.py \
  --target-country Brazil \
  --source-mode live \
  --niche "AI B2B SaaS" \
  --limit 10
```

Se um token nao estiver definido, a fonte correspondente falha de forma controlada e isso aparece no `source_summary` do relatorio e no JSON de saida. Se nenhuma fonte real retornar oportunidades, o comando termina com erro em vez de gerar dados falsos.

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
- `--source-mode`: apenas `live`.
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

- `Product Hunt` e `G2` dependem de credenciais validas.
- `Y Combinator` usa HTML publico do diretorio oficial, entao pode quebrar se o markup do site mudar.
- `Capterra` e `Indie Hackers` continuam sem adaptador implementado.
- Os scores ainda usam heuristicas, nao validacao externa profunda por empresa.
- Os prompts ja existem, mas ainda nao ha integracao direta com LLM dentro do pipeline.
- Em ambientes sem rede ou sem credenciais, a execucao pode falhar totalmente. Isso e intencional para evitar saida falsa.

## Proximos passos recomendados

- Implementar adaptadores de fontes reais.
- Enriquecer evidencias de crescimento com sinais verificaveis.
- Melhorar deduplicacao e normalizacao de empresas.
- Adicionar mais testes alem do smoke test.
