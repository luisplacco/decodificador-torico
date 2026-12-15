"""Decodificação de várias rodadas com erro na medição e leitura final perfeita."""

from math import log

import numpy as np
from pymatching import Matching
from scipy.sparse import block_diag, csc_matrix, hstack

from .exato import validar_ruido
from .matching import criar_decodificador, matrizes, observar
from .rede import Toro
from .simulacao import Contagem


def construir_grafo(toro: Toro, rodadas: int, conexoes_tempo: bool):
    """Cria H e F para todas as rodadas; as arestas de tempo vêm no fim."""
    if type(rodadas) is not int or rodadas < 1:
        raise ValueError("Use um número inteiro positivo de rodadas.")
    h_espaco, f_espaco = matrizes(toro)
    h = block_diag([h_espaco] * rodadas, format="csc")
    f = hstack([f_espaco] * rodadas, format="csc")
    if conexoes_tempo and rodadas > 1:
        n = toro.vertices
        colunas = np.arange((rodadas - 1) * n)
        pontas = np.column_stack((colunas, colunas + n)).ravel()
        tempo = csc_matrix((
            np.ones(pontas.size, dtype=np.uint8),
            (pontas, np.repeat(colunas, 2)),
        ), shape=(rodadas * n, len(colunas)))
        h = hstack([h, tempo], format="csc")
        f = hstack([f, csc_matrix((2, len(colunas)), dtype=np.uint8)], format="csc")
    return h, f


def observar_rodadas(erros: np.ndarray, medicoes: np.ndarray):
    """Forma o histórico de mudanças, a última síndrome e os bits físicos."""
    if (
        erros.ndim != 5 or erros.shape[2] != 2
        or erros.shape[3] != erros.shape[4] or erros.shape[1] < 1
    ):
        raise ValueError("Use um lote [tentativa, rodada, eixo, r, c].")
    n, t, _, d, _ = erros.shape
    if medicoes.shape != (n, t - 1, d * d):
        raise ValueError("O histórico deve conter uma medida ruidosa por rodada não final.")
    sindromes, classes = observar(erros.reshape(n * t, 2, d, d))
    diferencas = sindromes.reshape(n, t, d * d)
    final = np.bitwise_xor.reduce(diferencas, axis=1)
    reais = np.bitwise_xor.reduce(classes.reshape(n, t, 2), axis=1)
    diferencas[:, :-1] ^= medicoes
    diferencas[:, 1:] ^= medicoes
    return diferencas.reshape(n, -1), final, reais


def taxa_acumulada(p: float, t: int) -> float:
    return (1 - (1 - 2 * p) ** t) / 2


class ExperimentoTemporal:
    def __init__(self, d, rodadas, ph, pv, q):
        validar_ruido(ph, pv)
        if not 0 <= q < 0.5:
            raise ValueError("Use ruído de medição entre zero e 0,5.")
        toro = Toro(d)
        self.d, self.rodadas = d, rodadas
        self.ph, self.pv, self.q = ph, pv, q
        h, f = construir_grafo(toro, rodadas, q > 0)
        pesos = np.tile(
            np.repeat([log((1 - ph) / ph), log((1 - pv) / pv)], toro.vertices), rodadas
        )
        if q > 0 and rodadas > 1:
            pesos = np.concatenate([pesos, np.full((rodadas - 1) * toro.vertices, log((1 - q) / q))])
        self.temporal = Matching.from_check_matrix(h, weights=pesos, faults_matrix=f)
        self.final = criar_decodificador(toro, taxa_acumulada(ph, rodadas), taxa_acumulada(pv, rodadas))

    def lote(self, n, semente):
        if type(n) is not int or n < 1:
            raise ValueError("Use um tamanho de lote positivo.")
        rng = np.random.default_rng(semente)
        ambas = so_temporal = so_final = 0
        d, t = self.d, self.rodadas
        bloco = max(1, min(2048, (1 << 18) // (2 * t * d**2)))
        taxas = np.array([self.ph, self.pv]).reshape(1, 1, 2, 1, 1)
        for inicio in range(0, n, bloco):
            m = min(n - inicio, bloco)
            dados = rng.random((m, t, 2, d, d)) < taxas
            medicoes = rng.random((m, t - 1, d * d)) < self.q
            diferencas, finais, reais = observar_rodadas(dados, medicoes)
            falha_t = np.any(self.temporal.decode_batch(diferencas) != reais, axis=1)
            falha_f = np.any(self.final.decode_batch(finais) != reais, axis=1)
            ambas += int(np.count_nonzero(falha_t & falha_f))
            so_temporal += int(np.count_nonzero(falha_t & ~falha_f))
            so_final += int(np.count_nonzero(falha_f & ~falha_t))
        return Contagem(n, ambas, so_temporal, so_final)
