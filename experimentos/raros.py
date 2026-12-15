"""Compara amostragem direta com uma proposta inclinada em ciclos lógicos."""

import argparse
from csv import writer
from pathlib import Path

from torico.raros import estimar


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--n", type=int, default=100_000)
    cli.add_argument("--csv", type=Path, default=Path("dados/raros.csv"))
    args = cli.parse_args()
    resultados = []
    for d in (11, 17, 23, 31):
        for ppm in (35_000, 45_000, 55_000):
            p = ppm / 1e6
            for modo, alfa in (("direta", 0.0), ("importancia", 0.85)):
                r = estimar(d, p, 0.45, alfa, args.n, [20261215, 80590, d, ppm, int(100 * alfa)])
                resultados.append([d, ppm, modo, args.n, r.falhas_na_proposta,
                                   f"{r.risco:.12g}", f"{r.erro_padrao:.12g}",
                                   f"{r.media_dos_pesos:.8f}", f"{r.ess_pesos:.2f}"])
                print(f"d={d} p={p:g} {modo}: {r.risco:.7g} +/- EP {r.erro_padrao:.3g}",
                      flush=True)
    with args.csv.open("w", encoding="utf8", newline="") as arquivo:
        csv = writer(arquivo, lineterminator="\n")
        csv.writerow(["d", "p_ppm", "modo", "n", "falhas_na_proposta", "risco",
                      "erro_padrao", "media_pesos", "ess_pesos"])
        csv.writerows(resultados)


if __name__ == "__main__":
    main()
