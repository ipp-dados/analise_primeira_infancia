# VALIDATION — Versão final do site e do relatório (2026-11-05)

## Feito (Blocos 1 e 2)

| Verificação | Resultado |
|---|---|
| Lorem no site | 0 (`grep -i lorem website/index.html`) |
| Lorem no PDF | 0 ("0 textos em lorem" no `gera_latex.py`) |
| Textos importados | 36 do DOCX de 05/11 (números conferidos), 17 de abas, 2 da Introdução dividida, 21 de eixo |
| Site no navegador | Edge, 1366 e 390 px: sem erro de console, sem rolagem horizontal, em todas as abas |
| Dados faltantes | 8 itens em `docs/dados_faltantes.csv`, iguais ao documento para gestores |

## Critérios de aceite (Blocos 3 a 9)

| # | Critério | Resultado |
|---|---|---|
| V1 | Banner com a foto servida pelo próprio site, crédito visível com links, contraste AA, celular sem quebra | ✅ T3.1-T3.4 (2026-11-05); achado do T8.3: crédito da foto pouco legível sobre a imagem no desktop → ROADMAP |
| V2 | Mapa de referência: 3 camadas, nomes por botão, nome no hover, tabela para baixar; figura A4 no PDF | ✅ T4.1-T4.3 |
| V3 | Rodapé sem e-mail; todos os links respondem (HTTP 200/301) | ✅ T3.3-T3.4; SIDRA e Unsplash conferidos à mão pelo usuário (2026-11-06) |
| V4 | Sem faixa "em desenvolvimento" no site e sem marca d'água no PDF | ⚠️ Parcial, por decisão (D13): site sem faixa; PDF segue com a marca d'água (`pdf_em_desenvolvimento: true`) → ROADMAP |
| V5 | PDF a partir de `capitulos/*.tex`: mesmo conteúdo do PDF de referência (fora capa e folha de rosto); 0 referências indefinidas; checagem de rótulos passa | ✅ T5.1-T5.4 (174 páginas, mesmo texto do PDF de referência) |
| V6 | Capa e folha de rosto novas conferidas em PNG | ✅ T5.5; capa definitiva (opção D) e contracapa em 2026-11-10 (`bba14dc`) |
| V7 | Nenhum script DOCX no repositório; tag `rodada/curadoria_docx` existe; skills e docs sem DOCX; `confere_textos.py` roda | ✅ T6.1-T6.3 |
| V8 | `gh` instalado e autenticado; Release criada com o PDF; link do site para `releases/latest` funciona | ✅ T7.1, T9.3 (Release `v0.35.0`, link `releases/latest/download/...` 200) |
| V9 | Deploy automático em push na `main`; checagem em PR/push para `staging_main` passa | ✅ T7.3, T9.2 |
| V10 | Teste completo (todas as abas, pills, mapas, downloads, links) desktop e celular, com capturas | ✅ 2026-11-06, Edge/Playwright 1366 e 390 px (`teste_t83/`): 8 abas, 0 erro de console/página/requisição, sem rolagem horizontal, nenhum gráfico/mapa vazio, pills 93/67 cliques sem erro, 151/151 CSV (96 em variantes ocultas por pill/outlier), 0 âncora quebrada, deep link do SISVAN abaixo da barra; 11/13 links externos 200, SIDRA e Unsplash bloqueiam robôs e foram conferidos à mão pelo usuário (ok). Capturas fora do git (`*.png` ignorado) |
| V11 | Site publicado a partir da `main`; constituição §7 e `CLAUDE.md` atualizados | ✅ T9.4-T9.5 (só a `main` no ambiente `github-pages`, conferido pelo usuário em 2026-11-06) |
