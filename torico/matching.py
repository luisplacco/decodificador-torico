"""Adaptação entre a grade tórica e o decodificador de emparelhamento."""

from math import log

import numpy as np
from pymatching import Matching
from scipy.sparse import csc_matrix

from .exato import validar_ruido
from .rede import Toro


def matrizes(toro: Toro) -> tuple[csc_matrix, csc_matrix]:
    """H mede pontas. F mede cruzamentos com as duas costuras."""
    m = toro.qubits
    arestas = np.arange(m)
    pontas = np.array([(a.origem, a.destino) for a in toro.arestas]).ravel()
    h = csc_matrix(
        (np.ones(2 * m, dtype=np.uint8), (pontas, np.repeat(arestas, 2))),
        shape=(toro.vertices, m),
    )
    obs, colunas = zip(*(
        (a.classe.bit_length() - 1, i)
        for i, a in enumerate(toro.arestas)
        if a.classe
    ))
    f = csc_matrix(
        (np.ones(len(obs), dtype=np.uint8), (obs, colunas)), shape=(2, m)
    )
    return h, f


def criar_decodificador(
    toro: Toro, ph: float, pv: float, *, observaveis: bool = True
) -> Matching:
    validar_ruido(ph, pv)
    h, f = matrizes(toro)
    pesos = np.repeat([log((1 - ph) / ph), log((1 - pv) / pv)], toro.vertices)
    if observaveis:
        return Matching.from_check_matrix(h, weights=pesos, faults_matrix=f)
    return Matching.from_check_matrix(h, weights=pesos)


def observar(erros: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """erros[ensaio, eixo, r, c] → síndromes e duas paridades."""
    if erros.ndim != 4 or erros.shape[1] != 2 or erros.shape[2] != erros.shape[3]:
        raise ValueError("Esperado um lote de grades quadradas com dois eixos.")
    h, v = erros[:, 0], erros[:, 1]
    sindromes = h ^ np.roll(h, 1, axis=2) ^ v ^ np.roll(v, 1, axis=1)
    cruzamentos = np.column_stack((
        np.bitwise_xor.reduce(h[:, :, -1], axis=1),
        np.bitwise_xor.reduce(v[:, -1, :], axis=1),
    ))
    return sindromes.reshape(erros.shape[0], -1), cruzamentos
