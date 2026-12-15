import unittest

import numpy as np
from scipy.special import expit

from experimentos.escalonamento import desvio, estimar, preditor


class TesteEscalonamento(unittest.TestCase):
    def test_ajuste_recupera_pc_de_dados_ideais(self):
        ps = np.tile(np.array([92, 96, 100, 103, 107, 111]), 4)
        ds = np.repeat(np.array([9, 13, 17, 23]), 6)
        n = np.full(ps.shape, 400_000)
        verdade = np.array([102.5, 0.62, -1.1, 0.085, -0.0002, 0.04])
        k = np.rint(n * expit(preditor(verdade, ps, ds)[0])).astype(int)
        theta = estimar(ps, ds, n, k, correcao=True)
        self.assertLess(abs(theta[0] - verdade[0]), 0.03)
        self.assertLess(desvio(n, k, expit(preditor(theta, ps, ds)[0])), 0.01)

    def test_derivadas_do_modelo(self):
        ps = np.array([99, 100, 103, 106])
        ds = np.array([9, 17, 23, 31])
        posicao = np.array([102.2, 0.65, -1.2, 0.08, 0.002, -0.04])
        _, jac = preditor(posicao, ps, ds)
        for dim in range(len(posicao)):
            h = np.eye(len(posicao))[dim] * 1e-5
            diferenca = (preditor(posicao + h, ps, ds)[0] - preditor(posicao - h, ps, ds)[0]) / 2e-5
            np.testing.assert_allclose(diferenca, jac[:, dim], atol=2e-9)
