"""Validação da série territorial com insumos locais e casos inválidos."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from primeira_infancia.populacao import (
    _CAMINHO_EXTRATO_RIPSA,
    carrega_populacao_ripsa,
    estima_populacao_anual_territorial,
)
from primeira_infancia.protecao import carrega_pop_0_4_bairro, taxa_por_mil


class PopulacaoTerritorialTest(unittest.TestCase):
    def setUp(self):
        with patch('primeira_infancia.populacao._consulta_tabnet_ripsa', side_effect=AssertionError):
            self.ripsa = carrega_populacao_ripsa()

    def test_cobertura_pesos_e_fechamento(self):
        bairro, ra, cap = estima_populacao_anual_territorial(self.ripsa)
        colunas = ['populacao_0_a_4', 'populacao_0_a_5']
        bruto = pd.read_csv(_CAMINHO_EXTRATO_RIPSA, dtype={'idade': str})
        esperado = pd.DataFrame({
            coluna: bruto[bruto['idade'].isin(map(str, range(limite + 1)))].groupby('ano')['populacao'].sum()
            for coluna, limite in zip(colunas, (4, 5))
        })
        censo = bairro.drop_duplicates('codbairro')
        sidra = pd.read_csv('dados_locais/ibge_sidra/Censo/tabela9606_populacao_geral.csv')
        municipal = sidra.loc[sidra['Idade (Código)'].between(6557, 6561), 'Valor'].sum()
        self.assertEqual(municipal - censo['pop_0_4'].sum(), 491)
        self.assertTrue((censo['peso_censo_2022'] > 0).all())
        self.assertAlmostEqual(censo['peso_censo_2022'].sum(), 1, delta=1e-12)
        np.testing.assert_allclose(censo['peso_censo_2022'], censo['pop_0_4'] / 310157, rtol=0, atol=0)
        valores_por_bairro = esperado.reindex(bairro['ano']).to_numpy() * (bairro[['pop_0_4']].to_numpy() / 310157)
        np.testing.assert_allclose(bairro[colunas], valores_por_bairro, rtol=0, atol=1e-10)
        for serie, chave, quantidade in [(bairro, 'codbairro', 166), (ra, 'codra', 33), (cap, 'cod_ap_sms', 10)]:
            with self.subTest(nivel=chave):
                self.assertFalse(serie.duplicated(['ano', chave]).any())
                self.assertEqual(serie['ano'].unique().tolist(), list(range(2000, 2026)))
                self.assertTrue(serie.groupby('ano')[chave].nunique().eq(quantidade).all())
                np.testing.assert_allclose(serie.groupby('ano')[colunas].sum(), esperado, rtol=0, atol=1e-6)

    def test_rejeita_bairro_ausente_ou_duplicado(self):
        censo = carrega_pop_0_4_bairro()
        duplicado = pd.concat([censo.iloc[:-1], censo.iloc[:1]], ignore_index=True)
        for entrada in (censo.iloc[:-1], duplicado):
            with self.subTest(linhas=len(entrada)):
                with patch('primeira_infancia.protecao.carrega_pop_0_4_bairro', return_value=entrada):
                    with self.assertRaisesRegex(ValueError, '166 bairros'):
                        estima_populacao_anual_territorial(self.ripsa)

    def test_rejeita_grade_incompleta_ou_duplicada(self):
        primeiro = self.ripsa.loc[self.ripsa['idade'].eq('0')].iloc[:1]
        for entrada in (self.ripsa.drop(primeiro.index), pd.concat([self.ripsa, primeiro])):
            with self.subTest(linhas=len(entrada)):
                with self.assertRaisesRegex(ValueError, 'grade'):
                    estima_populacao_anual_territorial(entrada)

    def test_rejeita_populacao_negativa_ausente_e_total_zero(self):
        for valor in (-1, np.nan, 0):
            with self.subTest(valor=valor):
                ripsa = self.ripsa.copy()
                ripsa.loc[ripsa['ano'].eq(2025), 'populacao'] = valor
                with self.assertRaisesRegex(ValueError, 'população'):
                    estima_populacao_anual_territorial(ripsa)

    def test_taxa_vigente_com_denominador_zero(self):
        taxa = taxa_por_mil(pd.DataFrame({'casos': [1], 'pop': [0]}), 'casos', 'pop')
        self.assertTrue(taxa['taxa_por_mil'].isna().all())
