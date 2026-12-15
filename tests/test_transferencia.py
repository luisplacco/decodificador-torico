from math import exp
import unittest

import numpy as np

from torico.exato import censo_d3, censo_sindrome, massas
from torico.rede import Toro
from torico.transferencia import posterior


class TesteTransferencia(unittest.TestCase):
    def test_concorda_com_enumeração_em_d3(self):
        toro = Toro(3)
        for s in range(512):
            if s.bit_count() % 2:
                continue
            ph, pv = 0.071, 0.14
            direto = massas(censo_d3()[s], ph, pv)
            obtido = posterior(toro, s, ph, pv)
            np.testing.assert_allclose(obtido.probabilidades, direto / direto.sum(), rtol=1e-11)
            self.assertAlmostEqual(exp(obtido.log_massa_sindrome), float(direto.sum()), places=14)

    def test_rede_par_e_chave_nas_costuras(self):
        toro = Toro(4)
        s = toro.medir((1 << toro.indice("h", 1, 3)) ^ (1 << toro.indice("v", 3, 0)))[0]
        direto = massas(censo_sindrome(toro, s), 0.025, 0.19)
        obtido = posterior(toro, s, 0.025, 0.19)
        np.testing.assert_allclose(obtido.probabilidades, direto / direto.sum(), rtol=1e-11)

    def test_grade_9_normaliza_classes(self):
        toro = Toro(9)
        s = toro.medir(toro.plaqueta(3, 8) ^ (1 << toro.indice("v", 8, 2)))[0]
        obtido = posterior(toro, s, 0.07, 0.14)
        self.assertAlmostEqual(sum(obtido.probabilidades), 1)
        self.assertLess(obtido.log_massa_sindrome, 0)
