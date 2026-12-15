"""Compara a decodificação espaço-temporal com a última medida isolada."""

import argparse
from csv import writer
from pathlib import Path

from torico.espacotempo import ExperimentoTemporal, taxa_acumulada
from torico.simulacao import wilson


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=50_000)
    parser.add_argument("--csv", type=Path, default=Path("dados/temporal.csv"))
    args = parser.parse_args()
    if args.n < 1:
        parser.error("--n deve ser positivo")
    linhas = []
    for d in (3, 5, 7, 11):
        for p in (2, 4, 6):
            for q in (p, 2 * p):
                motor = ExperimentoTemporal(d, d, p / 100, p / 100, q / 100)
                resultado = motor.lote(args.n, [20261215, d, p, q])
                inf, sup = wilson(resultado.calibrado, args.n)
                linhas.append([
                    d, d, p, q, f"{taxa_acumulada(p / 100, d):.10f}", args.n,
                    resultado.calibrado, resultado.uniforme, resultado.ambas_falham,
                    resultado.so_calibrado_falha, resultado.so_uniforme_falha,
                    f"{inf:.10f}", f"{sup:.10f}",
                ])
                print(f"d={d}: p={p}% q={q}% temporal={resultado.calibrado}/{args.n} "
                      f"final={resultado.uniforme}/{args.n}", flush=True)
    temporario = args.csv.with_suffix(args.csv.suffix + ".tmp")
    with temporario.open("w", encoding="utf8", newline="") as arquivo:
        csv = writer(arquivo, lineterminator="\n")
        csv.writerow(["d", "rodadas", "p_porcento", "q_porcento", "p_acumulado", "n",
                      "falhas_temporal", "falhas_final", "ambas", "so_temporal", "so_final",
                      "wilson_inf", "wilson_sup"])
        csv.writerows(linhas)
    temporario.replace(args.csv)


if __name__ == "__main__":
    main()
