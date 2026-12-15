import unittest

import numpy as np

from torico.espacotempo import construir_grafo, ExperimentoTemporal, observar_rodadas
from torico.rede import Toro


class TesteEspacotempo(unittest.TestCase):
    def test_falha_de_medicao_aparece_duas_vezes_sem_classe(self):
        toro = Toro(3)
        erros = np.zeros((1, 4, 2, 3, 3), dtype=np.uint8)
        medicoes = np.zeros((1, 3, 9), dtype=np.uint8)
        medicoes[0, 1, 5] = 1
        dif, fim, real = observar_rodadas(erros, medicoes)
        self.assertEqual(dif.nonzero()[1].tolist(), [14, 23])
        self.assertFalse(fim.any())
        self.assertFalse(real.any())
        self.assertEqual(toro.vertices, 9)

    def test_grafo_coincide_com_observacao_vetorial(self):
        rng = np.random.default_rng(42)
        toro, t, n = Toro(4), 5, 100
        h, f = construir_grafo(toro, t, True)
        erros = rng.integers(0, 2, size=(n, t, 2, 4, 4), dtype=np.uint8)
        meds = rng.integers(0, 2, size=(n, t - 1, 16), dtype=np.uint8)
        diferencas, final, real = observar_rodadas(erros, meds)
        conjunto = np.concatenate([erros.reshape(n, -1), meds.reshape(n, -1)], axis=1)
        np.testing.assert_array_equal((h @ conjunto.T).T % 2, diferencas)
        np.testing.assert_array_equal((f @ conjunto.T).T % 2, real)
        np.testing.assert_array_equal(final, np.bitwise_xor.reduce(diferencas.reshape(n, t, 16), axis=1))

    def test_uma_rodada_so_tem_leitura_final(self):
        contagem = ExperimentoTemporal(5, 1, 0.09, 0.10, 0.05).lote(1000, 123)
        self.assertEqual(contagem.so_calibrado_falha, 0)
        self.assertEqual(contagem.so_uniforme_falha, 0)

    def test_erro_temporal_zero_tambem_decodifica(self):
        a = ExperimentoTemporal(3, 3, 0.04, 0.05, 0).lote(1000, 123)
        self.assertLess(a.calibrado, a.uniforme)
