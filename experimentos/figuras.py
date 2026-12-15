"""Exporta as curvas de amostragem e o experimento com medições ruidosas."""

import argparse
from csv import DictReader
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter
import numpy as np

from experimentos.analisar import carregar_resultados
from experimentos.painel import carregar_plano


PAPEL = "#fffbf2"
TEXTO = "#231e1a"
GRADE = "#ded5c8"
CORES = ["#195f83", "#a5382a", "#15725c", "#735086", "#466b22", "#885417", "#33313a"]


def tema():
    plt.rcParams.update({
        "figure.facecolor": PAPEL, "axes.facecolor": PAPEL,
        "text.color": TEXTO, "axes.labelcolor": TEXTO,
        "axes.spines.right": False, "axes.spines.top": False,
        "grid.color": GRADE, "grid.linewidth": 0.7,
        "font.family": "DejaVu Sans", "font.size": 10,
        "axes.titlesize": 12, "axes.titleweight": "bold",
        "legend.frameon": False,
    })


def figura_perfeito(arquivo, plano, saida, principal):
    dados = carregar_resultados(arquivo, plano)
    iso, orient = ("isotropico", "orientacao") if principal else ("piloto", "piloto-orientacao")
    figura, (esquerda, direita) = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
    figura.suptitle("Erro lógico no código tórico com medição perfeita", x=0.04, ha="left",
                    fontsize=16, fontweight="bold")
    for cor, d in zip(CORES, (3, 5, 9, 13, 17, 23, 31), strict=True):
        pontos = sorted((h, row) for (nome, dd, h, _), row in dados.items() if nome == iso and dd == d)
        if not pontos:
            raise ValueError(f"Sem dados isotrópicos para d={d}.")
        x = [h / 1e6 for h, _ in pontos]
        y = [p["c"] / p["n"] for _, p in pontos]
        erro = [[max(0, risco - p["inf"]) for risco, (_, p) in zip(y, pontos, strict=True)],
                [max(0, p["sup"] - risco) for risco, (_, p) in zip(y, pontos, strict=True)]]
        esquerda.errorbar(x, y, yerr=erro, label=f"d = {d}", color=cor, fmt="o-", ms=3, capsize=2, lw=1.2)
    esquerda.set(title="Ruído igual em todas as arestas", xlabel="Erro por aresta", ylabel="Risco lógico")
    esquerda.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    esquerda.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    esquerda.grid(axis="y")
    esquerda.legend(ncols=2, fontsize=9)

    taxas = sorted({(h, v) for nome, _, h, v in dados if nome == orient})
    for cor, (h, v) in zip(CORES, taxas):
        pontos = sorted((d, row) for (nome, d, hh, vv), row in dados.items()
                        if nome == orient and (hh, vv) == (h, v))
        x = [d for d, _ in pontos]
        ganho = [(p["so_u"] - p["so_c"]) / p["n"] for _, p in pontos]
        margem = [1.95996398454 * np.sqrt(max(0, (p["so_u"] + p["so_c"]) / p["n"] - g**2) / (p["n"] - 1))
                  for g, (_, p) in zip(ganho, pontos, strict=True)]
        direita.errorbar(x, np.array(ganho) * 100, yerr=np.array(margem) * 100, color=cor,
                         label=f"H {h / 1e4:g}% · V {v / 1e4:g}%", fmt="s-", ms=3, capsize=2, lw=1.2)
    direita.axhline(0, color=GRADE, linewidth=1)
    direita.set(title="Ganho ao calibrar o peso pela direção",
                xlabel="Distância da grade", ylabel="Redução de falha (pontos percentuais)")
    direita.set_xticks([5, 9, 17, 23, 31])
    direita.grid(axis="y")
    direita.legend(fontsize=9)
    figura.savefig(saida, dpi=165)
    plt.close(figura)


def figura_temporal(arquivo, saida):
    with arquivo.open(encoding="utf8", newline="") as fonte:
        dados = [{k: float(v) for k, v in row.items()} for row in DictReader(fonte)]
    fig, axes = plt.subplots(1, 3, figsize=(11, 4), sharey=True, layout="constrained")
    fig.suptitle("A informação no histórico de medidas", x=0.04, ha="left", fontsize=16, fontweight="bold")
    for ax, p in zip(axes, [2, 4, 6], strict=True):
        itens = sorted((r for r in dados if r["p_porcento"] == p == r["q_porcento"]), key=lambda r: r["d"])
        if not itens:
            raise ValueError(f"Sem dados temporais para p=q={p}.")
        d = [r["d"] for r in itens]
        for cor, chave, nome in zip(CORES, ["falhas_temporal", "falhas_final"], ["Histórico inteiro", "Só a última medida"]):
            risco = [r[chave] / r["n"] for r in itens]
            ax.plot(d, risco, marker="s" if chave == "falhas_final" else "o",
                    ls="--" if chave == "falhas_final" else "-", label=nome, color=cor, ms=4, lw=1.4)
        ax.set(title=f"Erros de dados e medidas em {p}%", xlabel="Distância e número de rodadas",
               xticks=d, yscale="log", ylim=(0.001, 1))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda valor, _: f"{100 * valor:g}%".replace(".", ",")))
        ax.grid(axis="y", which="major")
    axes[0].set_ylabel("Risco lógico (escala logarítmica)")
    axes[0].legend(fontsize=9)
    fig.savefig(saida, dpi=165)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=Path("docs/figuras"))
    parser.add_argument("--principal", action="store_true")
    args = parser.parse_args()
    args.dir.mkdir(parents=True, exist_ok=True)
    tema()
    nome = "varredura" if args.principal else "piloto"
    figura_perfeito(Path(f"dados/{nome}.csv"), carregar_plano(Path("experimentos/plano.json")),
                    args.dir / f"{nome}.png", args.principal)
    temporal = Path("dados/temporal.csv")
    if temporal.exists():
        figura_temporal(temporal, args.dir / "rodadas.png")


if __name__ == "__main__":
    main()
