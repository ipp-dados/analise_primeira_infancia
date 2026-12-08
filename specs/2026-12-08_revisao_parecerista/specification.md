# Revisão do parecerista no relatório PDF

Status: **implementada em 2026-12-08** (branch `spec/revisao_parecerista`; OK do usuário na tabela e em D1-D3). Falta compilar o PDF (V3): esta máquina não tem as saídas do pipeline nem o XeTeX — fica para a rodada B.

## 1. Origem

PDF do relatório (175 páginas) anotado por uma parecerista da SMAS e recebido em 2026-12-08: 8 destaques com
comentário. O PDF anotado fica fora do repositório (tem o nome da parecerista); aqui só o conteúdo dos comentários.
Extração: anotações lidas do PDF (`/Subtype /Highlight`, `/Contents`), trecho destacado recuperado pela posição das
palavras (`pdftotext -bbox` × `/QuadPoints`).

## 2. Escopo

Só o PDF (decisão do usuário, 2026-12-08): capítulos e pré-textuais editados à mão em `relatorio/latex/` e
`fontes.bib`. Site, `analise.py`, figuras e `specs/estrutura_eixos.md` ficam para a rodada de amanhã (parte B:
capítulo final + pipeline + conferência final do relatório e do site), salvo decisão contrária em D1.

## 3. Comentários e mudanças

Página = página do PDF anotado (física, não o número impresso).

| # | Pág. | Trecho destacado | Comentário | Onde está | Mudança proposta | Replicar em outros pontos do PDF? |
|---|---|---|---|---|---|---|
| C1 | 13 | Siglas: "AP — Área de Planejamento **(IPP)**" | Retirar IPP | `pretextual/siglas.tex:3` | "Área de Planejamento" | Não. O outro "(IPP)" do PDF é o nome do instituto na contracapa (`contracapa.tex:17`), correto. |
| C2 | 13 | Siglas: "CTPE — Base municipal de onde foi extraído o CadÚnico (nome por extenso a confirmar)" | A base consultada é da SMAS no data lake, recorte do CadÚnico para o município; "CTPE" parece o antigo nome da coordenadoria. Tiraria. | `pretextual/siglas.tex:7`; `fontes.bib:122,126` (`mds_cadunico`) | Tirar a sigla CTPE. Na referência do CadÚnico, `howpublished` passa a "Base da SMAS no data lake municipal, recorte do município do Rio de Janeiro, julho de 2026 (partição de 10 jul. 2026)" e o campo `conferir` sai (respondido). Acrescentar a sigla SMAS (Secretaria Municipal de Assistência Social — nome a confirmar). | **Sim, na referência bibliográfica** (`fontes.bib`: única outra ocorrência de "CTPE" no PDF). Fora do PDF (fica para B): fonte das figuras/site "CadÚnico (extração CTPE)" em `analise.py:476`, `primeira_infancia/cadunico.py:114` e notas `analise.py:1016,1151`. |
| C3 | 13 | Siglas: "EPI — **Programa de imunizações**" | EPI Rio, nas referências, é o Observatório Epidemiológico da cidade do Rio de Janeiro, da SMS. | `pretextual/siglas.tex:9` | "EPI Rio — Observatório Epidemiológico da Cidade do Rio de Janeiro (SMS-Rio)" | Não. A referência (`fontes.bib:107-109`) já diz "EPI Rio" e "Superintendência de Vigilância em Saúde"; não há "EPI" no texto corrido. |
| C4 | 18 | Introdução: "a Secretaria de Saúde e sua **Secretaria de Vigilância Sanitária**." | Mudar para Superintendência de Vigilância em Saúde | `capitulos/00_introducao.tex:10` | "…em especial a Secretaria Municipal de Saúde e sua Superintendência de Vigilância em Saúde." ("Municipal" acrescentado para casar com a sigla SMS-Rio — ver D2) | Não: única ocorrência. |
| C5 | 22 | Introdução: "As estimativas Ripsa/MS permitem **estimar** a evolução anual…" | projetar | `capitulos/00_introducao.tex:46` | "permitem projetar" | Não no PDF: os outros "estimativa(s)"/"estimada" (00_introducao:44,46,48; 01_prioridade:216,218; 02_inclusao:30) são o nome do produto Ripsa ou outro sentido. A mesma frase está na nota de curadoria do site (`analise.py:427`, texto do site) — fica para B. |
| C6 | 37 | Título da seção 2.7: "Mortalidade infantil por causas evitáveis **(0 a 6, 7 a 27, 28 a 364 dias)**" | Mudar o título para "mortalidade na primeira infância" e tirar o período do final (vai até 1 ano), pois a análise vai até 5 anos | `capitulos/01_prioridade.tex:98` | "Mortalidade na primeira infância por causas evitáveis" | **Sim:** (a) seção 2.8 (`01_prioridade.tex:158`) "Mortalidade infantil por causas evitáveis, por tipo de causa (grupo/subgrupo CID-10)" também cobre 1 a 4 e < 5 anos (figuras das linhas 192-206) → "Mortalidade na primeira infância por causas evitáveis, por tipo de causa (grupo/subgrupo CID-10)"; (b) o apêndice gerado repete os dois títulos antigos na lista de tabelas digitais (vêm de `specs/estrutura_eixos.md:165,186`, que também é o título no site) — ver D1. Mantêm "infantil": seções/figuras de fato de menores de 1 ano (taxa de mortalidade infantil 0-364 dias, raça/cor). |
| C7 | 56 | "forte presença do CadÚnico **entre as crianças da primeira infância**" | forte presença de crianças na primeira infância no CadÚnico | `capitulos/01_prioridade.tex:218` | "Esse resultado mostra a forte presença de crianças na primeira infância no CadÚnico, no município." | Não: única ocorrência. |
| C8 | 56 | "crianças no **Cadúnico**" | Seguir a padronização CadÚnico | `capitulos/01_prioridade.tex:224` | "CadÚnico" | **Sim:** 13 legendas de figura começam por "CADÚNICO:" (01_prioridade ×8, 03_familia_e_cuidados ×2, 07_moradia ×2, 02_inclusao ×1; aparecem também na Lista de gráficos) → "CadÚnico:". Os títulos de seção em caixa alta ("…NO CADÚNICO…") são o estilo do abnTeX2, ficam. Nenhuma outra grafia "Cadúnico/Cadunico" no texto do PDF. |

## 4. Decisões pedidas ao usuário

- **D1** — C6(b): o apêndice só muda se o título mudar em `specs/estrutura_eixos.md`, o que também muda o título no
  site. Opções: (i) mudar o crosswalk hoje (o site pega no rebuild de amanhã); (ii) deixar o apêndice com o título
  antigo até amanhã. Proposta: (i).
- **D2** — C4: acrescentar "Municipal" ("Secretaria Municipal de Saúde") ou mudar só o que a parecerista pediu.
  Proposta: acrescentar.
- **D3** — C2: nome por extenso da SMAS para a lista de siglas ("Secretaria Municipal de Assistência Social"?) —
  confirmar com a equipe/parecerista.

**Respostas do usuário (2026-12-08):** D1 (i), D2 sim, D3 sim. E uma regra: **CTPE é o banco local do projeto,
não uma fonte** — o texto publicado cita sempre a fonte real (SMAS, SMS…). As figuras e o site ainda dizem
"extração CTPE" (`analise.py:476`, `primeira_infancia/cadunico.py:114`): corrigir na rodada B, que roda o pipeline.

## 5. Acréscimo pedido pelo usuário: seção 1.4 "Notas sobre o projeto e metodologia"

Pedido em 2026-12-08 (antecipa parte do item C do ROADMAP): até 2 páginas de notas metodológicas sobre os
tratamentos dos dados. Texto novo em `capitulos/00_introducao.tex` (~760 palavras, ~2 páginas), em parágrafos:
fontes e recortes (filtro de residência do Tabnet, `specs/2026-09-30_filtro_residencia_tabnet`; CadÚnico da SMAS;
cadastro ≠ população), unidades territoriais (código do bairro, RA/RP/AP, CAP ≠ AP, CEP → bairro), taxas e
denominadores (‰ NV, violência por mil crianças, Ripsa × Censo 2022, soma de numerador/denominador), causas
evitáveis (classificação do Tabnet/TabWin, faixas de idade), valores atípicos (teto de cor no P95 quando o máximo
passa de 1,05 × P95, `primeira_infancia/impressao.py` `_a4_mapa`; Alto da Boa Vista na inadequação,
`analise.py:1131`; Tukey 1,5 × IIQ só no site, `website/build/build_site.py` `remove_outliers_tukey`), proteção de
dados (`agrega_bairros_pequenos`), leitura dos gráficos (base zero, baixo peso, classes × escala contínua).
Cada afirmação foi conferida no código ou na spec citada; a faixa etária e os denominadores já estão em
"Como ler este relatório" e são citados por referência (rótulo novo `sec:como-ler`).

Coerência: o item "Proteção de dados" de `textual/como_ler.tex` dizia que as células pequenas "aparecem vazias" — por
bairro, desde `specs/2026-09-29_privacidade_cadunico`, elas são agregadas; o texto passou a dizer isso e remete à 1.4.

Fica para o item C (depois de B): a metodologia do capítulo de conclusão.

A conferir: o nome exato da classificação de evitabilidade usada pelo Tabnet/TabWin da SMS-Rio (o texto não cita a
lista por nome).
