# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Data analysis project for early-childhood (primeira infância, 0-6 anos) indicators in the
city of Rio de Janeiro, combining Censo (IBGE), CadÚnico, DataSUS/Tabnet, SISVAN, IBGE SIDRA
and cobertura vacinal data. Everything lives in one notebook-as-script,
`analise.py` (2500+ lines, Jupytext `py:percent` format), plus generated
outputs (tables, charts, choropleth maps, an HTML report, a PDF report).

Content and commit messages are in Portuguese (pt-BR); code identifiers mix
Portuguese and English. Match the existing language when editing.

## Commands

```bash
pip install -r requirements.txt          # direct deps, pinned (geopandas/contextily stack, jupytext, etc.)
pip install -r requirements-dev.txt      # dev only: Playwright (screenshot/text checks, favicon)

jupytext --to notebook analise.py        # (re)generate analise.ipynb from the .py source
jupytext --sync analise.py               # sync analise.ipynb <-> analise.py after editing the notebook
```

The CadÚnico section needs the `.env` DB credentials **and** a kernel with
`psycopg` 3 (dev machine: conda env `analises_env`; base Anaconda only has
`psycopg2`). Every sub-municipal CadÚnico output is protected before it is written (no count < 20 below the
municipality — `specs/2026-09-23_recortes_cadunico/specification.md` §5): **by bairro, `agrega_bairros_pequenos`
sums small bairros into "Demais bairros da RA X" (then AP, then município)** instead of blanking them, and a bairro
also joins its group when a published percentage's numerator or complement is < 20
(`specs/2026-09-29_privacidade_cadunico`); other small cells still use `suprime_celulas_pequenas` (blank). A full run also writes the
print version of every figure used by the PDF report (`GERA_VARIANTE_A4`,
section "🖨️ Variante de impressão"; `visualizacoes/a4/`, `mapas/a4/`).

There is no test suite, linter, or build step — `analise.py` is the
deliverable, run cell-by-cell in Jupyter (via Jupytext) or top-to-bottom as a
script. **`analise.py` (the `.py:percent` file) is the source of truth that
gets committed; `analise.ipynb` is a generated artifact** — never hand-edit
the notebook's outputs and expect them to matter, and `*.ipynb` is
gitignored.

Three project skills wrap multi-step regeneration pipelines — prefer them over
reimplementing this logic:
- `generate_map` — produces a choropleth PNG via `mapa_coropletico_bairros` (in `primeira_infancia/mapas.py`).
- `build_website` — regenerates/checks the static site in `website/` (`website/build/build_site.py`) and describes its GitHub Pages deploy.
- `export_pdf_report` — builds the final report: an ABNT technical report in LaTeX (`relatorio/latex/`, abnTeX2 + xelatex; `specs/2026-09-25_relatorio_latex`). **Since 2026-11-05 its chapters are hand-edited `.tex` files** (`relatorio/latex/capitulos/`, `specs/2026-11-05_versao_final_site` R5) while the data they cite is still generated: print versions of `analise.py`'s own figures (`visualizacoes/a4/`, `mapas/a4/`), in-body and appendix tables from `tabelas_finais/` (labels from `specs/estrutura_eixos.md`), checked on every build. Distinct from and NOT related to the `website/` static site's SVG charts — see below.

## Architecture

### `analise.py` structure (Jupytext `py:percent`, sections marked `# %% [markdown]`)

1. **📦 Pacotes e Funções Auxiliares** (top of file) — imports and `from primeira_infancia import *`.
   **Every** reusable function lives in the package `primeira_infancia/` (one module per theme, since
   `specs/2026-09-28_organizacao`; before, lines 1-1897 of this file): `conexao` (`connect_db_ctpe`, reads `.env`),
   `limpeza` (`limpeza_tabnet_bairros`, `carrega_raca_bairro`, `carrega_causas_evitaveis_*`, `agrega_grupo_cid`,
   `carrega_sidra_longo`, `junta_codbairro_por_bairro`, ...), `estilo` (palettes, title font, basemap providers —
   the layer that keeps `graficos`/`mapas`/`impressao` free of import cycles), `graficos` (`serie_temporal`,
   `grafico_barra`, `grafico_barra_agrupado`, `serie_temporal_multipla`), `mapas` (`mapa_coropletico_bairros`,
   `agrega_bairros_por_nivel`), `impressao` (A4 print variant, `GERA_VARIANTE_A4`), `protecao`, `cadunico`
   (`suprime_celulas_pequenas`), `populacao` (Ripsa), `educacao` (INEP), `prognostico` (Holt/coorte projections 2026-2036 for the PDF's
   prognosis appendix, `specs/2026-12-09_apendice_prognostico`; needs `statsmodels`). `__all__` exports every name, underscored
   ones included, because the sections use some of them. **All new reusable logic goes into the module of its theme,
   not inline in an analysis section** — sections only call these functions. A new module-level name used by a
   sibling module is imported explicitly (`from .estilo import ...`); keep the graph acyclic (`estilo` at the base).
2. Analysis sections in source order: Censo 2022 (incl. IBGE SIDRA 0-6 and the Ripsa/MS population 2000-2025),
   CadÚnico, DataSUS/Tabnet (nascidos vivos, baixo peso, mortalidade neonatal, óbitos gravidez/puerpério,
   óbitos por causas evitáveis by CID-10 group/subgroup and by CAP), SISVAN,
   Cobertura Vacinal EPI, PNAD/IBGE SIDRA/Censo Escolar (INEP microdata), the bairro/município joins, and
   Proteção (SINAN violência familiar and autoprovocada via `carrega_sinan_bairro`/`carrega_violencia_familiar`,
   ISP-RJ (via Data.Rio) violência territorial by RA, rates per 1,000 children). **This is the
   technical build order (each section's data feeds later joins) and is
   deliberately left unchanged** — see the note below.
3. A closing "Análise / Relatório" section (markdown notes only, no code
   output) — deliberately omitted from both the HTML and PDF reports. Its
   subtitles are the policy axes (6 when written; 7 since `specs/2026-09-28_nova_estrutura`), not
   the source-order sections above.

**Presentation order vs. build order** (`specs/2026-09-22_ajuste_eixos/`): the sections
above are ordered by *data dependency* (a section may read results computed
by an earlier one, e.g. the bairro-level joins near the end of the file read
nascidos vivos/baixo peso/óbitos already computed above) — this order is not
reorganized when the *published* structure changes. The `website/` site
and the PDF are instead grouped by **eixo da
política municipal de primeira infância** (Prioridade, Inclusão, Família e
Cuidados, Proteção, Direito ao Brincar, Alimentação, Moradia), preceded by an **Introdução/panorama**
(population and births: site tab *Visão geral*, PDF chapter *Introdução*; the first `##` of the crosswalk, recognized
by `eh_panorama()`, not counted as an axis — `specs/2026-09-28_nova_estrutura`), read from `specs/estrutura_eixos.md`
— a hand-editable crosswalk from the indicator catalog
(`dados_locais/painel_primeira_infancia_cesta_indicadores.xlsx`) to the real
visualization/map/table files. To change the published grouping, edit that
`.md` file, not this one's section order (see `specs/2026-09-22_ajuste_eixos/specs.md`
§5 and §9.1 for why cells are not physically moved).

Key conventions enforced throughout, worth checking before adding a new call site:
- **Join key for anything at bairro level is the numeric bairro code**
  (`codbairro` in the geo/Censo layers, `codigo` in DataSUS/Tabnet exports —
  verified to share the same numbering), never the bairro name string (spelling
  varies across sources). See `.claude/skills/generate_map/SKILL.md` for the
  one documented exception path (name-based join, only when no code exists).
- Output naming: aggregated yearly columns end in `_anual`; rate columns get
  descriptive names (`taxa_mortalidade_precoce`), not generic ones.
- Every chart/map call site passes `fonte_dados` (or the chart equivalent) —
  all visualizations cite their source.
- Choropleth convention (`mapa_coropletico_bairros`): **absolute counts always
  use discrete `bins`, percentages/rates always use a continuous colorbar**
  (`bins=None`) — this is fixed project-wide, not a per-map choice.
- **Population denominators by level** (`specs/2026-09-24_populacao-referencia`): municipal rates divide by the
  Ripsa/MS estimate of the same year (`carrega_populacao_ripsa`/`populacao_ripsa`, versioned extract in
  `dados_locais/populacao/`, network only if a year is missing); sub-municipal rates keep the fixed
  Censo 2022 (0-4) and must say so in the source/legend. Labels use the data's real age range (CadÚnico
  `'0-6'` and SISVAN are 0-5; see `auditoria_faixas.md`), not the catalog's "até 6 anos".
- **Standard age range is 0-5 (up to 72 months)** (`specs/2026-09-29_pendencias` D9): every published output uses 0-5;
  age 6 is dropped from charts/numbers even when a source has it, and any unavoidable use of 6 gets an explicit note.
  Crosswalk headings from the catalog say "até 72 meses" (catalog name in the `nota`, D18). `*_0_6_*` file names were
  kept as keys (curated text, crosswalk, deck) — the content is 0-5.
- **Zero baseline on rate charts** (P1), with one exception: low birth weight % (cut axis with a drawn break mark and
  "eixo não começa em zero" in the source; `serie_temporal(base_zero=False)`, `eixoCortado` in `js/charts.js`).
- Aggregating published rates with no same-base numerator/denominator: sum rate × population, divide by population
  (SIDRA 10057 ÷ 9606 exceeds 100% — different Census bases; D14).
- Never aggregate a percentage column by averaging/summing it across bairros
  — sum the absolute numerator/denominator first (`agrega_bairros_por_nivel`),
  then recompute the rate.
- A shared categorical/sequential color palette and serif title typography
  (Palatino Linotype) are reused by all 4 chart functions and by
  `mapa_coropletico_bairros` (`_CORES_TEMA_MAPA` — a sequential cmap per
  subject: `Greens` natalidade, `RdPu` mortalidade, `YlOrBr` CadÚnico, `Purples`
  censo/população, `OrRd` proteção; the site's `_CMAP_TEMA` uses the same). **No map paints land blue — blue is
  only water/sea** (`specs/2026-11-05_fechamento_pendencias` R6).
- `'ap'` (Área de Planejamento, IPP, 5 regions) and `'cap'` (Coordenadoria de
  Área Programática de Saúde, SMS-Rio, 10 regions) are **different**
  administrative boundaries with similarly-formatted codes — don't conflate
  them; they use different geojson files and columns.
  `'ra'` (Região Administrativa, 33 in the bairro geojson — no RA 32; key `codra`, via `dissolve` like AP/RP,
  no extra geojson) is a third, distinct boundary; join RA data by the numeric `codra`, never by name.

### Directory layout

- `dados_locais/` — raw input data by source (`censo/`, `mortalidade/`,
  `nascidos_vivos/`, `sisvan/`, `ibge_sidra/`, `vacinacao/`, `educacao/`, `populacao/`, `protecao/`; CadÚnico is not a
  file — it is read from the CTPE database — except the **temporary** ad hoc extraction in `cadunico/` (ref. 08/2026,
  manifest `adhoc_2026_08.json`, crosswalk field `- dado_pontual:`; `specs/2026-09-29_dados_adhoc`), added only
  additively and to be replaced by the automated extraction in Q4 2026). **Ad hoc data never goes to the PDF report
  and blocks the final site**: `gera_latex.py` drops `dado_pontual` items; with `site_em_desenvolvimento = false`
  `build_site.py` exits and the deploy workflow fails on `data-dado-pontual` without the dev strip (constitution §3) and `dados_locais/geo/`
  (reference boundary geojsons). **`dados_locais/` is NOT gitignored** —
  files placed there, including geo layers, get committed; verify with `git
  status` before assuming otherwise. `dados_locais/tratados/` holds
  intermediate cleaned outputs.
- `tabelas_finais/` — standardized CSV/Excel output tables from the pipeline (gitignored except `.gitkeep`).
- `visualizacoes/` — exported chart PNGs from `analise.py`, named by section/theme (gitignored except `.gitkeep`). Since 2026-10-26 no output in `tabelas_finais/`/`visualizacoes/`/`mapas/` is tracked (the 131 tracked before were untracked, kept on disk — `specs/2026-10-26_limpeza_historico`).
- `mapas/` — choropleth PNGs from `mapa_coropletico_bairros`, plus each map's twin input table in `tabelas_finais/tabela_mapa_*.csv` (gitignored except `.gitkeep`). The legacy `mapas/tabelas_bairros/` Excel exports now go to `tabelas_finais/` (2026-10-26).
- `website/` — the published static site (GitHub Pages; `specs/2026-09-24_website_refactor`): tabs per eixo, sticky outline, interactive SVG charts/maps. `website/build/build_site.py` (moved from the PDF skill's `build_html_report.py`) generates `index.html`, `data/charts.js`, `data/geo.js` (map geometry, one `<path>` per region, shared by all maps via `<use>`; the `<use>` of each map and its CSV are in `window.MAPAS` in `data/charts.js`, inserted by `js/charts.js` on load — `specs/2026-09-28_melhorias_site`) and `assets/images/basemap-*`/`ipp-logo-*`; `css/` and `js/` are **hand-edited static files**, not generator strings. Generated output is committed (CI has no `tabelas_finais/`, so it only copies). **Distinct pipeline and visual identity from `relatorio/analise_primeira_infancia.pdf`** — don't mix their conventions. Static-site rules (relative lowercase paths, hash-only routes, no `fetch`, only html/css/js/svg/png/jpg/ico/woff2 published — fonts are self-hosted, no third-party requests) and the size budget (the generator warns above 1 MB `index.html` / 2 MB site) are in `website/README.md`. `*.png`/`*.svg` are gitignored globally; `!/website/assets/**` keeps the site's assets tracked. Narrow screens (`specs/2026-09-28_website_mobile`): every tablet/phone rule is in `css/mobile.css` and charts in narrow containers are redrawn at real width by `js/charts.js` — the desktop (≥ 1100 px) must stay pixel-identical, checked by screenshot comparison before committing.
- `relatorio/` — the published PDF (`analise_primeira_infancia.pdf`, copied there only by `gera_latex.py --publicar`; **PDF, decks and curation DOCX are gitignored since 2026-10-26 and published as assets of a GitHub Release** — the site's download link is `releases/latest/download/analise_primeira_infancia.pdf`, so a new PDF only reaches readers after a new Release; never commit them back, `specs/2026-10-26_limpeza_historico`), `latex/` (LaTeX source: hand-edited `relatorio.tex`/`estilo.sty`/`pretextual/`/`fontes.bib`, generated `gerado/`, gitignored `_build/`), the sources inventory (`inventario_fontes.md/.csv`, for the team), `textos_curados.json` (curated text of the **site only** since 2026-11-05; the PDF's text is in `latex/capitulos/*.tex`), `textos_eixos.md` (the eixos' findings/opening/synthesis, written by hand and imported into the JSON by `curadoria/importa_textos_eixos.py`) and `controle_revisao.json` (review history). **No more DOCX curation** (`specs/2026-11-05_versao_final_site` R6): the export/sync/Google-Docs scripts were removed (git tag `rodada/curadoria_docx`); old DOCX files may still be on disk, gitignored and unused. `publicacao.json` holds the publication switches: `site_em_desenvolvimento` (site's yellow strip), `pdf_em_desenvolvimento` (PDF watermark + cover label) and `link_pdf_no_site` (the banner's PDF button, off until the final report's Release) — separate since 2026-11-05; flip them there and rebuild what changed. `relatorio/index.html` no longer exists (replaced by `website/`).
- `apresentacao/` — **frozen since 2026-11-05: decks are no longer maintained** (`specs/2026-11-05_fechamento_pendencias`
  D7; don't regenerate or update them). The 30-slide deck (Marp, `specs/2026-09-28_apresentacao`): one source file `apresentacao.md`
  (numbers `{{n:...}}` computed from `tabelas_finais/` by `build/numeros.py`, figures `fig:<name>` from
  `visualizacoes/`/`mapas/`, conditional blocks), built by `python apresentacao/build/gera_apresentacao.py`
  (`--publicar` copies the PPTX/PDF to `apresentacao/`, gitignored — publish them in the Release); variants in `apresentacao/variantes/`. See `apresentacao/README.md`.
- `docs/especificacao_projeto.md` — the functional/technical specification of the whole project (products, eixos and
  indicators, sources, requirements, architecture, rules, processes, how to run). Update it when a round changes
  something it describes (its §11 lists what to check).
- `.env.example` — template of `.env` (CTPE database keys read by `connect_db_ctpe`); `.env` itself is gitignored.
- `ROADMAP.md` (root) — the single roadmap (in progress → prioritized queue → backlog by theme → done); `specs/roadmap.md` and `website/ROADMAP.md` were merged into it on 2026-09-25. Update it when a round opens or closes.
- `revisao_casa_civil/` — local-only, gitignored: external reviews of the PMPIA plan (with people's names); never commit it. It, the old CadÚnico counts below 20 and all generated binaries were removed from the whole git history on 2026-10-26 (`specs/2026-10-26_limpeza_historico`; every commit hash changed — anyone with an older clone must re-clone, never push from it).
- `specs/exclusoes.md` — hand-edited list of what the team excluded from the PDF/site/figures, why, and how to restore it. Check it before re-adding an indicator.
- `.github/workflows/deploy-relatorio.yml` — GitHub Pages deploy of `website/`: automatic on push to `main` plus manual `workflow_dispatch` (explicit include list, excludes `build/`; fails if a non-static file type slips in). Not the PDF. **`main` is the published site and `staging_main` the test environment** (constitution §7, since 2026-11-06): `main` only receives a merge of `staging_main` with the user's explicit OK; Pages publishes via Actions and the `github-pages` environment accepts only `main`; `demo` is no longer published. `.github/workflows/confere-site.yml` runs `website/build/confere_publicacao.py` on PRs to `staging_main`/`main` and pushes to `staging_main` (checks only, publishes nothing).
- `specs/` — the project's spec-driven workflow. `specs/constitution.md` (non-negotiable
  project-wide rules), `specs/tech-stack.md` (what's used and why, including rejected
  alternatives), and one directory per
  feature/planning round (`specs/2026-09-08_mortalidade-ap`, `specs/2026-09-09_maps-and-ibge`, `specs/2026-09-09_visual-identity`,
  `specs/2026-09-14_relatorio-interativo`, ...), each with `plan.md`, `specification.md`/`specs.md`,
  `tasks.md`, `validation.md`. **Read `specs/constitution.md` first** — check the relevant
  `specs/<round>/` dir and `relatorio/specs.md` (the interactive report's own change history)
  for prior design decisions and *why* before changing related code; several document
  multi-round iteration histories with rejected approaches that shouldn't be re-tried without
  new instruction. Before a risky change or incorporating outside work (e.g. merging another
  branch), open a new `specs/<AAAA-MM-DD>_<name>/` round and summarize the plan before executing.
  Round folders are prefixed with the date the round was opened (first commit of its files), so
  `ls specs/` lists them in chronological order; git branches keep the bare name (`spec/<name>`). After the round is
  merged into `staging_main`, its branch may be deleted (user's OK) once its tip is kept as an annotated tag
  `rodada/<name>` (`git tag -l 'rodada/*'`; done for 15 branches on 2026-09-28 and 17 on 2026-10-26, incl. the unmerged `deck_familia_moradia` and `waleska-analise-primeira-infancia`) — see `specs/constitution.md` §7.
- `.claude/skills/` — see Commands above.

### Working with `dados_locais/geo/`

Reference boundary layers for choropleths, all committed to git despite
living under `dados_locais/`:
- `limite_bairros_rio.geojson` — 166 bairros (Data.Rio/IPP), `codbairro` key, carries `area_plane` (AP) and `cod_rp` (RP, keep as string) natively.
- `limite_ap_saude_rio.geojson` — 10 CAP health-district polygons (SMS-Rio), `cod_ap_sms` key.
- `limite_uf_brasil.geojson` — all 27 Brazilian states (IBGE), for context overlay.
- `limite_municipios_rj.geojson` — 92 RJ-state municipalities (IBGE), for neighbor labeling.

See `.claude/skills/generate_map/SKILL.md` for the full iteration history and
reasoning behind the current choropleth styling (basemap provider choice,
legend/colorbar placement, footnote conventions) before changing any of it —
several past "obvious" fixes were tried and reverted for documented reasons.
