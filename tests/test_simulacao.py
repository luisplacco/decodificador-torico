import sqlite3
import unittest

from experimentos.painel import amostrar, resumir, tabela
from torico.simulacao import Experimento, wilson


class TesteSimulacao(unittest.TestCase):
    def test_lotes_reproduziveis_e_pareados(self):
        motor = Experimento(3, 60_000, 180_000)
        lote = motor.lote(2000, 11, 3)
        self.assertEqual(lote, motor.lote(2000, 11, 3))
        self.assertGreater(lote.so_uniforme_falha, lote.so_calibrado_falha)
        isotropico = Experimento(5, 100_000, 100_000).lote(500, 11, 3)
        self.assertEqual(isotropico.uniforme, isotropico.calibrado)

    def test_retomada_completa_lote_sem_repetir_contagem(self):
        plano = {"semente": 42, "tamanho_lote": 5,
                 "coortes": [{"nome": "teste", "distancias": [3],
                               "ruidos": [[10_000, 12_000]], "lotes": 2}]}
        with sqlite3.connect(":memory:") as db:
            tabela(db)
            amostrar(db, plano, max_lotes=1)
            self.assertEqual(list(resumir(db, plano)), [])
            amostrar(db, plano)
            antes = list(resumir(db, plano))
            self.assertEqual(len(antes), 1)
            self.assertEqual(antes[0][4], 10)
            amostrar(db, plano)
            self.assertEqual(antes, list(resumir(db, plano)))

    def test_wilson_nos_extremos(self):
        self.assertEqual(wilson(0, 20)[0], 0)
        self.assertEqual(wilson(20, 20)[1], 1)
        a, b = wilson(75, 100)
        self.assertLess(a, 0.75)
        self.assertGreater(b, 0.75)
