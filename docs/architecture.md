# Architecture

## Visao geral

O SaaS Gap Agent foi desenhado como um pipeline simples e modular. Cada etapa tem uma responsabilidade clara, o que facilita substituir heuristicas locais por integracoes reais depois.

Regra operacional atual:

- o runtime so pode usar fontes reais;
- seed e dados sinteticos nao podem entrar no pipeline principal;
- se as fontes reais nao responderem, a execucao falha.

## Fluxo

```txt
CLI
  -> load config
  -> TrendHunterAgent
  -> ValidationAgent
  -> CountryGapAgent
  -> OpportunityAgent
  -> ReportWriterAgent
  -> save report/csv/history/log
```

## Responsabilidades por modulo

### `scripts/run_discovery.py`

- recebe argumentos da CLI;
- aplica defaults;
- instancia agentes;
- executa o pipeline;
- salva artefatos de saida.

### `src/agents/trend_hunter.py`

- coordena discovery apenas em modo `live`;
- usa `src/agents/source_adapters.py` para fontes reais;
- aplica filtros de mercado, modelo de negocio e ticket;
- deduplica candidatos antes do scoring.

### `src/agents/source_adapters.py`

- implementa adaptadores live por fonte;
- registra sucesso, falha ou skip por fonte;
- converte respostas externas para o modelo `Opportunity`.

### `src/agents/validation_agent.py`

- estima `growth_score`;
- classifica `traction_level`;
- resume evidencias de crescimento.

### `src/agents/country_gap_agent.py`

- estima `country_gap_score`;
- classifica `presence_level`;
- resume os sinais de presenca local.

### `src/agents/opportunity_agent.py`

- calcula os componentes finais do score;
- classifica o nivel de oportunidade;
- recomenda estrategia, riscos, MVP e canais.

### `src/agents/report_writer_agent.py`

- transforma a lista final em relatorio Markdown.

### `src/core/config.py`

- carrega configuracao YAML;
- possui fallback simples para ambientes sem `PyYAML`.

### `src/core/storage.py`

- cria diretorios de runtime;
- salva CSV, JSON e Markdown;
- recupera historico de execucoes.

## Dados e configuracao

### `config/scoring.yml`

Controla:

- pesos do score;
- thresholds de classificacao;
- heuristicas de pain, ease of entry e revenue potential.

### `config/sources.yml`

Controla:

- fontes habilitadas;
- modo de cada fonte (`live`, `fixture`, `planned`);
- adaptador associado;
- fixtures locais mantidas apenas para referencia e desenvolvimento, nunca para runtime.

## Evolucao esperada

As extensoes mais naturais do projeto sao:

1. ampliar cobertura para `Capterra` e `Indie Hackers`;
2. adicionar validacao externa por provider;
3. persistir snapshots mais ricos das oportunidades;
4. introduzir testes por agente;
5. ligar prompts a um provider de LLM.
