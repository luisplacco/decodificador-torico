"""Valida contagens da varredura e gera tabelas com comparações pareadas."""

import argparse
from csv import DictReader
from math import sqrt
from pathlib import Path

from experimentos.painel import carregar_plano, condicoes
from torico.simulacao import wilson


def carregar_resultados(arquivo, plano):
    cond = {(nome, d, h, v): lotes * plano["tamanho_lote"]
            for nome, d, h, v, lotes in condicoes(plano)}
    linhas = {}
    with arquivo.open(encoding="utf8", newline="") as entrada:
        for row in DictReader(entrada):
            chave = (row["coorte"], int(row["d"]), int(row["h_ppm"]), int(row["v_ppm"]))
            if chave in linhas:
                raise ValueError(f"Condição repetida: {chave}")
            n, c, u, ambas, so_c, so_u = (
                int(row[k]) for k in ("n", "falhas_calibrado", "falhas_uniforme",
                                      "ambas", "so_calibrado", "so_uniforme")
            )
            if (n != cond.get(chave) or min(ambas, so_c, so_u) < 0
                    or ambas + so_c + so_u > n or c != ambas + so_c or u != ambas + so_u):
                raise ValueError(f"Contagens inválidas: {chave}")
            if chave[2] == chave[3] and (so_c or so_u):
                raise ValueError(f"Decisões distintas em condição isotrópica: {chave}")
            inf, sup = wilson(c, n)
            if abs(inf - float(row["wilson_inf"])) > 1e-10 or abs(sup - float(row["wilson_sup"])) > 1e-10:
                raise ValueError(f"Intervalo incompatível: {chave}")
            linhas[chave] = {
                "n": n, "c": c, "u": u, "so_c": so_c, "so_u": so_u, "inf": inf, "sup": sup
            }
    return linhas


def porcentagem(valor, casas=2):
    return f"{100 * valor:.{casas}f}".replace(".", ",") + "%"


def intervalo(row):
    return f"{porcentagem(row['inf'])} a {porcentagem(row['sup'])}"


def relatorio(linhas, plano, *, principal):
    iso, orient = ("isotropico", "orientacao") if principal else ("piloto", "piloto-orientacao")
    esperadas = {chave[:4] for chave in condicoes(plano) if chave[0] in (iso, orient)}
    if not esperadas <= linhas.keys():
        raise ValueError(f"Faltam {len(esperadas - linhas.keys())} condições do estágio.")
    n_total = sum(linhas[k]["n"] for k in esperadas)
    titulo = "Varredura principal" if principal else "Piloto"
    figura = "varredura" if principal else "piloto"
    saida = [f"# {titulo}", "",
             f"{len(esperadas)} condições, com {n_total:,} tentativas.".replace(",", "."), "",
             f"![Curva de falha lógica e comparação dos pesos por direção.](figuras/{figura}.png)", "",
             "O risco lógico é a chance de falha em pelo menos um dos dois bits lógicos. "
             "Os intervalos de Wilson são pontuais, com 95% de confiança.", "",
             "## Ruído isotrópico", "",
             "| Ruído por aresta | d=3 | d=17 | d=31 |",
             "|---:|---:|---:|---:|"]
    for p in sorted({k[2] for k in esperadas if k[0] == iso}):
        itens = [linhas[(iso, d, p, p)] for d in (3, 17, 31)]
        taxas = [porcentagem(r["c"] / r["n"]) + " (" + intervalo(r) + ")" for r in itens]
        saida.append("| " + " | ".join([porcentagem(p / 1e6), *taxas]) + " |")

    saida += ["", "As curvas de distâncias finitas podem se cruzar. A tabela "
              "descreve essa transição nos dados, sem ajustar um limiar.",
              "", "## Pesos por direção em d=31", "",
              "| Erro H | Erro V | Uniforme | Calibrado | Redução absoluta e intervalo pareado de 95% |",
              "|---:|---:|---:|---:|---:|"]
    for chave in sorted(k for k in esperadas if k[0] == orient and k[1] == 31):
        r = linhas[chave]
        n = r["n"]
        ganho = (r["so_u"] - r["so_c"]) / n
        quadrado = (r["so_u"] + r["so_c"]) / n
        margem = 1.959963984540054 * sqrt(max(0, quadrado - ganho**2) / (n - 1))
        centro, inferior, superior = (
            f"{100 * valor:.2f}".replace(".", ",")
            for valor in (ganho, ganho - margem, ganho + margem)
        )
        delta = f"{centro} p.p. ({inferior} a {superior})"
        valores = [porcentagem(chave[2] / 1e6), porcentagem(chave[3] / 1e6),
                   porcentagem(r["u"] / n), porcentagem(r["c"] / n), delta]
        saida.append("| " + " | ".join(valores) + " |")
    saida += ["", "O intervalo pareado usa a aproximação normal sobre a diferença por tentativa. "
              "Uma tentativa em que só o uniforme falha contribui +1. "
              "Uma em que só o calibrado falha contribui −1. As demais contribuem zero.", ""]
    return "\n".join(saida)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("csv", type=Path)
    cli.add_argument("--plano", type=Path, default=Path("experimentos/plano.json"))
    cli.add_argument("--saida", type=Path, required=True)
    cli.add_argument("--principal", action="store_true")
    args = cli.parse_args()
    plano = carregar_plano(args.plano)
    linhas = carregar_resultados(args.csv, plano)
    args.saida.write_text(relatorio(linhas, plano, principal=args.principal),
                          encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
