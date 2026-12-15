"""Amostras pareadas para emparelhamento com e sem pesos calibrados."""

from dataclasses import dataclass
from math import sqrt

import numpy as np

from .exato import validar_ruido
from .matching import criar_decodificador, observar
from .rede import Toro


@dataclass(frozen=True)
class Contagem:
    tentativas: int
    ambas_falham: int
    so_calibrado_falha: int
    so_uniforme_falha: int

    @property
    def calibrado(self) -> int:
        return self.ambas_falham + self.so_calibrado_falha

    @property
    def uniforme(self) -> int:
        return self.ambas_falham + self.so_uniforme_falha


class Experimento:
    def __init__(self, d: int, h_ppm: int, v_ppm: int):
        if type(h_ppm) is not int or type(v_ppm) is not int:
            raise ValueError("Informe as probabilidades como inteiros em partes por milhão.")
        self.ph, self.pv = h_ppm / 1_000_000, v_ppm / 1_000_000
        validar_ruido(self.ph, self.pv)
        self.d, self.h_ppm, self.v_ppm = d, h_ppm, v_ppm
        toro = Toro(d)
        self.calibrado = criar_decodificador(toro, self.ph, self.pv)
        self.uniforme = None if h_ppm == v_ppm else criar_decodificador(toro, 0.1, 0.1)
        self.probabilidades = np.array([self.ph, self.pv]).reshape(1, 2, 1, 1)

    def lote(self, n: int, semente: int, indice: int) -> Contagem:
        if any(type(i) is not int or i < 0 for i in (semente, indice)) or n < 1:
            raise ValueError("Informe tamanho positivo, semente e índice inteiros não negativos.")
        rng = np.random.default_rng([semente, self.d, self.h_ppm, self.v_ppm, n, indice])
        ambas = so_calibrado = so_uniforme = 0
        # Limita os vetores de números reais a cerca de 8 MiB.
        bloco = max(1, min(4096, (1 << 20) // (2 * self.d**2)))
        for inicio in range(0, n, bloco):
            m = min(n - inicio, bloco)
            erros = rng.random((m, 2, self.d, self.d)) < self.probabilidades
            sindromes, reais = observar(erros)
            previstos = self.calibrado.decode_batch(sindromes)
            falha_calibrado = np.any(previstos != reais, axis=1)
            if self.uniforme is None:
                ambas += int(np.count_nonzero(falha_calibrado))
                continue
            previstos_uniforme = self.uniforme.decode_batch(sindromes)
            falha_uniforme = np.any(previstos_uniforme != reais, axis=1)
            ambas += int(np.count_nonzero(falha_calibrado & falha_uniforme))
            so_calibrado += int(np.count_nonzero(falha_calibrado & ~falha_uniforme))
            so_uniforme += int(np.count_nonzero(falha_uniforme & ~falha_calibrado))
        return Contagem(n, ambas, so_calibrado, so_uniforme)


def wilson(falhas: int, n: int) -> tuple[float, float]:
    """Intervalo pontual bilateral de 95% para a proporção."""
    if not 0 <= falhas <= n or n < 1:
        raise ValueError("Contagem binomial inválida.")
    z = 1.959963984540054
    p = falhas / n
    k = 1 + z * z / n
    meio = (p + z * z / (2 * n)) / k
    margem = z / k * sqrt((p * (1 - p) + z * z / (4 * n)) / n)
    return (0.0 if falhas == 0 else meio - margem, 1.0 if falhas == n else meio + margem)
