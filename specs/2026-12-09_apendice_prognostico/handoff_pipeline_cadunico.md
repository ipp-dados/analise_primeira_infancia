# URGENT — primeira infância: disability counts don't match between the Aug/2026 ad hoc extraction and the Silver

From: `analise_primeira_infancia` (IPP, final report round `specs/2026-12-09_apendice_prognostico`), 2026-12-09.
Status: **needs an answer before the final PDF report is released.** Counts only (aggregates of the city); no rows,
CEPs or IDs were read or written.

## 1. The problem

The report uses two CadÚnico sources for children with disability, and they disagree by a factor of ~3:

| Source | Age band | Children with disability | With BPC |
|---|---|---|---|
| Ad hoc extraction, ref. **Aug/2026** (`deficiencia_cadunico_2026_08.csv`, made outside this ETL) | 0-3 / 4-6 | 9.258 / 16.737 (25.995) | 3.086 / 7.214 (10.300) |
| `silver_cadunico_pessoas`, partition **2026-07-10** (`tem_deficiencia = 'Sim'`) | 0-5 | 7.919 | family-level only: 1.530 of 6.335 families (24,2%) |

Age 6 doesn't explain it (removing 1/3 of the 4-6 group still leaves 20.416). The same Aug file also reports
401.074 "people with disability" and 210.241 families. CadÚnico doesn't move that much month to month (children 0-5:
194.019 in Jun → 200.784 in Jul, mostly the `'0-6'` → `'0-5'` regrouping), so this looks like a **definition or
filter difference**, not a real change.

## 2. What we tested (read-only, current Silver, partition 2026-10-09)

| Query | Oct/2026 Silver | Aug/2026 ad hoc |
|---|---|---|
| Children 0-3 / 4-6 with `tem_deficiencia = 'Sim'` | 2.561 / 9.415 | 9.258 / 16.737 |
| Children 0-3 / 4-6 **in families with any member** with `tem_deficiencia = 'Sim'` | **9.552 / 16.979** | 9.258 / 16.737 |
| Families with any member with disability | 217.119 | 210.241 |
| People with disability (all ages) | 231.663 | 401.074 |
| Children 0-3 / 4-6 in families with `familia_bpc_deficiente = 'Sim'` | 1.906 / 4.394 | BPC 3.086 / 7.214 |

**Hypothesis (strongly supported):** the Aug extraction counted *children living in a family with a person with
disability*, not *children with disability* (within 3% for both age groups and for families). The 401.074 "people"
is probably *everyone in those families*. The Aug **BPC by child** (3.086 / 7.214) is not reproduced by any Silver
field: BPC enters this ETL only as a family attribute (`bronze.py:115`, `seguranca.snas_bpc_deficiente`).

## 3. What we need from you

1. **Confirm the Aug/2026 definition** with whoever produced it: filter, unit (child vs. family member), cadastro
   status (only `Cadastrado`/active, or also outdated records?), and the field used for BPC.
2. **Is there a person-level BPC field** in the source (`seguranca` or another table)? If yes, consider exposing it
   in Silver (e.g. `pessoa_bpc_deficiente`) — the report can only say "the family receives BPC" today.
3. **Partition availability:** our report is frozen on partition **2026-07-10**; the Silver is now 2026-10-09 and
   Bronze keeps only the previous partition. Can July still be reproduced (snapshot/backup)? If not, tell us, so the
   report states that its CadÚnico numbers can't be regenerated.
4. **Sanity test** to add to the ETL (suggestion): per partition, log `tem_deficiencia = 'Sim'` for ages 0-5 and
   the count of children in families with `familia_com_pessoa_com_deficiencia = 'Sim'`, so the two concepts aren't
   confused again in downstream uses.

## 4. What the report does meanwhile

The PDF uses only July/Silver numbers (7.919 children; BPC as family attribute). The Aug ad hoc data stays out of the
PDF (project rule) and its prognosis of BPC demand was dropped. The Aug ad hoc tables still exist in
`analise_primeira_infancia/dados_locais/cadunico/` and in the frozen decks; they'll be marked with this finding.

Contact: primeira infância team (IPP/CPAP). Reply in this folder or in `analise_primeira_infancia` (`HANDOFF.md`).
