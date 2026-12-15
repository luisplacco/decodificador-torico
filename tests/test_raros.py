import unittest
import numpy as np

from torico.raros import estimar, pesos_por_ciclos, sortear


class TesteImportancia(unittest.TestCase):
    def test_mistura_normaliza_em_todos_os_erros_de_d3(self):
        d, p, q, alfa = 3, 0.08, 0.41, 0.9
        numeros = np.arange(1 << 18, dtype=np.uint32)
        padroes = ((numeros[:, None] >> np.arange(18, dtype=np.uint32)) & 1).reshape(-1, 2, d, d)
        pesos = pesos_por_ciclos(padroes, p, q, alfa)
        contagens = np.bitwise_count(numeros)
        massa_p = p**contagens * (1 - p)**(18 - contagens)
        self.assertAlmostEqual(float(np.sum(massa_p / pesos)), 1.0, places=12)
        self.assertLessEqual(float(pesos.max()), 1 / (1 - alfa) + 1e-9)

    def test_proposta_amostrada_tem_razao_de_massa_consistente(self):
        rng = np.random.default_rng(315)
        erros = sortear(rng, 60_000, 5, 0.05, 0.45, 0.85)
        w = pesos_por_ciclos(erros, 0.05, 0.45, 0.85)
        self.assertLess(abs(float(w.mean()) - 1.0), 0.025)
        self.assertLess(abs(float((erros[:, 0, 2, 3] * w).mean()) - 0.05), 0.006)
        self.assertLess(abs(float((erros[:, 1, 4, 2] * w).mean()) - 0.05), 0.006)

    def test_estimativas_direta_e_com_importancia_conferem_na_grade_pequena(self):
        a = estimar(3, 0.07, 0.45, 0, 50_000, 250)
        b = estimar(3, 0.07, 0.45, 0.85, 50_000, 251)
        self.assertLess(abs(a.risco - b.risco), 4 * np.hypot(a.erro_padrao, b.erro_padrao))
