"""Roda ou retoma um plano de amostragem e exporta o agregado em CSV."""

import argparse
import csv
import json
from contextlib import closing
from pathlib import Path
import sqlite3
from time import perf_counter

from torico.simulacao import Contagem, Experimento, wilson


COLUNAS = (
    "coorte", "d", "h_ppm", "v_ppm", "n", "falhas_calibrado", "falhas_uniforme",
    "ambas", "so_calibrado", "so_uniforme", "wilson_inf", "wilson_sup",
)
CONSULTA = """
    SELECT count(*), sum(ambas), sum(so_calibrado), sum(so_uniforme)
    FROM lotes
    WHERE d=? AND ph=? AND pv=? AND semente=? AND tamanho=? AND indice<?
"""


def tabela(db):
    db.execute("""
        CREATE TABLE IF NOT EXISTS lotes (
            d INTEGER, ph INTEGER, pv INTEGER, semente INTEGER, tamanho INTEGER, indice INTEGER,
            ambas INTEGER, so_calibrado INTEGER, so_uniforme INTEGER,
            PRIMARY KEY (d, ph, pv, semente, tamanho, indice)
        )
    """)


def carregar_plano(caminho: Path):
    plano = json.loads(caminho.read_text(encoding="utf8"))
    if len({coorte["nome"] for coorte in plano["coortes"]}) != len(plano["coortes"]):
        raise ValueError("Os nomes das coortes devem ser únicos.")
    if not 0 <= plano["semente"] < 2**63 or plano["tamanho_lote"] < 1:
        raise ValueError("Semente ou tamanho de lote inválido.")
    for coorte in plano["coortes"]:
        if not coorte["distancias"] or not coorte["ruidos"] or coorte["lotes"] < 1:
            raise ValueError("Separe as condições com distância, ruído e ao menos um lote.")
    return plano


def condicoes(plano):
    for coorte in plano["coortes"]:
        for d in coorte["distancias"]:
            for ph, pv in coorte["ruidos"]:
                yield coorte["nome"], d, ph, pv, coorte["lotes"]


def amostrar(db, plano, max_lotes=None):
    realizados = 0
    semente, tamanho = plano["semente"], plano["tamanho_lote"]
    for nome, d, ph, pv, lotes in condicoes(plano):
        chave = (d, ph, pv, semente, tamanho)
        prontos = {linha[0] for linha in db.execute(
            "SELECT indice FROM lotes WHERE d=? AND ph=? AND pv=? AND semente=? AND tamanho=?",
            chave,
        )}
        faltam = sorted(set(range(lotes)) - prontos)
        if not faltam:
            continue
        motor = Experimento(d, ph, pv)
        t0 = perf_counter()
        for indice in faltam:
            item = motor.lote(tamanho, semente, indice)
            with db:
                db.execute(
                    "INSERT OR IGNORE INTO lotes VALUES (?,?,?,?,?,?,?,?,?)",
                    (*chave, indice, item.ambas_falham, item.so_calibrado_falha, item.so_uniforme_falha),
                )
            realizados += 1
            if max_lotes is not None and realizados >= max_lotes:
                return
        print(f"{nome} d={d} H={ph} V={pv} {lotes*tamanho} ensaios "
              f"({perf_counter()-t0:.2f}s nos lotes faltantes)", flush=True)


def resumir(db, plano):
    semente, tamanho = plano["semente"], plano["tamanho_lote"]
    for nome, d, ph, pv, lotes in condicoes(plano):
        completos, ambas, so_calibrado, so_uniforme = db.execute(
            CONSULTA, (d, ph, pv, semente, tamanho, lotes)
        ).fetchone()
        if completos != lotes:
            continue
        item = Contagem(completos * tamanho, ambas, so_calibrado, so_uniforme)
        inferior, superior = wilson(item.calibrado, item.tentativas)
        yield (nome, d, ph, pv, item.tentativas, item.calibrado, item.uniforme,
               ambas, so_calibrado, so_uniforme, f"{inferior:.10f}", f"{superior:.10f}")


def estado(db, plano):
    """Conta cada lote uma vez, mesmo que o piloto reutilize suas amostras."""
    metas = {}
    for _, d, ph, pv, lotes in condicoes(plano):
        chave = d, ph, pv
        metas[chave] = max(metas.get(chave, 0), lotes)
    semente, tamanho = plano["semente"], plano["tamanho_lote"]
    concluidos = 0
    por_distancia = {}
    for (d, ph, pv), lotes in metas.items():
        feitos = db.execute(CONSULTA, (d, ph, pv, semente, tamanho, lotes)).fetchone()[0]
        concluidos += feitos
        anteriores = por_distancia.setdefault(d, [0, 0])
        anteriores[0] += feitos
        anteriores[1] += lotes
    return {
        "lotes_concluidos": concluidos,
        "lotes_planejados": sum(metas.values()),
        "tentativas_concluidas": concluidos * tamanho,
        "tentativas_planejadas": sum(metas.values()) * tamanho,
        "lotes_por_distancia_feitos_total": por_distancia,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plano", type=Path)
    parser.add_argument("--db", type=Path, default=Path("work/amostras.sqlite"))
    parser.add_argument("--csv", type=Path, default=Path("work/amostras.csv"))
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--somente-exportar", action="store_true")
    modo.add_argument("--estado", action="store_true", help="Mostra os lotes registrados sem rodar a varredura.")
    parser.add_argument("--max-lotes", type=int, help="Limita novos lotes, preservando a retomada.")
    parser.add_argument("--coorte", action="append", help="Inclui só esta coorte. Pode ser repetido.")
    args = parser.parse_args()
    if args.max_lotes is not None and args.max_lotes <= 0:
        parser.error("--max-lotes precisa ser positivo")
    plano = carregar_plano(args.plano)
    if args.coorte:
        filtro = set(args.coorte)
        coortes = [c for c in plano["coortes"] if c["nome"] in filtro]
        if len(coortes) != len(filtro):
            parser.error("coorte desconhecida")
        plano = {**plano, "coortes": coortes}
    args.db.parent.mkdir(parents=True, exist_ok=True)
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(args.db)) as db:
        tabela(db)
        if args.estado:
            print(json.dumps(estado(db, plano), indent=2))
            return
        if not args.somente_exportar:
            amostrar(db, plano, args.max_lotes)
        linhas = list(resumir(db, plano))
    temporario = args.csv.with_suffix(args.csv.suffix + ".tmp")
    with temporario.open("w", encoding="utf8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(COLUNAS)
        escritor.writerows(linhas)
    temporario.replace(args.csv)
    print(f"{len(linhas)} condições completas de {sum(1 for _ in condicoes(plano))}.")


if __name__ == "__main__":
    main()
