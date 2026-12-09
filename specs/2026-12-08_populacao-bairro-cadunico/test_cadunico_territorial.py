"""Testes locais da preparação territorial do CadÚnico."""

import unittest

import pandas as pd

from primeira_infancia.cadunico import (
    agrega_bairros_pequenos,
    concilia_bairros_oficiais_cadunico,
    suprime_celulas_pequenas,
)


class CadUnicoTerritorialTest(unittest.TestCase):
    def setUp(self):
        self.criancas = pd.DataFrame({
            'id_pessoa': [1, 1, 2, 3, 4, 5, 6, None, 9, 10],
            'id_familia': ['a', 'a', 'b', 'c', 'd', 'e', 'f', None, 'z', 'a'],
            'idade': [0, 4, 5, 4, 5, 4, 5, 5, 4, 6],
        })
        familias = pd.DataFrame({
            'id_familia': ['a', 'a', 'b', 'c', 'c', 'd', 'e', 'f', None],
            'cep': ['001', '001', '002', '003', '001', None, '004', '005', '001'],
        })
        ponte = pd.DataFrame({
            'cep': ['001', '001', '002', '002', '003', '005', '006', None],
            'codigo_bairro': [10, 10, 10, 20, 20, 99, 20, 10],
        })
        self.atribuicao, self.auditoria = concilia_bairros_oficiais_cadunico(
            self.criancas, familias, ponte, [10, 20, 30],
        )

    def test_preserva_grao_e_isola_ambiguidades(self):
        pd.testing.assert_frame_equal(self.atribuicao[self.criancas.columns], self.criancas)
        self.assertEqual(self.atribuicao['situacao_bairro'].tolist(), [
            'correspondencia', 'correspondencia', 'ponte_ambigua', 'cep_familiar_conflitante',
            'sem_cep_familiar', 'sem_correspondencia', 'codigo_fora_da_malha', 'sem_id_familia',
            'sem_cep_familiar', 'correspondencia',
        ])
        self.assertEqual(self.atribuicao['codbairro'].dropna().tolist(), [10, 10, 10])
        for chave in ('pares_familia_cep_repetidos', 'pares_cep_codigo_repetidos',
                      'familias_com_cep_conflitante', 'ceps_com_codigo_ambiguo',
                      'linhas_sem_id_pessoa', 'repeticoes_de_id_pessoa'):
            self.assertEqual(self.auditoria[chave], 1)

    def test_concilia_faixas_cobertura_e_familias_distintas(self):
        por_faixa = self.auditoria['por_faixa']
        for faixa, esperado in [('0-4', [5, 4]), ('0-5', [9, 7])]:
            linhas = por_faixa.loc[faixa]
            self.assertEqual(linhas.loc['total'].tolist(), esperado)
            self.assertEqual(linhas.drop('total').sum().tolist(), esperado)
            self.assertEqual(linhas.loc['correspondencia'].tolist(), [2, 1])
        self.assertEqual(self.auditoria['bairros_na_malha'], 3)
        self.assertEqual(self.auditoria['bairros_na_ponte'], 2)
        self.assertEqual(self.auditoria['bairros_com_criancas_0_a_5'], 1)

    def test_supressao_vigente_no_limite(self):
        base = pd.DataFrame({'casos': [0, 19, 20]})
        protegido = suprime_celulas_pequenas(base, 'casos', ['casos'])
        self.assertEqual(protegido['suprimido'].tolist(), [True, True, False])
        self.assertEqual(protegido['casos'].dropna().tolist(), [20])
        self.assertEqual(base['casos'].tolist(), [0, 19, 20])

    def test_protecao_por_ra_ap_municipio_e_residual(self):
        regioes = pd.DataFrame({
            'codbairro': range(1, 8), 'codra': [1, 1, 2, 3, 4, 5, 6],
            'ra': ['Um', 'Um', 'Dois', 'Tres', 'Quatro', 'Cinco', 'Seis'],
            'ap': ['1', '1', '2', '2', '3', '4', '4'],
        })
        base = pd.DataFrame({
            'codbairro': range(1, 8), 'bairro': list('ABCDEFG'),
            'casos': [19, 1, 10, 10, 10, 10, 20], 'base': [40, 1, 20, 20, 20, 20, 39],
        })
        protegido = agrega_bairros_pequenos(
            base.iloc[:6], ['casos', 'base'], ['base'], pares=[('casos', 'base')], regioes=regioes,
        )
        conjuntos = protegido[protegido['codbairro'].isna()].set_index('bairro')
        self.assertEqual(conjuntos['casos'].to_dict(), {
            'Demais bairros da RA Um': 20, 'Demais bairros da AP 2': 20, 'Demais bairros': 20,
        })
        self.assertTrue(protegido.loc[protegido['codbairro'].notna(), 'casos'].isna().all())
        residual = agrega_bairros_pequenos(
            base.iloc[6:], ['casos', 'base'], ['base'], pares=[('casos', 'base')], regioes=regioes,
        )
        self.assertTrue(residual['suprimido'].all())
        self.assertTrue(residual['casos'].isna().all())
