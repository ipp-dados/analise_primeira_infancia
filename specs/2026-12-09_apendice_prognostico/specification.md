# Rodada B — apêndice de prognóstico (2026-2036) e revisão geral

Aberta em 2026-12-09 (branch `spec/apendice_prognostico`). Sucede a rodada A (`specs/2026-12-08_revisao_parecerista`,
ver `HANDOFF.md`). Pedido do usuário: atualizar o projeto com o GitHub e checar as branches; incorporar ao relatório
LaTeX o apêndice `apendice_prognóstico.docx` (raiz, não versionado); revisão geral de dados e texto; **não atualizar o
CadÚnico** (fica o recorte de julho, partição 2026-07-10); handoff de atualização do site; não interferir na branch da
Waleska (`waleska-primeira-infancia-populacao-cadunico`, população por bairro).

## 1. Estado das branches (2026-12-09)

| Branch | Situação |
|---|---|
| `staging_main` | atualizada por fast-forward até `cdb2ec6` (9 commits da rodada A e o HANDOFF) |
| `main` | `87dd489`; nada novo desde 2026-11-10 (site publicado é o anterior) |
| `spec/revisao_parecerista` | já mesclada em `staging_main`; falta a tag `rodada/revisao_parecerista` (T4 desta rodada) |
| `waleska-primeira-infancia-populacao-cadunico` | 1 commit (só specs, `specs/2026-12-08_populacao-bairro-cadunico`); **não tocada** |
| locais `ajustes_relatorio`, `capa_relatorio`, `demo` | apagadas no `origin`, já mescladas (há a tag `rodada/demo_branch`); podem ser apagadas localmente com OK |

## 2. Fontes do apêndice

`apendice_prognóstico.docx` (texto, 13 tabelas, 6 figuras PNG) e `tabelas_apendice.zip` (6 planilhas da equipe:
população e nascimentos, matrículas perdidas, metas, óbitos, habitação, BPC). Nenhum dos dois é versionado; o único dado
sem equivalente no repositório (série de óbitos de 0 a 5 anos da SES-RJ) foi copiado para
`dados_locais/mortalidade/obitos_0_a_5_ses_rj_2006_2025.csv`.

## 3. Conferência dos cálculos (com a metodologia do próprio apêndice)

| Bloco | Resultado da conferência |
|---|---|
| População 0-5 (Ripsa) e nascidos vivos (SINASC) históricos | idênticos a `tabelas_finais/` |
| Holt da população (treino 2000-2020, teste 2021-2025) | reproduz (MAE 15.707 × 15.566; MAPE 3,80% × 3,76%); **α ≈ β ≈ 1**: o modelo só prolonga a queda do último ano (−14.464/ano) |
| Holt dos nascimentos e tendência linear | reproduz (projeção 2036: 37.168 × 36.957, < 1%); linear idêntico (MAE 17.925) |
| Matrículas esperadas 2020-2022 | reproduz exatamente: tendência linear da **taxa** de atendimento 2013-2019 × população observada |
| Aba "Análise de Sensibilidade" | valores digitados, incompatíveis com a aba principal (base 2013-2019: 20.500 × 23.780) — **não usada** |
| Metas: divisão 0-3 / 4-5 | prolonga a queda de 2025 de cada faixa; 4-5 anos em 2036 = 60.155, contra ~90 mil pelos nascimentos projetados de 2031-2032 — **corrigida por coorte (D3)** |
| Óbitos 0-5 (SES-RJ) | fator 0,982 × 0,988 = 0,970216 confere (a planilha escreve 0,970236 no texto); série de outra fonte que o capítulo de mortalidade (SMS-Rio: 724 menores de 1 ano em 2025 × 770); premissa de −1,8% a.a. de população não vem da projeção do apêndice |
| Habitação (ago/2026, 0-6) | dado pontual (proibido no PDF, constituição §3); soma 10 filtros sobrepostos; conta fossa séptica, poço e cisterna como privação |
| Deficiência/BPC (ago/2026, 0-6) | 25.995 × 7.919 (jul, 0-5); teste no banco (D4) mostra que agosto contou **crianças em famílias com algum membro com deficiência** |
| Matrículas por rede 2019-2022 e por faixa 2021-2022 | idênticos a `tabelas_finais/matriculas_0_a_5_por_ano.csv` |

## 4. Decisões (usuário, 2026-12-09)

| # | Decisão |
|---|---|
| D1 | Habitação refeita com julho (0-5): componentes de inadequação de infraestrutura da FJP já usados no capítulo Moradia; os 3 cenários de taxa ficam, sobre a base deduplicada (crianças com ao menos uma inadequação de infraestrutura) |
| D2 | Figuras redesenhadas no padrão do relatório (`primeira_infancia/prognostico.py` + seção nova no `analise.py`), números do texto saem da reprodução |
| D3 | Metas: população por idade por coorte (nascidos vivos projetados de t−a × fator de 2025, Ripsa ÷ SINASC) |
| D4 | Óbitos: mantidos 915 → 656, com a fonte (SES-RJ) e a diferença para o capítulo de mortalidade explicadas; premissa apresentada como cenário |
| D5 | Deficiência/BPC: só o dado de julho, sem projeção (o número de agosto mede outra coisa); handoff emergencial para a equipe do pipeline do CadÚnico (`handoff_pipeline_cadunico.md`) |
| D6 | Pipeline: a silver do CTPE já está na partição **2026-10-09**; o `analise.py` roda **sem** a seção CadÚnico (as saídas de julho em disco ficam) |
| D7 | Nome da equipe: "Maria Beatriz Norbert" (expediente e metadados do PDF) |

## 5. Fora do escopo

Atualizar o CadÚnico; site (só o handoff `handoff_site.md`); merge em `main`; branch da Waleska; decks (congelados).
