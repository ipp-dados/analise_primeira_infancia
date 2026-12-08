# Validação — revisão da parecerista

| # | Critério | Resultado |
|---|---|---|
| V1 | Cada comentário C1-C8 aplicado no ponto indicado, e as réplicas da §3 também | ✅ substituições com contagem exata (script falha se o trecho não aparece o número esperado de vezes): siglas ×4, `fontes.bib` ×2, introdução ×2, títulos 2.7/2.8, frase C7, "Cadúnico", 13 legendas "CadÚnico:", 2 títulos do crosswalk |
| V2 | Nenhuma ocorrência restante nos fontes do PDF de "CTPE", "Cadúnico", "}{CADÚNICO:", "Vigilância Sanitária", "Mortalidade infantil por causas evitáveis" | ✅ `grep` em `relatorio/latex/{capitulos,textual,pretextual,fontes.bib}` |
| V3 | PDF compila; `confere_capitulos` sem problemas; busca de texto no PDF novo | ⏳ pendente — esta máquina (Linux) não tem `tabelas_finais/`, `visualizacoes/a4/`, `mapas/a4/` nem XeTeX; fazer na rodada B, depois do pipeline |
| V4 | Chaves `{}` balanceadas nos arquivos editados; `\ref{sec:como-ler}` e `\ref{sec:notas-metodologia}` com rótulo | ✅ |
| V5 | Seção 1.4 com até 2 páginas extras | ✅ ~760 palavras (abnTeX2, 12 pt, entrelinha 1,5: ~2 páginas); conferir no PDF compilado (V3) |
| V6 | Site: renomear os títulos no crosswalk muda o id da seção (deep link) e o título no site | ⏳ conferir no rebuild do site na rodada B |
