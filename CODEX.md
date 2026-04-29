# CODEX.md

## Contexto

Codex deve tratar `requisitos.md` como especificacao principal.

## Prioridades

- Manter o projeto executavel via CLI.
- Evitar dependencias externas desnecessarias.
- Preservar a capacidade de evoluir de seed local para fontes reais.
- Garantir que cada execucao gere relatorio, CSV, historico e log.
- Manter o repositorio claro para quem chega sem contexto previo.
- Nunca gerar saida de runtime com dados seed, mock ou sinteticos.

## Convencoes

- Modulos de negocio em `src/`.
- Configuracoes em `config/`.
- Prompts versionados em `prompts/`.
- Testes basicos em `tests/`.
- Documentacao explicativa em `README.md` e `docs/architecture.md`.
