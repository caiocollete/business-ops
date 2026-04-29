# CLAUDE.md

## Contexto do projeto

Este projeto implementa um agente de descoberta e analise de oportunidades de SaaS para um pais-alvo.

## Instrucoes

- Use `requisitos.md` como documento fonte.
- Preserve o desenho modular por agentes.
- Ao alterar o score, ajuste `config/scoring.yml`.
- Ao alterar discovery, ajuste `config/sources.yml` ou os agentes em `src/agents/`.
- Sempre mantenha o fluxo capaz de produzir saida local para inspecao.
- Se alterar o fluxo principal, atualize `README.md` e `docs/architecture.md`.
- Nunca permita fallback para seed, mock ou dados sinteticos no runtime principal.
