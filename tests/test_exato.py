from math import comb
import unittest

import numpy as np

from torico.exato import censo_d3, censo_sindrome, custos, massas, riscos_d3
from torico.matching import criar_decodificador, matrizes, observar
from torico.rede import Toro


class TesteExato(unittest.TestCase):
    def test_censo_total_e_colunas_binomiais(self):
        dados = censo_d3()
        self.assertEqual(int(dados.sum()), 262144)
        total = dados.sum(axis=(0, 1))
        esperado = np.array([[comb(9, h) * comb(9, v) for v in range(10)] for h in range(10)])
        np.testing.assert_array_equal(total, esperado)
        for s in range(512):
            self.assertEqual(int(dados[s].sum()), 0 if s.bit_count() % 2 else 1024)

    def test_enumera_por_plaquetas_com_mesmos_resultados_da_varredura_total(self):
        for s in range(512):
            if s.bit_count() % 2 == 0:
                np.testing.assert_array_equal(censo_sindrome(Toro(3), s), censo_d3()[s])

    def test_massa_e_risco(self):
        for ph, pv in [(0.01, 0.01), (0.1, 0.1), (0.07, 0.2)]:
            self.assertAlmostEqual(float(massas(censo_d3(), ph, pv).sum()), 1)
            resultados = riscos_d3(ph, pv)
            self.assertGreater(resultados["ml"], 0)
            self.assertLessEqual(resultados["ml"], resultados["mw"] + 1e-14)

    def test_emparelhamento_tem_custo_minimo_para_cada_sindrome_d3(self):
        toro = Toro(3)
        ph, pv = 0.08, 0.17
        h, f = matrizes(toro)
        tabela = custos(censo_d3(), ph, pv)
        inteiros = np.array([s for s in range(512) if s.bit_count() % 2 == 0])
        sindromes = ((inteiros[:, None] >> np.arange(toro.vertices)) & 1).astype(np.uint8)
        cadeia = criar_decodificador(toro, ph, pv, observaveis=False).decode_batch(sindromes)
        predicted = criar_decodificador(toro, ph, pv).decode_batch(sindromes)
        np.testing.assert_array_equal((h @ cadeia.T).T % 2, sindromes)
        np.testing.assert_array_equal((f @ cadeia.T).T % 2, predicted)
        classes = predicted[:, 0] + 2 * predicted[:, 1]
        np.testing.assert_allclose(tabela[inteiros, classes], tabela[inteiros].min(axis=1))

    def test_observacao_vetorial_concorda_com_bits_da_geometria(self):
        toro = Toro(7)
        erros = np.random.default_rng(55).integers(0, 2, size=(200, 2, 7, 7), dtype=np.uint8)
        sindromes, observaveis = observar(erros)
        for e, s, c in zip(erros, sindromes, observaveis, strict=True):
            erro = sum(int(bit) << k for k, bit in enumerate(e.ravel()))
            sindrome = sum(int(bit) << k for k, bit in enumerate(s))
            classe = int(c[0]) + 2 * int(c[1])
            self.assertEqual(toro.medir(erro), (sindrome, classe))
