"""Gera riscos exatos em d=3 e um caso condicional em d=5."""

import csv
import json
from pathlib import Path

import numpy as np

from experimentos.painel import carregar_plano
from torico.exato import censo_d3, censo_sindrome, custos, massas, riscos_d3
from torico.matching import criar_decodificador
from torico.rede import Toro


def prever_mwpm(toro: Toro, h: float, v: float, ids: np.ndarray) -> np.ndarray:
    bits = ((ids[:, None] >> np.arange(toro.vertices)) & 1).astype(np.uint8)
    pares = criar_decodificador(toro, h, v).decode_batch(bits)
    return pares[:, 0] + 2 * pares[:, 1]


def escrever_experimentos(plano: dict, destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    ruidos = sorted({tuple(r) for coorte in plano["coortes"] for r in coorte["ruidos"]})
    dados = censo_d3()
    toro = Toro(3)
    ids = np.array([s for s in range(1 << toro.vertices) if s.bit_count() % 2 == 0])
    classes = np.arange(4)[None, :]
    with (destino / "exato-d3.csv").open("w", encoding="utf8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(["h_ppm", "v_ppm", "ml", "cadeia_minima_desempate_classe",
                           "mwpm_calibrado", "mwpm_uniforme", "sindromes_ml_fora_do_empate"])
        uniforme = prever_mwpm(toro, 0.1, 0.1, ids)
        for ph, pv in ruidos:
            h, v = ph / 1e6, pv / 1e6
            riscos = riscos_d3(h, v)
            probabilidades = massas(dados[ids], h, v)
            custo = custos(dados[ids], h, v)
            minimos = np.isclose(custo, custo.min(axis=1, keepdims=True), rtol=0, atol=1e-12)
            calibrado = prever_mwpm(toro, h, v, ids)
            if not np.all(minimos[np.arange(len(ids)), calibrado]):
                raise RuntimeError("O emparelhamento escolheu uma classe fora do custo mínimo.")
            ganho = probabilidades.max(axis=1) - (probabilidades * minimos).max(axis=1)
            risco_mwpm = np.where(classes == calibrado[:, None], 0, probabilidades).sum()
            risco_uniforme = np.where(classes == uniforme[:, None], 0, probabilidades).sum()
            escritor.writerow(
                [ph, pv, f"{riscos['ml']:.12f}", f"{riscos['mw']:.12f}",
                 f"{risco_mwpm:.12f}", f"{risco_uniforme:.12f}", int(np.count_nonzero(ganho > 1e-12))]
            )

    toro5 = Toro(5)
    vertices = [0, 1, 7, 22]
    s = sum(1 << i for i in vertices)
    conjuntos = censo_sindrome(toro5, s)
    conjuntas = massas(conjuntos, 0.07, 0.14)
    resultado = {
        "distancia": toro5.d, "vertices_impares": vertices, "sindrome": s,
        "h_ppm": 70000, "v_ppm": 140000,
        "cadeias_por_classe": conjuntos.sum(axis=(1, 2)).tolist(),
        "massa_da_sindrome": float(conjuntas.sum()),
        "condicional": (conjuntas / conjuntas.sum()).tolist(),
        "classe_ml": int(np.argmax(conjuntas)),
    }
    (destino / "caso-d5.json").write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n"
    )


if __name__ == "__main__":
    escrever_experimentos(carregar_plano(Path("experimentos/plano.json")), Path("dados"))
