"""Censo de erros até o primeiro peso que admite falha lógica, para d=3,5,7."""

import argparse
import csv
from itertools import combinations, islice
from math import comb
from pathlib import Path

import numpy as np

from torico.matching import criar_decodificador
from torico.rede import Toro


def contar(toro, decodificador, peso):
    classe_aresta = np.array([a.classe for a in toro.arestas], dtype=np.uint8)
    s_aresta = np.array([a.sindrome for a in toro.arestas], dtype="<u8")
    octetos = (toro.vertices + 7) // 8
    falhas = 0
    if peso == 0:
        return falhas
    padroes = combinations(range(toro.qubits), peso)
    while True:
        lote = np.fromiter(islice(padroes, 8192), dtype=np.dtype((np.uint16, (peso,))))
        if not len(lote):
            break
        sindromes = np.bitwise_xor.reduce(s_aresta[lote], axis=1).astype("<u8", copy=False)
        reais = np.bitwise_xor.reduce(classe_aresta[lote], axis=1)
        empacotadas = np.ascontiguousarray(sindromes.view(np.uint8).reshape(-1, 8)[:, :octetos])
        classes = decodificador.decode_batch(
            empacotadas, bit_packed_shots=True, bit_packed_predictions=True
        )
        falhas += int(np.count_nonzero(classes[:, 0] != reais))
    return falhas


def censo(d: int):
    toro = Toro(d)
    w = (d + 1) // 2
    decodificador = criar_decodificador(toro, 0.1, 0.1)
    for peso in range(w + 1):
        falhas = contar(toro, decodificador, peso)
        previsto = 2 * d * comb(d, w) if peso == w else 0
        if falhas != previsto:
            raise RuntimeError(f"d={d} w={peso}: o censo divergiu da contagem de ciclos retos.")
        yield d, peso, comb(toro.qubits, peso), falhas, previsto


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--d", nargs="+", type=int, choices=[3, 5, 7], default=[3, 5, 7])
    parser.add_argument("--csv", type=Path, default=Path("dados/peso-minimo.csv"))
    args = parser.parse_args()
    linhas = []
    for d in args.d:
        for linha in censo(d):
            linhas.append(linha)
            print(f"d={d}, peso={linha[1]}: {linha[3]} falhas em {linha[2]} cadeias", flush=True)
    with args.csv.open("w", encoding="utf8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(["d", "peso", "cadeias", "falhas_mwpm", "previsto"])
        escritor.writerows(linhas)


if __name__ == "__main__":
    main()
