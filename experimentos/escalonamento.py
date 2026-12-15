"""Ajusta modelos logísticos locais e mede a sensibilidade ao recorte."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, xlogy

from experimentos.analisar import carregar_resultados
from experimentos.painel import carregar_plano


RECORTES = (
    ("largo", 9, 90_000, 112_000, False),
    ("largo com correção", 9, 90_000, 112_000, True),
    ("estreito com correção", 13, 97_000, 106_000, True),
    ("maiores grades", 17, 90_000, 112_000, True),
)
INICIAL = np.array([103.0, 0.6, -1.2, 0.09, 0.0, 0.0])
LIMITES = ((85, 122), (0.15, 1.40), (-6, 2), (0, 1), (-0.08, 0.08), (-3, 3))


def preditor(theta, ps, ds):
    """ps em milésimos. A distância de referência é 17."""
    pc, eta, a, b, c, g = theta
    base = np.log(ds / 17)
    escala = np.exp(eta * base)
    x = (ps - pc) * escala
    z = a + b * x + c * x**2 + g * 17 / ds
    inclina = b + 2 * c * x
    derivadas = np.column_stack((
        -escala * inclina, x * base * inclina, np.ones_like(x), x, x**2, 17 / ds
    ))
    return z, derivadas


def estimar(ps, ds, n, k, *, correcao, inicio=None):
    limites = LIMITES if correcao else (*LIMITES[:-1], (0, 0))
    inicio = INICIAL if inicio is None else inicio
    total = float(n.sum())

    def objetivo(theta):
        z, derivadas = preditor(theta, ps, ds)
        perda = np.sum(n * np.logaddexp(0, z) - k * z) / total
        gradiente = (n * expit(z) - k) @ derivadas / total
        return perda, gradiente

    ajuste = minimize(objetivo, x0=inicio, jac=True, bounds=limites, method="L-BFGS-B",
                      options={"ftol": 1e-13, "gtol": 1e-9, "maxiter": 1200})
    if not ajuste.success:
        raise RuntimeError("Falha na otimização: " + str(ajuste.message))
    return ajuste.x


def desvio(n, k, previsto):
    mu = np.clip(previsto, 1e-12, 1 - 1e-12)
    return 2 * float(np.sum(
        xlogy(k, k / (n * mu)) + xlogy(n - k, (n - k) / (n * (1 - mu)))
    ))


def ajustar_recorte(dados, recorte, replicas, rng):
    nome, d_min, inf, sup, correcao = recorte
    pontos = sorted((d, h, row["n"], row["c"]) for (coorte, d, h, v), row in dados.items()
                    if coorte == "isotropico" and d >= d_min and h == v and inf <= h <= sup)
    if len(pontos) < 10:
        raise ValueError(f"Dados principais incompletos para o recorte {nome}.")
    d, h, n, k = np.array(pontos).T
    ps = h / 1000
    inicio = estimar(ps, d, n, k, correcao=correcao)
    previsto = expit(preditor(inicio, ps, d)[0])
    observado = desvio(n, k, previsto)
    refits, desvios = [], []
    erros = 0
    for _ in range(replicas):
        amostra = rng.binomial(n, previsto)
        try:
            novo = estimar(ps, d, n, amostra, correcao=correcao, inicio=inicio)
        except RuntimeError:
            erros += 1
            continue
        refits.append(float(novo[0]) / 1000)
        desvios.append(desvio(n, amostra, expit(preditor(novo, ps, d)[0])))
    if len(refits) < max(10, replicas * 0.98):
        raise RuntimeError("Réplicas válidas insuficientes.")
    p_empirico = (1 + sum(d >= observado for d in desvios)) / (len(desvios) + 1)
    ii = np.quantile(refits, [0.025, 0.975]).tolist()
    return {
        "recorte": nome, "d_min": d_min, "h_ppm_min": inf, "h_ppm_max": sup,
        "correcao": correcao, "n_pontos": len(pontos), "p_c_ajustado": float(inicio[0]) / 1000,
        "inverso_nu": float(inicio[1]), "intervalo_bootstrap": ii,
        "desvio": observado, "graus_de_liberdade": len(pontos) - 5 - int(correcao),
        "cauda_desvio_bootstrap": p_empirico, "replicas_validas": len(refits),
        "replicas_sem_convergencia": erros,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--entrada", type=Path, default=Path("dados/varredura.csv"))
    cli.add_argument("--saida", type=Path, default=Path("dados/escalonamento.json"))
    cli.add_argument("--replicas", type=int, default=240)
    args = cli.parse_args()
    if args.replicas < 20:
        cli.error("use ao menos 20 réplicas")
    plano = carregar_plano(Path("experimentos/plano.json"))
    dados = carregar_resultados(args.entrada, plano)
    rng = np.random.default_rng(44093)
    resultados = []
    for caso in RECORTES:
        item = ajustar_recorte(dados, caso, args.replicas, rng)
        print(item["recorte"], f"p_c={item['p_c_ajustado']:.5f}",
              f"cauda do desvio={item['cauda_desvio_bootstrap']:.3f}", flush=True)
        resultados.append(item)
    args.saida.write_text(json.dumps(resultados, indent=2, ensure_ascii=False) + "\n",
                          encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
