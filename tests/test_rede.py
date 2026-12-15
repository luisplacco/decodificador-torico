from functools import reduce
from operator import xor
import unittest

from torico.rede import Toro


class TesteRede(unittest.TestCase):
    def test_costuras_e_plaquetas(self):
        for d in [3, 4, 7]:
            toro = Toro(d)
            plaquetas = [toro.plaqueta(r, c) for r in range(d) for c in range(d)]
            self.assertEqual(reduce(xor, plaquetas), 0)
            for plaqueta in plaquetas:
                self.assertEqual(toro.medir(plaqueta), (0, 0))
                self.assertEqual(plaqueta.bit_count(), 4)
            self.assertEqual([toro.medir(c) for c in toro.ciclos], [(0, 1), (0, 2)])

    def test_sindrome_de_duas_cadeias_iguais_com_resultado_logico_distinto(self):
        toro = Toro(3)
        erro = (1 << toro.indice("h", 0, 0)) | (1 << toro.indice("h", 0, 1))
        outra = 1 << toro.indice("h", 0, 2)
        self.assertEqual(toro.medir(erro)[0], toro.medir(outra)[0])
        self.assertEqual(toro.residual(erro, outra), (0, 1))

    def test_indices_e_paridade(self):
        toro = Toro(5)
        for i, aresta in enumerate(toro.arestas):
            indice = toro.indice(aresta.eixo, aresta.linha, aresta.coluna)
            self.assertEqual(indice, i)
            self.assertEqual(aresta.sindrome.bit_count(), 2)
            self.assertEqual(toro.medir(1 << i), (aresta.sindrome, aresta.classe))
        with self.assertRaises(ValueError):
            toro.medir(1 << toro.qubits)
