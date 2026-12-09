# Handoff — 2026-12-09, rodada B (apêndice de prognóstico e revisão geral)

## Estado

- Branch `spec/apendice_prognostico` (a partir de `staging_main` em `cdb2ec6`), **não mesclada**: merge em
  `staging_main` só com OK do usuário; `main` não recebe nada desde 2026-11-10. Spec, decisões D1-D7, conferência das
  planilhas e validação em `specs/2026-12-09_apendice_prognostico/`.
- **Feito:** apêndice "Prognóstico da primeira infância, 2026-2036" no PDF (Apêndice I, p. 178-193); seção 🔮 no
  `analise.py` e módulo `primeira_infancia/prognostico.py` (`statsmodels` novo em `requirements.txt`); revisão de dados
  (todos os números dos capítulos batem com `tabelas_finais/`) e de texto; fonte "CTPE" → SMAS no crosswalk e no código;
  "Maria Beatriz Norbert" no expediente; PDF compilado e conferido (pendência V3/T4 da rodada A resolvida).
- **Pipeline:** `analise.py` rodou inteiro **sem a seção CadÚnico** — as 101 tabelas anteriores ficaram idênticas.
  A silver do CadÚnico já está na partição **2026-10-09**: não rodar a seção CadÚnico enquanto o relatório for de
  julho (regra do usuário: "usamos o recorte atual, de julho").
- Fontes do apêndice fora do git, na raiz: `apendice_prognóstico.docx` e `tabelas_apendice.zip` (planilhas). Não
  versionar; o único dado novo (óbitos SES-RJ) está em `dados_locais/mortalidade/obitos_0_a_5_ses_rj_2006_2025.csv`.

## Urgente (equipe do ETL do CadÚnico)

O dado pontual de deficiência de ago/2026 (25.995 crianças de 0 a 6) conta **crianças em famílias com pessoa com
deficiência**, não crianças com deficiência (teste no banco, V9). Handoff: `specs/2026-12-09_apendice_prognostico/
handoff_pipeline_cadunico.md`, cópia **não commitada** em `../Analise_cad_unico/handoffs/2026-12-09_primeira_infancia_deficiencia_urgente.md`
(branch `planning` daquele repositório tem notas do usuário não commitadas — commit lá só com OK). Pergunta também se
a partição de julho ainda pode ser reproduzida.

## Próximos passos

1. OK do usuário → merge em `staging_main`; tag `rodada/revisao_parecerista` (rodada A, falta desde 2026-12-08).
2. Site: `specs/2026-12-09_apendice_prognostico/handoff_site.md` (fontes SMAS, "projetar", títulos 2.7/2.8).
3. C — seção 1.4: acrescentar a metodologia do apêndice de prognóstico (resumo; o detalhe está no próprio apêndice).
4. PDF final v1.0.0 depois da revisão do usuário (`publicacao.json`, `--publicar`, Release).
5. A conferir pela equipe: URL e data de acesso da série de óbitos da SES-RJ (`fontes.bib`, campo `conferir`).
