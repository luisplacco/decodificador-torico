"""Contagens inteiras por síndrome, classe e pesos H/V."""

from functools import lru_cache
from math import log

import numpy as np

from .rede import Toro


@lru_cache(maxsize=1)
def censo_d3() -> np.ndarray:
    """Varredura Gray de todos os erros nas 18 arestas."""
    toro = Toro(3)
    lado = toro.vertices + 1
    censo = np.zeros((1 << toro.vertices, 4, lado, lado), dtype=np.int64)
    censo[0, 0, 0, 0] = 1
    sindrome = classe = h = v = estado = 0
    for k in range(1, 1 << toro.qubits):
        bit = k & -k
        aresta = toro.arestas[bit.bit_length() - 1]
        passo = -1 if estado & bit else 1
        if aresta.eixo == "h":
            h += passo
        else:
            v += passo
        estado ^= bit
        sindrome ^= aresta.sindrome
        classe ^= aresta.classe
        censo[sindrome, classe, h, v] += 1
    censo.flags.writeable = False
    return censo


def representante(toro: Toro, sindrome: int) -> int:
    """Liga cada vértice ímpar à origem por uma árvore sem costuras."""
    if not 0 <= sindrome < 1 << toro.vertices or sindrome.bit_count() % 2:
        raise ValueError("A síndrome deve indicar um número par de vértices válidos.")
    cadeia = 0
    while sindrome:
        bit = sindrome & -sindrome
        r, c = divmod(bit.bit_length() - 1, toro.d)
        for rr in range(r):
            cadeia ^= 1 << toro.indice("v", rr, c)
        for cc in range(c):
            cadeia ^= 1 << toro.indice("h", 0, cc)
        sindrome ^= bit
    return cadeia


def combinar(geradores: list[int]) -> np.ndarray:
    combinacoes = np.zeros(1 << len(geradores), dtype=np.uint64)
    for i, g in enumerate(geradores):
        meio = 1 << i
        combinacoes[meio : 2 * meio] = combinacoes[:meio] ^ np.uint64(g)
    return combinacoes


def censo_sindrome(toro: Toro, sindrome: int) -> np.ndarray:
    """Enumera quatro classes por uma base de bordas de plaquetas, até d=5."""
    if toro.d > 5:
        raise ValueError("A enumeração por síndrome está limitada a d=5.")
    inicio = representante(toro, sindrome)
    geradores = [toro.plaqueta(*divmod(i, toro.d)) for i in range(toro.vertices - 1)]
    meio = len(geradores) // 2
    primeiro, segundo = combinar(geradores[:meio]), combinar(geradores[meio:])
    lado = toro.vertices + 1
    mascara_h = np.uint64((1 << toro.vertices) - 1)
    resultados = np.zeros((4, lado, lado), dtype=np.int64)
    for classe in range(4):
        base = inicio
        if classe & 1:
            base ^= toro.ciclos[0]
        if classe & 2:
            base ^= toro.ciclos[1]
        # Lote de até 64 × 4096 palavras em d=5.
        plano = resultados[classe].ravel()
        for j in range(0, len(primeiro), 64):
            cadeias = (primeiro[j : j + 64, None] ^ segundo[None, :]) ^ np.uint64(base)
            h = np.bitwise_count(cadeias & mascara_h).astype(np.int32)
            v = np.bitwise_count(cadeias >> toro.vertices).astype(np.int32)
            plano += np.bincount((h * lado + v).ravel(), minlength=lado * lado)
    return resultados


def validar_ruido(ph: float, pv: float) -> None:
    if not (0 < ph < 0.5 and 0 < pv < 0.5):
        raise ValueError("As taxas horizontal e vertical devem ficar entre 0 e 0,5.")


def massas(censo: np.ndarray, ph: float, pv: float) -> np.ndarray:
    """Massas conjuntas a partir do polinômio de pesos contado em inteiros."""
    validar_ruido(ph, pv)
    n = censo.shape[-1] - 1
    k = np.arange(n + 1)
    fatores_h = np.power(ph, k) * np.power(1 - ph, n - k)
    fatores_v = np.power(pv, k) * np.power(1 - pv, n - k)
    return np.sum(censo * fatores_h[:, None] * fatores_v[None, :], axis=(-2, -1))


def custos(censo: np.ndarray, ph: float, pv: float) -> np.ndarray:
    """Custo da cadeia mais provável em cada classe."""
    validar_ruido(ph, pv)
    k = np.arange(censo.shape[-1])
    custo = k[:, None] * log((1 - ph) / ph) + k[None, :] * log((1 - pv) / pv)
    return np.min(np.where(censo != 0, custo, np.inf), axis=(-2, -1))


def riscos_d3(ph: float, pv: float) -> dict:
    conjuntos = censo_d3()
    pesos = massas(conjuntos, ph, pv)
    menores = custos(conjuntos, ph, pv)
    classe_ml = np.argmax(pesos, axis=-1)
    classe_mw = np.argmin(menores, axis=-1)
    # Somar as classes perdedoras evita subtrair números quase iguais para p pequeno.
    return {
        "ml": float(np.sum(np.where(np.arange(4) == classe_ml[:, None], 0, pesos))),
        "mw": float(np.sum(np.where(np.arange(4) == classe_mw[:, None], 0, pesos))),
        "sindromes_decisoes_distintas": int(np.count_nonzero(classe_ml != classe_mw)),
    }
