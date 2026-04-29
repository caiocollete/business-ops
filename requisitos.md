# Requisitos do Agente - Business Ops

## 1. Visao geral

O objetivo deste projeto e criar um agente executavel via `Codex` ou `Claude Code` capaz de identificar oportunidades de SaaS e micro SaaS com boa tracao em mercados externos, mas com baixa penetracao no pais definido pelo usuario.

O resultado esperado nao e apenas uma lista de empresas. O agente deve produzir uma analise acionavel que ajude a decidir se vale:

- criar um produto similar;
- tropicalizar a oferta para o mercado local;
- operar como parceiro, revendedor ou white-label;
- ignorar oportunidades com baixa atratividade.

## 2. Objetivo do produto

O agente deve encontrar SaaS e micro SaaS que:

- estao crescendo no exterior;
- possuem sinais reais de tracao;
- ainda nao chegaram, ou chegaram pouco, ao pais escolhido pelo usuario;
- representam oportunidade de criacao, adaptacao, revenda, parceria ou tropicalizacao.

## 3. Escopo do MVP

O MVP deve permitir:

- receber um nicho e um pais-alvo;
- descobrir oportunidades em mercados externos;
- validar sinais de crescimento dessas oportunidades;
- verificar se ja existe presenca relevante no pais-alvo;
- calcular um score de oportunidade;
- gerar um relatorio final em Markdown;
- exportar os resultados estruturados em CSV;
- salvar o historico localmente para reexecucao.

## 4. Fora do escopo inicial

Nao fazem parte do MVP:

- dashboard web;
- login de usuarios;
- pagamentos;
- multiusuario;
- fila assincrona;
- integracao com CRM;
- monitoramento continuo;
- alertas automaticos.

Esses itens ficam para uma segunda fase.

## 5. Entrada do usuario

### 5.1 Exemplo de entrada

```yaml
target_country: Brazil
source_markets:
  - United States
  - United Kingdom
  - Europe
niche: AI B2B SaaS
limit: 20
business_model:
  - micro_saas
  - b2b_saas
ticket:
  - low_ticket
  - mid_ticket
  - enterprise
language: pt-BR
```

### 5.2 Campos obrigatorios

```yaml
target_country
niche
```

### 5.3 Campos opcionais

```yaml
source_markets
limit
business_model
ticket
language
```

### 5.4 Regras de validacao

- `target_country` deve ser uma string nao vazia.
- `niche` deve ser uma string nao vazia.
- `source_markets`, quando informado, deve conter ao menos um mercado.
- `limit`, quando informado, deve ser um inteiro positivo.
- `business_model`, quando informado, deve aceitar uma ou mais categorias.
- `ticket`, quando informado, deve aceitar uma ou mais faixas de preco.
- `language`, quando informado, deve controlar o idioma do relatorio final.

## 6. Saida esperada

O agente deve gerar um relatorio em Markdown contendo, para cada oportunidade:

```txt
Nome do SaaS
Site oficial
Pais de origem
Descricao curta
Problema resolvido
Publico-alvo
Modelo de receita
Preco estimado
Sinais de crescimento
Presenca no pais-alvo
Nivel de oportunidade
Score final
Riscos
Sugestao de tropicalizacao
MVP recomendado
Canais de aquisicao
Fontes consultadas
```

Tambem deve produzir:

- relatorio executivo;
- tabela ranqueada;
- analise individual por oportunidade;
- top 3 oportunidades;
- recomendacoes praticas;
- proximos passos;
- arquivo CSV com os resultados estruturados.

## 7. Criterios de sucesso

O agente sera considerado bem-sucedido quando conseguir:

- encontrar pelo menos 10 oportunidades relevantes, salvo quando o `limit` informado for menor;
- justificar por que cada SaaS e promissor;
- indicar evidencias concretas de crescimento;
- verificar se ha presenca relevante no pais-alvo;
- ranquear oportunidades com score claro;
- gerar um relatorio legivel, citando fontes e recomendacoes acionaveis.

## 8. Arquitetura logica por agentes

O sistema deve ser modular e dividido em agentes internos.

### 8.1 Trend Hunter Agent

Responsavel por descobrir SaaS promissores.

Fontes prioritarias:

- Product Hunt
- G2
- Capterra
- Indie Hackers
- Hacker News
- Reddit
- YC
- AppSumo
- diretorios de startups
- newsletters de SaaS
- listas de ferramentas de IA
- marketplaces de software

Dados minimos coletados:

```txt
Nome
URL
Categoria
Descricao
Pais provavel
Ano de lancamento, se disponivel
```

### 8.2 Validation Agent

Responsavel por validar tracao e sinais de crescimento.

Sinais avaliados:

```txt
reviews
mencoes recentes
crescimento de busca
funding
ranking em diretorios
numero de funcionarios
atividade no LinkedIn
atividade no X/Twitter
trafego estimado
comunidade
pricing
clientes conhecidos
```

Saida esperada:

```yaml
growth_score: 0-100
traction_level: low | medium | high
evidence_summary: string
```

### 8.3 Country Gap Agent

Responsavel por verificar ausencia ou baixa presenca no pais escolhido.

Sinais de presenca local:

```txt
site em idioma local
preco em moeda local
dominio local
suporte local
CNPJ ou entidade local
clientes locais
conteudo local
anuncios locais
parceiros locais
SEO local
comunidade local
```

Saida esperada:

```yaml
country_gap_score: 0-100
presence_level: none | weak | moderate | strong
gap_summary: string
```

### 8.4 Opportunity Agent

Responsavel por calcular o potencial de oportunidade.

Fatores avaliados:

```txt
forca da tendencia
dor do mercado local
facilidade de implementacao
barreira regulatoria
competicao local
potencial de receita
urgencia do problema
complexidade tecnica
facilidade de distribuicao
possibilidade de white-label/parceria
```

Saida esperada:

```yaml
opportunity_score: 0-100
opportunity_level: low | medium | high | very_high
recommended_strategy: clone | partner | resell | localize | ignore
```

### 8.5 Report Writer Agent

Responsavel por consolidar os resultados em formato final.

Entregas obrigatorias:

```txt
relatorio executivo
tabela ranqueada
analise individual
top 3 oportunidades
recomendacoes praticas
proximos passos
fontes
```

## 9. Fluxo funcional

O fluxo minimo do sistema deve seguir esta ordem:

1. Receber parametros de entrada.
2. Buscar candidatos nas fontes configuradas.
3. Deduplicar empresas encontradas.
4. Validar sinais de crescimento e tracao.
5. Verificar presenca no pais-alvo.
6. Calcular score final de oportunidade.
7. Ordenar resultados por score.
8. Gerar relatorio Markdown.
9. Exportar CSV.
10. Salvar artefatos e historico localmente.

## 10. Formula inicial de score

```txt
Final Score =
Growth Score * 0.30
+ Country Gap Score * 0.30
+ Local Market Pain * 0.20
+ Ease of Entry * 0.10
+ Revenue Potential * 0.10
```

Classificacao:

```txt
0-39   Baixa oportunidade
40-59  Oportunidade media
60-79  Alta oportunidade
80-100 Oportunidade muito alta
```

### 10.1 Observacoes sobre scoring

- Os pesos devem ser configuraveis via arquivo.
- O score final deve ser sempre normalizado entre `0` e `100`.
- O sistema deve registrar os subcomponentes do score para auditoria.

## 11. Requisitos funcionais

```txt
RF01 - Informar pais alvo
RF02 - Informar nicho de mercado
RF03 - Informar mercados de origem
RF04 - Buscar SaaS promissores
RF05 - Validar sinais de crescimento
RF06 - Verificar presenca no pais alvo
RF07 - Calcular score de oportunidade
RF08 - Gerar relatorio Markdown
RF09 - Salvar historico das buscas
RF10 - Reexecutar analise anterior
RF11 - Exportar CSV
RF12 - Configurar pesos do score
RF13 - Filtrar por tipo de SaaS
RF14 - Filtrar por ticket
RF15 - Listar fontes usadas
```

## 12. Requisitos nao funcionais

```txt
RNF01 - Deve rodar via CLI
RNF02 - Deve ser compreensivel para Codex e Claude Code
RNF03 - Deve ter arquivos de instrucao AGENTS.md, CODEX.md e CLAUDE.md
RNF04 - Deve gerar logs
RNF05 - Deve salvar resultados localmente
RNF06 - Deve evitar scraping agressivo
RNF07 - Deve respeitar robots.txt quando aplicavel
RNF08 - Deve permitir troca de provedores de LLM
RNF09 - Deve ter prompts versionados
RNF10 - Deve ser modular
RNF11 - Deve permitir execucao parcial por agente
RNF12 - Deve tolerar falhas de fonte externa
RNF13 - Deve citar fontes no relatorio
RNF14 - Deve deduplicar empresas
RNF15 - Deve ter testes basicos
```

## 13. Modelo minimo de dados

Cada oportunidade deve ser persistida com estrutura suficiente para reprocessamento.

Campos minimos sugeridos:

```yaml
id: string
name: string
website: string
origin_country: string
category: string
description: string
target_country: string
business_model: string
ticket: string
growth_score: number
country_gap_score: number
opportunity_score: number
final_score: number
presence_level: string
traction_level: string
recommended_strategy: string
risks: string[]
sources: string[]
collected_at: datetime
```

## 14. Formato de execucao esperado

```bash
python3 scripts/run_discovery.py \
  --target-country Brazil \
  --source-markets "United States,United Kingdom" \
  --niche "AI B2B SaaS" \
  --limit 20 \
  --language pt-BR
```

## 15. Estrutura minima de entregaveis do MVP

```txt
README.md
AGENTS.md
CODEX.md
CLAUDE.md
config/scoring.yml
config/sources.yml
prompts/*.md
src/agents/*.py
scripts/run_discovery.py
data/reports/*.md
data/processed/*.csv
```

## 16. Criterios de aceite do MVP

O MVP sera considerado aceito quando:

- executar via CLI sem intervencao manual durante o fluxo principal;
- produzir ao menos um relatorio Markdown e um CSV por execucao;
- registrar logs basicos de execucao;
- suportar reexecucao com os mesmos parametros;
- permitir alteracao dos pesos de score sem mudanca de codigo;
- continuar operando mesmo com falha parcial em uma ou mais fontes;
- citar claramente as fontes usadas em cada oportunidade.

## 17. Premissas e restricoes

- O sistema pode utilizar LLM para consolidacao e analise, mas nao deve depender exclusivamente de memoria do modelo para fatos externos.
- Sempre que possivel, as evidencias devem vir de fontes verificaveis.
- O projeto deve priorizar fontes publicas e baixo custo operacional.
- O MVP pode usar heuristicas para inferencia de pais, presenca local e nivel de oportunidade.
- O agente deve preferir coleta responsavel de dados e evitar mecanismos agressivos de scraping.

## 18. Proximos passos apos este documento

Com este documento aprovado, a implementacao deve seguir nesta ordem:

1. Definir a estrutura de pastas do projeto.
2. Criar configuracoes em `config/`.
3. Criar prompts versionados.
4. Implementar os agentes em `src/agents/`.
5. Implementar o runner em `scripts/run_discovery.py`.
6. Adicionar exportacao de relatorio e CSV.
7. Adicionar testes basicos e exemplos de execucao.
