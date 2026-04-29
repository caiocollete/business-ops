# AGENTS.md

## Objetivo

Este repositorio implementa o Business Ops descrito em `requisitos.md`.

## Regra principal

Novos contribuidores precisam conseguir entender o fluxo olhando primeiro para `README.md`, `docs/architecture.md` e `scripts/run_discovery.py`.

## Regras de implementacao

- Preserve a arquitetura modular por agentes.
- Mantenha a CLI em `scripts/run_discovery.py`.
- Prefira configuracao em arquivo a constantes hardcoded.
- Salve artefatos de execucao em `data/`.
- Cite claramente quando uma fonte for seed local e quando for fonte externa real.
- Se mudar comportamento do usuario final, atualize a documentacao correspondente.
- O runtime principal nao pode usar seed, mock ou dados sinteticos.

## Fluxo esperado

1. Trend Hunter Agent descobre candidatos.
2. Validation Agent estima tracao.
3. Country Gap Agent mede presenca local.
4. Opportunity Agent calcula score e estrategia.
5. Report Writer Agent gera Markdown e CSV.
