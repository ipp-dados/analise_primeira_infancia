# Handoff — 2026-12-08 → rodada B (2026-12-09)

## Estado

- `staging_main` em `4ff4fca`, igual ao `origin`; árvore limpa. `main` **não** recebeu nada desde 2026-11-10: o site
  publicado é o anterior. `main` só recebe merge de `staging_main` com OK explícito do usuário (constituição §7).
- **A — revisão da parecerista (SMAS): feita e mesclada** em `staging_main` (`specs/2026-12-08_revisao_parecerista`;
  resumo em `alteracoes_revisao_parecerista_2026-12-08.txt`). 8 comentários aplicados só no PDF, com réplicas;
  seção 1.4 "Notas sobre o projeto e metodologia" ampliada (~760 palavras); "Como ler" coerente com a agregação de
  bairros pequenos. Branch `spec/revisao_parecerista` mantida (falta a tag `rodada/revisao_parecerista`).
- **O PDF ainda não foi compilado com essas mudanças** (V3/T4 da rodada A). A máquina Linux não tem `tabelas_finais/`,
  `visualizacoes/a4/`, `mapas/a4/`, pandas nem XeTeX (TeX Live 2026 em `~/texlive` sem o binário `xelatex`; abnTeX2
  instalado). Rodar na máquina de desenvolvimento (conda `analises_env` + `.env`) ou instalar XeTeX e um ambiente
  Python aqui.

## Plano do usuário (ordem)

1. **B (2026-12-09)** — numa rodada nova (`specs/2026-12-09_<nome>/`, branch `spec/<nome>`):
   - capítulo de conclusão novo no relatório (`relatorio/latex/capitulos/`, junto de `08_consideracoes_finais.tex`);
   - pipeline completo (`analise.py`, com `GERA_VARIANTE_A4`), depois `gera_latex.py` e o site (`build_site.py`);
   - conferência final do PDF e do site;
   - pendências que vieram de A:
     - fonte "CadÚnico (extração CTPE)" → SMAS nas figuras e no site (`analise.py:476`,
       `primeira_infancia/cadunico.py:114`, notas `analise.py:1016,1151`). **Regra: CTPE é o banco local, nunca a
       fonte citada**;
     - "estimar" → "projetar" na frase da Ripsa no texto do site (`analise.py:427` / `relatorio/textos_curados.json`);
     - títulos novos das seções 2.7/2.8 no site (vêm de `specs/estrutura_eixos.md`): conferir id/deep link;
     - compilar o PDF e conferir a tabela de `specs/2026-12-08_revisao_parecerista/specification.md` §3 no PDF novo
       (sem "CTPE", "Cadúnico", "CADÚNICO:", "Vigilância Sanitária", "Mortalidade infantil por causas evitáveis");
       conferir que a 1.4 ficou em ~2 páginas; marcar T4/V3/V5/V6 e criar a tag `rodada/revisao_parecerista`;
   - item 2 da lista de 2026-12-08: títulos das figuras PNG ainda com "0 a 5 anos" (D10 de
     `specs/2026-10-06_cadunico_inclusao_moradia`) — entra no mesmo pipeline.
2. **C (depois de B)** — seção 1.4: acrescentar a metodologia do capítulo de conclusão.
3. **Depois** — item 1 (pedido ao GitHub Support, avisar a equipe para reclonar, apagar o backup), item 3 (ROADMAP §3:
   Ripsa por bairro + filtro de cadastros do CadÚnico), item 4 (alertas de texto que dependem da equipe).

## A conferir

- Nome exato da classificação de evitabilidade usada pelo Tabnet/TabWin da SMS-Rio (a 1.4 não cita a lista por nome).
- Caixas abertas de rodadas antigas (`2026-09-29_demo`, `nova_estrutura` T6.3, `pendencias` T9.3, `apresentacao`
  T5.2): já resolvidas ou obsoletas (tags `rodada/*` existem); só falta marcar.
