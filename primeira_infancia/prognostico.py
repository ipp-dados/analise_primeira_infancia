# -*- coding: utf-8 -*-
"""### 🔮 Prognóstico 2026-2036 (apêndice do relatório)

Projeções do apêndice de prognóstico (specs/2026-12-09_apendice_prognostico): Holt para população de 0 a 5 anos e
nascidos vivos (com validação retrospectiva), população por idade por coorte (D3), matrículas esperadas 2020-2022
(tendência da taxa de atendimento 2013-2019), matrículas para as metas de atendimento, cenário de óbitos de 0 a 5 anos
e cenários de taxa constante para a inadequação habitacional. Só cálculo: os gráficos ficam em `graficos`/`impressao`.
"""
import warnings

import numpy as np
import pandas as pd

__all__ = [
    'holt_valida_projeta',
    'linear_valida',
    'fatores_coorte',
    'populacao_coorte',
    'valida_coorte',
    'matriculas_esperadas',
    'metas_matriculas',
    'projeta_fator_constante',
    'cenarios_taxa_constante',
]


def _metricas(observado, previsto):
    obs, prev = np.asarray(observado, float), np.asarray(previsto, float)
    erro = obs - prev
    return {'mae': float(np.abs(erro).mean()), 'rmse': float(np.sqrt((erro ** 2).mean())),
            'mape': float((np.abs(erro) / obs).mean() * 100)}


def _holt(valores):
    from statsmodels.tsa.holtwinters import Holt
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')   # avisos de convergência do otimizador: o resultado é conferido na validação
        return Holt(np.asarray(valores, float), initialization_method='estimated').fit()


def holt_valida_projeta(serie, fim_treino, ano_fim):
    """Holt aditivo (nível + tendência, sem sazonalidade). `serie`: Series indexada por ano.
    Valida treinando até `fim_treino` e prevendo até o último ano observado; depois reajusta na série inteira e projeta
    até `ano_fim`. Devolve dict com `metricas` (MAE, RMSE, MAPE do teste), `alfa`/`beta` dos dois ajustes,
    `teste` (DataFrame ano, observado, previsto) e `projecao` (Series por ano)."""
    s = serie.dropna().sort_index()
    treino, teste = s.loc[:fim_treino], s.loc[fim_treino + 1:]
    m_val = _holt(treino.values)
    prev = m_val.forecast(len(teste))
    m = _holt(s.values)
    anos = list(range(int(s.index[-1]) + 1, ano_fim + 1))
    return {
        'metricas': _metricas(teste.values, prev),
        'alfa_validacao': float(m_val.params['smoothing_level']), 'beta_validacao': float(m_val.params['smoothing_trend']),
        'alfa': float(m.params['smoothing_level']), 'beta': float(m.params['smoothing_trend']),
        'teste': pd.DataFrame({'ano': teste.index, 'observado': teste.values, 'previsto': prev}),
        'projecao': pd.Series(m.forecast(len(anos)), index=anos, name=serie.name),
    }


def linear_valida(serie, fim_treino):
    """Tendência linear (mínimos quadrados) treinada até `fim_treino`, avaliada no restante da série."""
    s = serie.dropna().sort_index()
    treino, teste = s.loc[:fim_treino], s.loc[fim_treino + 1:]
    coef = np.polyfit(treino.index.astype(float), treino.values.astype(float), 1)
    return _metricas(teste.values, np.polyval(coef, teste.index.astype(float)))


def fatores_coorte(pop_idade, nascidos, ano):
    """f(a) = população de idade a no `ano` (Ripsa) ÷ nascidos vivos de `ano`−a (SINASC), a = 0..5.
    Resume sobrevivência, migração e a diferença entre as duas bases (a Ripsa corrige o sub-registro)."""
    return {a: float(pop_idade.loc[ano, f'populacao_idade_{a}'] / nascidos.loc[ano - a]) for a in range(6)}


def populacao_coorte(nascidos, fatores, anos):
    """População por idade simples: P(a, t) = NV(t−a) × f(a). `nascidos`: Series por ano (observados + projetados)
    que cubra t−5..t. Devolve DataFrame por ano com idade_0..idade_5, pop_0_a_3, pop_4_a_5, pop_0_a_5."""
    linhas = []
    for t in anos:
        linha = {'ano': t, **{f'idade_{a}': nascidos.loc[t - a] * f for a, f in fatores.items()}}
        linha['pop_0_a_3'] = sum(linha[f'idade_{a}'] for a in range(4))
        linha['pop_4_a_5'] = linha['idade_4'] + linha['idade_5']
        linha['pop_0_a_5'] = linha['pop_0_a_3'] + linha['pop_4_a_5']
        linhas.append(linha)
    return pd.DataFrame(linhas)


def valida_coorte(pop_idade, nascidos, fim_treino):
    """Validação fora da amostra da população por coorte, na mesma janela do Holt: fatores de `fim_treino`, nascidos
    observados até `fim_treino` e projetados por Holt (treinado até `fim_treino`) depois. Métricas contra a Ripsa."""
    nv = nascidos.dropna().sort_index()
    anos_teste = [a for a in pop_idade.index if a > fim_treino]
    proj = _holt(nv.loc[:fim_treino].values).forecast(max(anos_teste) - fim_treino)
    nv_val = pd.concat([nv.loc[:fim_treino], pd.Series(proj, index=range(fim_treino + 1, max(anos_teste) + 1))])
    prev = populacao_coorte(nv_val, fatores_coorte(pop_idade, nv, fim_treino), anos_teste)
    return _metricas(pop_idade.loc[anos_teste, 'populacao_0_a_5'].values, prev['pop_0_a_5'].values)


def matriculas_esperadas(mat, ini=2013, fim=2019, anos=(2020, 2021, 2022)):
    """Matrículas esperadas sem a pandemia: tendência linear da taxa de atendimento (matrículas ÷ população) de
    `ini`-`fim`, aplicada à população observada de cada ano (método das planilhas da equipe, reproduzido exatamente).
    `mat`: tabelas_finais/matriculas_0_a_5_por_ano.csv indexada por ano. Lacuna = esperado − observado;
    déficit positivo = max(0, lacuna)."""
    linhas = []
    for faixa in ('0_a_3', '4_a_5'):
        taxa = mat.loc[ini:fim, f'matriculas_{faixa}'] / mat.loc[ini:fim, f'populacao_{faixa}']
        coef = np.polyfit(taxa.index.astype(float), taxa.values, 1)
        for ano in anos:
            esperado = np.polyval(coef, ano) * mat.loc[ano, f'populacao_{faixa}']
            obs = mat.loc[ano, f'matriculas_{faixa}']
            linhas.append({'ano': ano, 'faixa': faixa, 'observado': obs, 'esperado': esperado,
                           'lacuna': esperado - obs, 'deficit': max(0.0, esperado - obs)})
    return pd.DataFrame(linhas)


def metas_matriculas(pop, taxas_referencia, metas):
    """Por ano e faixa: referência = população × taxa observada no ano-base; necessárias = população × meta;
    adicionais = max(0, necessárias − referência). `pop`: DataFrame com ano, pop_0_a_3, pop_4_a_5."""
    out = pop[['ano']].copy()
    for faixa in ('0_a_3', '4_a_5'):
        out[f'pop_{faixa}'] = pop[f'pop_{faixa}']
        out[f'referencia_{faixa}'] = pop[f'pop_{faixa}'] * taxas_referencia[faixa]
        out[f'necessarias_{faixa}'] = pop[f'pop_{faixa}'] * metas[faixa]
        out[f'adicionais_{faixa}'] = (out[f'necessarias_{faixa}'] - out[f'referencia_{faixa}']).clip(lower=0)
    for medida in ('pop', 'referencia', 'necessarias', 'adicionais'):
        out[f'{medida}_0_a_5'] = out[f'{medida}_0_a_3'] + out[f'{medida}_4_a_5']
    return out


def projeta_fator_constante(base, fator, ano_base, ano_fim):
    """V(t) = base × fator^(t − ano_base), t = ano_base..ano_fim."""
    anos = range(ano_base, ano_fim + 1)
    return pd.Series([base * fator ** (t - ano_base) for t in anos], index=list(anos))


def cenarios_taxa_constante(base, taxas, ano_base, ano_fim):
    """Um cenário por taxa anual r: V(t) = base × (1 + r)^(t − ano_base). `taxas`: {nome do cenário: r}."""
    return pd.DataFrame({nome: projeta_fator_constante(base, 1 + r, ano_base, ano_fim) for nome, r in taxas.items()}) \
        .rename_axis('ano').reset_index()
