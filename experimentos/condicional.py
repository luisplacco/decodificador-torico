"""Estima o ganho da classe mais provável integrando os erros de cada síndrome."""

from csv import writer
from functools import lru_cache
from pathlib import Path
import argparse

import numpy as np

from torico.matching import criar_decodificador, observar
from torico.rede import Toro
from torico.transferencia import posterior


CONDICOES = (
    (3, 100_000, 100_000, 20_000),
    (5, 100_000, 100_000, 6000),
    (5, 70_000, 140_000, 6000),
    (7, 100_000, 100_000, 2000),
    (7, 70_000, 140_000, 2000),
    (9, 100_000, 100_000, 160),
)


def rodar(d, h_ppm, v_ppm, n):
    toro = Toro(d)
    ph, pv = h_ppm / 1e6, v_ppm / 1e6
    emparelhamento = criar_decodificador(toro, ph, pv)
    rng = np.random.default_rng([20261215, 23097, d, h_ppm, v_ppm])
    potencias = np.left_shift(1, np.arange(toro.vertices, dtype=np.uint64)) if d <= 8 else None

    @lru_cache(maxsize=4096)
    def avaliar(s):
        return np.asarray(posterior(toro, s, ph, pv).probabilidades)

    condicionais, realizados = [], []
    risco_ml = risco_mwpm = 0.0
    for inicio in range(0, n, 512):
        m = min(n - inicio, 512)
        erros = rng.random((m, 2, d, d)) < np.array([ph, pv]).reshape(1, 2, 1, 1)
        sindromes, reais = observar(erros)
        mw = emparelhamento.decode_batch(sindromes)
        mw = mw[:, 0] + 2 * mw[:, 1]
        reais = reais[:, 0] + 2 * reais[:, 1]
        if potencias is not None:
            ids = map(int, sindromes @ potencias)
        else:
            octetos = np.packbits(sindromes, bitorder="little", axis=1)
            ids = (int.from_bytes(linha.tobytes(), byteorder="little") for linha in octetos)
        for i, s in enumerate(ids):
            probabilidade = avaliar(s)
            ml = int(probabilidade.argmax())
            ganho = probabilidade[ml] - probabilidade[mw[i]]
            condicionais.append(float(ganho))
            realizados.append(int(reais[i] != mw[i]) - int(reais[i] != ml))
            risco_ml += 1 - probabilidade[ml]
            risco_mwpm += 1 - probabilidade[mw[i]]
    return (
        d, h_ppm, v_ppm, n, avaliar.cache_info().misses,
        risco_ml / n, risco_mwpm / n,
        float(np.mean(condicionais)), float(np.std(condicionais, ddof=1) / np.sqrt(n)),
        float(np.mean(realizados)), float(np.std(realizados, ddof=1) / np.sqrt(n)),
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--csv", type=Path, default=Path("dados/condicional.csv"))
    cli.add_argument("--curto", action="store_true", help="Somente d=3,5,7.")
    args = cli.parse_args()
    registros = []
    for caso in CONDICOES:
        if args.curto and caso[0] == 9:
            continue
        resultado = rodar(*caso)
        print(f"d={caso[0]} H={caso[1]} V={caso[2]} N={caso[3]} "
              f"ganho condicional={resultado[7]:.6g}", flush=True)
        registros.append(resultado)
    with args.csv.open("w", encoding="utf8", newline="") as arquivo:
        csv = writer(arquivo, lineterminator="\n")
        csv.writerow(["d", "h_ppm", "v_ppm", "n", "contracoes", "risco_ml", "risco_mwpm",
                      "ganho_condicional", "erro_padrao_condicional",
                      "ganho_realizado", "erro_padrao_realizado"])
        for linha in registros:
            csv.writerow([*linha[:5], *(f"{v:.12f}" for v in linha[5:])])


if __name__ == "__main__":
    main()
