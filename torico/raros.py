"""Amostragem de importância que inclina ciclos retos em uma mistura."""

from dataclasses import dataclass
from math import log, sqrt

import numpy as np
from scipy.special import logsumexp

from .matching import criar_decodificador, observar
from .rede import Toro


def _validar(p, q, alfa):
    if not 0 < p < 0.5 or not p <= q < 1 or not 0 <= alfa < 1:
        raise ValueError("Use 0<p<0,5, p≤q<1 e 0≤alfa<1.")


def pesos_por_ciclos(erros, p, q, alfa):
    """P(E)/Q(E). A soma cobre todos os 2d ciclos que poderiam ser escolhidos."""
    _validar(p, q, alfa)
    if alfa == 0:
        return np.ones(erros.shape[0])
    d = erros.shape[2]
    contas = np.column_stack((erros[:, 0].sum(axis=2), erros[:, 1].sum(axis=1)))
    log_razoes = contas * log(q / p) + (d - contas) * log((1 - q) / (1 - p))
    log_mistura = np.logaddexp(log(1 - alfa), log(alfa / (2 * d)) + logsumexp(log_razoes, axis=1))
    return np.exp(-log_mistura)


def sortear(rng, n, d, p, q, alfa):
    _validar(p, q, alfa)
    erros = rng.random((n, 2, d, d)) < p
    if alfa == 0:
        return erros
    candidatas = np.flatnonzero(rng.random(n) < alfa)
    ciclos = rng.integers(0, 2 * d, size=candidatas.size)
    horizontais = ciclos < d
    verticais = ~horizontais
    erros[candidatas[horizontais], 0, ciclos[horizontais], :] = rng.random((int(horizontais.sum()), d)) < q
    erros[candidatas[verticais], 1, :, ciclos[verticais] - d] = rng.random((int(verticais.sum()), d)) < q
    return erros


@dataclass(frozen=True)
class Estimativa:
    risco: float
    erro_padrao: float
    falhas_na_proposta: int
    media_dos_pesos: float
    ess_pesos: float


def estimar(d, p, q, alfa, n, semente):
    _validar(p, q, alfa)
    if n < 2:
        raise ValueError("Use pelo menos duas amostras.")
    toro = Toro(d)
    decoder = criar_decodificador(toro, p, p)
    rng = np.random.default_rng(semente)
    soma = quadrados = pesos_total = pesos_quad = 0.0
    falhas_total = 0
    bloco = max(1, min(4096, (1 << 20) // (2 * d * d)))
    for inicio in range(0, n, bloco):
        m = min(n - inicio, bloco)
        erros = sortear(rng, m, d, p, q, alfa)
        pesos = pesos_por_ciclos(erros, p, q, alfa)
        sintomas, reais = observar(erros)
        previstos = decoder.decode_batch(sintomas)
        falhas = np.any(reais != previstos, axis=1)
        y = pesos[falhas]
        soma += float(y.sum())
        quadrados += float(y @ y)
        pesos_total += float(pesos.sum())
        pesos_quad += float(pesos @ pesos)
        falhas_total += int(falhas.sum())
    media = soma / n
    se = sqrt(max(0.0, quadrados / n - media * media) / (n - 1))
    return Estimativa(media, se, falhas_total, pesos_total / n, pesos_total**2 / pesos_quad)
