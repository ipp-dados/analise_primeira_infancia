# Handoff — atualização do site (`website/`) depois da rodada B

Escrito em 2026-12-09 (`spec/apendice_prognostico`). O site **não** foi regerado nesta rodada (pedido do usuário: só o
handoff). Publicado hoje: `main` em `87dd489`, `website/index.html` gerado em 2026-11-06. Ordem de publicação
(constituição §7): branch → `staging_main` → conferência → `main` **só com OK explícito do usuário**.

## 1. O que mudou na fonte e precisa chegar ao site

| # | Mudança | Onde | Efeito no site |
|---|---|---|---|
| S1 | Fonte do CadÚnico: "Cadastro Único (extração CTPE…)" → "Cadastro Único (SMAS…)" (regra de A: CTPE é o banco local, nunca a fonte) | `specs/estrutura_eixos.md` (13 linhas `fonte:` e 4 `nota:`) | rodapés de fonte de todos os blocos do CadÚnico |
| S2 | "permitem estimar" → "permitem projetar" (Ripsa) | `relatorio/textos_curados.json`, chave `populacao_ripsa_0_a_6_por_ano` | texto da Visão geral |
| S3 | Títulos das seções 2.7/2.8 vindos da rodada A ("Mortalidade na primeira infância por causas evitáveis…") | `specs/estrutura_eixos.md` | títulos, sumário lateral e **âncoras** (`slug_site`): conferir se algum link interno ou deep link antigo (`#…causas-evitaveis…`) quebrou; se quebrou, manter o id antigo como alias |
| S4 | Saídas do `analise.py` regeneradas **sem** a seção CadÚnico (D6) | `tabelas_finais/` | ver `validation.md` V6: só mudam as tabelas listadas ali; as do CadÚnico continuam as de julho (partição 2026-07-10) |
| S4b | **Erro de rótulo:** o gráfico "Taxa de mortalidade por causas evitáveis (< 5 anos)" usa os óbitos por **todas as causas** (856 em 2025; os evitáveis são 557, taxa 9,5 por mil). No PDF, a legenda e o texto foram corrigidos (revisão geral, 2026-12-09) | `specs/estrutura_eixos.md` (título do bloco `taxa_mortalidade_evitaveis_menores_5_ano`), `analise.py` (título da figura) | título e texto do bloco no eixo Prioridade |
| S5 | Equipe: "Maria Beatriz Norbert" | só PDF (o site não lista a equipe) | nenhum; conferir se algum texto do site cita a equipe |

## 2. O que fica fora do site (decisão desta rodada)

- **Apêndice de prognóstico 2026-2036**: só no PDF. Se a equipe quiser no site, abrir rodada própria: as figuras
  existem como PNG (`visualizacoes/prognostico_*.png`) e as tabelas em `tabelas_finais/prognostico_*.csv`; o gerador
  precisaria de um tipo de gráfico "observado + projeção tracejada" em `js/charts.js` (hoje não existe) e de entradas
  no crosswalk fora dos eixos.
- **CadÚnico**: nenhum dado novo. A silver já está na partição 2026-10-09; **não rodar** a seção CadÚnico do
  `analise.py` para regerar o site (rodaria com outubro). Pendência com a equipe do ETL:
  `handoff_pipeline_cadunico.md` (diferença de deficiência agosto × julho).

## 3. Passo a passo

1. `python website/build/build_site.py` (skill `build_website`) a partir da branch da rodada, com `tabelas_finais/`
   desta máquina (a CI só copia).
2. Conferir: `grep -c "CTPE" website/index.html website/data/charts.js` = 0; "SMAS" nos rodapés do CadÚnico; texto da
   Ripsa com "projetar"; títulos 2.7/2.8 e seus links no sumário; `data-dado-pontual` = 0 (o site já está com
   `site_em_desenvolvimento: false`, que faz o gerador parar se houver dado pontual).
3. `python website/build/confere_publicacao.py`; orçamento (≤ 1 MB `index.html`, ≤ 2 MB site); captura do desktop
   (≥ 1100 px) comparada com a atual — deve ser idêntica fora dos textos alterados; celular pelo `mobile.css`.
4. Diff de `website/data/charts.js`: só devem mudar fontes/textos (S1-S3) e os números das tabelas de V6. Qualquer
   número do CadÚnico diferente = algo rodou a seção CadÚnico: parar e investigar.
5. Commit na branch, merge em `staging_main` (workflow `confere-site.yml` roda), revisão no staging; `main` só com OK.

## 4. Junto com o PDF final (quando o usuário liberar)

`relatorio/publicacao.json`: `pdf_em_desenvolvimento: false` e `link_pdf_no_site: true`; `gera_latex.py --publicar`;
Release v1.0.0 (`relatorio/latex/build/publica_release.py`); depois regerar o site para o botão do PDF aparecer. O link
aponta para `releases/latest/download/analise_primeira_infancia.pdf`, então o PDF novo só chega ao leitor com a Release.
