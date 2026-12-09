# Validação — apêndice de prognóstico e revisão geral (2026-12-09)

| # | Verificação | Resultado |
|---|---|---|
| V1 | Reprodução das planilhas da equipe (Holt, linear, matrículas esperadas) | OK — statsmodels 0.15.0 reproduz exatamente: Holt dos nascimentos MAE 2.344 / RMSE 3.458; população 2036 233.969 (Holt direto); matrículas esperadas e déficits (23.780) idênticos. Nascidos vivos 2036: 36.941 × 36.957 da planilha (< 0,1%) |
| V2 | Correção por coorte (D3) validada fora da amostra | OK — MAPE 3,5% (coorte) × 3,8% (Holt direto) em 2021-2025; fatores f(a) de 2025 entre 0,998 e 1,081 |
| V3 | Números citados nos capítulos × `tabelas_finais/` (script de conferência, todos os capítulos) | OK — capítulos 00-08: todos os números têm correspondência (os 2 do cap. 3, 106.140 e 127.369, são somas por idade de `sidra_frequencia_escola_0_5_*_2022.csv`). Apêndice: os sem correspondência direta são diferenças conferidas à mão, a tabela externa (Honeycomb) e os valores da planilha citados para comparação |
| V4 | Seção "🔮 Prognóstico" sozinha (setup + seção) | OK — 11 CSV `prognostico_*`, 6 figuras de tela e 6 A4, manifesto atualizado |
| V5 | `analise.py` inteiro **sem** a seção CadÚnico (D6), kernel limpo, `roda_secoes.py sem_cadunico` | OK — sem erro; **as 101 tabelas que já existiam ficaram idênticas byte a byte** (md5 antes × depois); só os 11 `prognostico_*` são novos. Saídas do CadÚnico intactas (partição 2026-07-10) |
| V6 | PDF (`gera_latex.py`, sem `--publicar`) | OK — 193 páginas, 0 referências indefinidas, `confere_capitulos` sem problemas, 0 figuras sem variante A4; apêndice I nas p. 178-193. Overfull > 5 pt: 36 (não comparado com a rodada anterior) |
| V7 | Termos proibidos no texto do PDF (tabela da rodada A, §3) | OK — 0 ocorrências de "CTPE", "Cadúnico", "CADÚNICO:", "Vigilância Sanitária", "Mortalidade infantil por causas evitáveis"; "Maria Beatriz Norbert" 1, "Maria Norbert" 0 |
| V8 | Fontes CadÚnico no crosswalk e no código | OK — 0 "CTPE" em `specs/estrutura_eixos.md`; `fonte_cadunico`/`fonte_cadunico_com_particao` citam SMAS. As PNG de tela do CadÚnico **não** foram regeradas (D6): ainda dizem "extração CTPE" no rodapé; não são publicadas (PDF usa A4 sem fonte embutida, site usa o crosswalk) |
| V9 | Teste no banco da diferença de deficiência (D5, só leitura, só agregados) | Hipótese confirmada (crianças em famílias com pessoa com deficiência: 9.552 / 16.979 × 9.258 / 16.737 de agosto). Handoff: `handoff_pipeline_cadunico.md` |
| V10 | Site | **Não regerado** (fora do escopo): `handoff_site.md` |

Dependências: `statsmodels==0.15.0` acrescentado a `requirements.txt` e instalado no `analises_env`; `svgelements` e
`pymupdf` (já listados) instalados no `analises_env`, que não os tinha.
