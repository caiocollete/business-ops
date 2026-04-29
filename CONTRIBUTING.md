# Contributing

## Objetivo deste documento

Este repositorio ainda esta em fase de MVP. O objetivo aqui e ajudar novos contribuidores a entender rapidamente como alterar o projeto sem quebrar o fluxo principal.

## Antes de editar

Leia nesta ordem:

1. `requisitos.md`
2. `docs/architecture.md`
3. `scripts/run_discovery.py`

## Regras praticas

- Use `python3` para executar o projeto.
- Preserve a separacao por agentes em `src/agents/`.
- Prefira configuracao em `config/` a constantes no codigo.
- Se mudar scoring, atualize `config/scoring.yml`.
- Se mudar discovery, atualize `config/sources.yml` ou o `TrendHunterAgent`.
- Se adicionar uma nova fonte live, implemente um adaptador em `src/agents/source_adapters.py`.
- Se alterar comportamento observavel da CLI, atualize o `README.md`.
- Nao use seed, mock ou dados sinteticos no fluxo principal da CLI.

## Como validar alteracoes

Rode:

```bash
python3 scripts/run_discovery.py \
  --target-country Brazil \
  --source-markets "United States,United Kingdom,Europe" \
  --niche "AI B2B SaaS" \
  --limit 5
```

Depois rode:

```bash
python3 -m unittest discover -s tests
```

## O que vale como contribuicao util agora

- novos adaptadores de fonte;
- melhoria de score;
- melhoria do relatorio;
- testes;
- documentacao;
- limpeza de naming e organizacao.
