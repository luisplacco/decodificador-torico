"""Contrai exatamente as variáveis de plaqueta por transferência entre linhas."""

from dataclasses import dataclass
from math import exp, log

import numpy as np

from .exato import representante, validar_ruido
from .rede import Toro


@dataclass(frozen=True)
class Posterior:
    log_massa_sindrome: float
    probabilidades: tuple[float, ...]


def _aplicar_horizontal(matriz: np.ndarray, referencia: int, r: int, d: int, p: float):
    """Produto à direita por um produto de Kronecker de d matrizes 2×2."""
    estados = matriz.shape[0]
    for c in range(d):
        base = (referencia >> (r * d + c)) & 1
        igual = p if base else 1 - p
        diferente = 1 - igual
        visao = matriz.reshape(estados, -1, 2, 1 << c)
        esquerda = visao[:, :, 0, :]
        direita = visao[:, :, 1, :]
        nova_esquerda = igual * esquerda + diferente * direita
        direita[:] = diferente * esquerda + igual * direita
        esquerda[:] = nova_esquerda


def _fator_vertical(referencia: int, r: int, d: int, p: float, estados: np.ndarray):
    """O peso vertical depende apenas de pares de plaquetas na mesma linha."""
    fatores = np.ones(estados.shape, dtype=float)
    for c in range(d):
        bit = d * d + r * d + c
        base = (referencia >> bit) & 1
        ocupada = ((estados >> c) ^ (estados >> ((c - 1) % d)) ^ base) & 1
        fatores *= np.where(ocupada, p, 1 - p)
    return fatores


def _log_massa(toro: Toro, referencia: int, ph: float, pv: float) -> float:
    n = 1 << toro.d
    estados = np.arange(n, dtype=np.uint32)
    produto = np.eye(n)
    expoente = 0.0
    for r in range(toro.d):
        _aplicar_horizontal(produto, referencia, r, toro.d, ph)
        produto *= _fator_vertical(referencia, r, toro.d, pv, estados)
        escala = float(produto.max())
        produto /= escala
        expoente += log(escala)
    # O traço aplica a fronteira periódica, e a troca de todas as plaquetas
    # deixa a cadeia idêntica. Cada erro foi contado exatamente duas vezes.
    return expoente + log(float(np.trace(produto))) - log(2.0)


def posterior(toro: Toro, sindrome: int, ph: float, pv: float) -> Posterior:
    validar_ruido(ph, pv)
    if toro.d > 10:
        raise ValueError("A referência por transferência está limitada a d=10.")
    if min(ph, pv) < 1e-6:
        raise ValueError("Use taxas de pelo menos uma parte por milhão.")
    base = representante(toro, sindrome)
    h, v = toro.ciclos
    logs = np.array([_log_massa(toro, base ^ ciclo, ph, pv) for ciclo in (0, h, v, h ^ v)])
    maior = float(logs.max())
    pesos = np.exp(logs - maior)
    normal = float(pesos.sum())
    return Posterior(maior + log(normal), tuple(float(p / normal) for p in pesos))
